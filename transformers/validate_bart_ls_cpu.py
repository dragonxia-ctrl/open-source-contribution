"""Compare the converted BART-LS with Meta's reference functions on CPU.

Run from the local Transformers checkout. The adjacent bart_ls_reference must be
a trusted checkout of facebookresearch/bart_ls at 386262dd40d601d65d3156dd724ee78078b84d64.
Import only the reference attention math, without installing legacy fairseq or CUDA extensions.
"""

import argparse
import ast
from functools import partial
from pathlib import Path
from types import SimpleNamespace

import torch
from torch import nn
from torch.nn import functional as F

from transformers import AutoModelForSeq2SeqLM, AutoTokenizer, BartLSConfig


def reference_function(path, class_name, name):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    if class_name:
        tree = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == class_name)
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name)
    source = "from __future__ import annotations\n" + ast.get_source_segment(path.read_text(encoding="utf-8"), fn)
    scope = {"torch": torch, "F": F, "partial": partial, "blockify": globals().get("blockify")}
    exec(compile(source, str(path), "exec"), scope)
    return scope[name]


root = Path("../bart_ls_reference")
blocks = root / "xformers/xformers/components/attention/block_noglobal.py"
pooling = root / "fairseq-py/fairseq/models/long_transformers/pooling_layer.py"
blockify = reference_function(blocks, None, "blockify")
block_forward = reference_function(blocks, "BlockNoglobalAttention", "forward")
pool_forward = reference_function(pooling, "MultiheadAttentionNoProj", "forward")
block = SimpleNamespace(num_head=16, block_size=1024, drop_attn=nn.Identity())


@torch.no_grad()
def validate():
    with torch.serialization.safe_globals([argparse.Namespace]):
        weights = torch.load("../model_100k.pt", weights_only=True, map_location="cpu", mmap=True)["model"]
    tokenizer = AutoTokenizer.from_pretrained("../bart-ls-converted")
    model = AutoModelForSeq2SeqLM.from_pretrained("../bart-ls-converted", attn_implementation="eager").eval()
    defaults = BartLSConfig()
    for key in (
        "vocab_size",
        "d_model",
        "max_position_embeddings",
        "max_decoder_position_embeddings",
        "encoder_layers",
        "decoder_layers",
        "pooling_layers",
        "block_size",
    ):
        assert getattr(model.config, key) == getattr(defaults, key), key
    assert weights["encoder.embed_positions.weight"].shape[0] == defaults.max_position_embeddings + 2
    assert weights["decoder.embed_positions.weight"].shape[0] == defaults.max_decoder_position_embeddings + 2
    assert weights["encoder.embed_tokens.weight"].shape == (defaults.vocab_size, defaults.d_model)
    assert len(tokenizer) == 50606
    bpe = AutoTokenizer.from_pretrained("openai-community/gpt2")
    for idx, row in enumerate(Path("../bart-ls-dict.txt").read_text(encoding="utf-8").splitlines(), 4):
        first = row.split()[0]
        if first.isnumeric():
            first = bpe.convert_ids_to_tokens(int(first))
        assert tokenizer.convert_tokens_to_ids(first) == idx, (idx, first)
    print("All 50602 dictionary entries match.")
    assert tokenizer.encode("<sentinel_340>", add_special_tokens=False) == [50605]
    text = "The quick brown fox jumps over the lazy dog. " * 109
    ids = tokenizer(text, return_tensors="pt").input_ids
    assert 1024 < ids.shape[1] < 2048
    mask = F.pad(torch.ones_like(ids), (0, 2048 - ids.shape[1])).bool()
    padded = F.pad(ids, (0, 2048 - ids.shape[1]), value=1)
    target = torch.tensor([[2, 0, 133, 42]])
    print("source length", ids.shape[1], "tokens", ids[0, :12])
    base = "encoder."

    def linear(x, key):
        return F.linear(x, weights[base + key + ".weight"], weights[base + key + ".bias"])

    def norm(x, key):
        return F.layer_norm(x, (1024,), weights[base + key + ".weight"], weights[base + key + ".bias"])

    def embed(tokens):
        pos = tokens.ne(1).long().cumsum(-1) * tokens.ne(1) + 1
        x = weights[base + "embed_tokens.weight"][tokens] + weights[base + "embed_positions.weight"][pos]
        return norm(x, "layernorm_embedding").transpose(0, 1)

    def attention(x, memory, key, **kwargs):
        return F.multi_head_attention_forward(
            x,
            memory,
            memory,
            1024,
            16,
            torch.cat([weights[base + key + "." + name + "_proj.weight"] for name in "qkv"]),
            torch.cat([weights[base + key + "." + name + "_proj.bias"] for name in "qkv"]),
            None,
            None,
            False,
            0.0,
            weights[base + key + ".out_proj.weight"],
            weights[base + key + ".out_proj.bias"],
            training=False,
            need_weights=False,
            **kwargs,
        )[0]

    def ffn(x):
        return norm(x + linear(F.gelu(linear(x, "fc1")), "fc2"), "final_layer_norm")

    x = embed(padded) * mask.T.unsqueeze(-1)
    for index in range(12):
        base = f"encoder.layers.{index}."
        qkv = [linear(x, "self_attn." + letter + "_proj").view(2048, 16, 64).transpose(0, 1) for letter in "qkv"]
        local = block_forward(block, *qkv, key_padding_mask=~mask)
        local = linear(local.transpose(0, 1).reshape_as(x), "self_attn.out_proj")
        if index >= 8:

            def pool(y):
                y = y * mask.T.unsqueeze(-1)
                return F.avg_pool1d(y.permute(1, 2, 0), 18, 12, 9).permute(2, 0, 1)

            padding = F.avg_pool1d((~mask).float(), 18, 12, 9, count_include_pad=False).floor().bool()
            attn = SimpleNamespace(
                embed_dim=1024,
                num_heads=16,
                bias_k=None,
                bias_v=None,
                add_zero_attn=False,
                training=False,
                dropout_module=SimpleNamespace(p=0.0, apply_during_inference=False),
            )
            for name in ("q_proj", "k_proj", "v_proj", "out_proj"):
                key = base + "pool_attn." + name
                setattr(attn, name, SimpleNamespace(weight=weights[key + ".weight"], bias=weights[key + ".bias"]))
            pooled = pool_forward(
                attn,
                local,
                pool(linear(local, "pool_attn.k_proj")),
                pool(linear(local, "pool_attn.v_proj")),
                key_padding_mask=padding,
                need_weights=False,
            )[0]
            local = local + pooled
        x = ffn(norm(x + local, "self_attn_layer_norm"))
    memory = x
    base = "decoder."
    x = embed(target)
    causal = torch.ones(4, 4, dtype=torch.bool).triu(1)
    for index in range(12):
        base = f"decoder.layers.{index}."
        x = norm(x + attention(x, x, "self_attn", attn_mask=causal), "self_attn_layer_norm")
        x = norm(x + attention(x, memory, "encoder_attn", key_padding_mask=~mask), "encoder_attn_layer_norm")
        x = ffn(x)
    expected = F.linear(x.transpose(0, 1), weights["decoder.output_projection.weight"])
    print("reference", expected[0, :3, :5], expected.argmax(-1))
    for source, valid in [(padded, mask), (ids, torch.ones_like(ids))]:
        result = model(source, attention_mask=valid, decoder_input_ids=target)
        err = (result.encoder_last_hidden_state[:, : ids.shape[1]] - memory.transpose(0, 1)[:, : ids.shape[1]]).abs()
        print(
            "source",
            source.shape,
            "encoder max",
            err.max().item(),
            "logits max",
            (result.logits - expected).abs().max().item(),
            result.logits.argmax(-1),
        )
        torch.testing.assert_close(result.logits, expected, atol=3e-4, rtol=1e-4)
        torch.testing.assert_close(result.logits.argmax(-1), expected.argmax(-1))
    model.set_attn_implementation("sdpa")
    full = tokenizer("Hello world. " * 6000, return_tensors="pt", truncation=True, max_length=16384)
    result = model(**full, decoder_input_ids=target)
    assert full.input_ids.shape[1] == 16384 and torch.isfinite(result.logits).all()
    print("SDPA encoder", result.encoder_last_hidden_state.shape)
    cached = model.generate(ids, max_new_tokens=5, use_cache=True)
    uncached = model.generate(ids, max_new_tokens=5, use_cache=False)
    torch.testing.assert_close(cached, uncached)
    print("greedy with and without cache", cached)
    print("reference checks passed")


if __name__ == "__main__":
    validate()
