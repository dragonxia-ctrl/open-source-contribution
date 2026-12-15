"""Run from the local Transformers source with weights converted from hazyresearch/based-360m.

Reference: HazyResearch/based 32c1bd4e09c8f7f718b0ed3f2e0a333908297879.
Use reference Block, GatedMlp, BaseConv, LinearAttention, TaylorExp and SlidingAttention.
CPU substitutions: RMSNorm, non-interleaved rotary, dense masked softmax in place of CUDA FlashAttention.
"""

import importlib.util
import json
import sys
import types
from functools import partial
from pathlib import Path

import torch
from torch import nn
from torch.nn import functional as F

from transformers import AutoModelForCausalLM


root = Path(__file__).resolve().parent / ".work"
source = root / "reference/based/models"
cfg = json.loads((root / "original/config.json").read_text())
native = AutoModelForCausalLM.from_pretrained(root / "converted", attn_implementation="eager").eval()


def load_file(name):
    path = source / (name + ".py")
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def stub(name, **attrs):
    module = types.ModuleType(name)
    vars(module).update(attrs)
    sys.modules[name] = module


def unused(window_size=None):
    raise AssertionError("Unexpected CUDA path")


stub("based.generation", InferenceParams=object)
stub("based.ops.triton.layer_norm", RMSNorm=nn.RMSNorm)
stub("flash_attn.utils.generation", InferenceParams=object)
stub("flash_attn.modules.mha", MHA=object)
stub("flash_attn.modules.mlp", Mlp=object)
stub("flash_attn.utils.distributed", get_dim_for_local_rank=unused)
stub(
    "flash_attn",
    **{
        name: unused
        for name in (
            "flash_attn_func",
            "flash_attn_with_kvcache",
            "flash_attn_kvpacked_func",
            "flash_attn_qkvpacked_func",
            "flash_attn_varlen_qkvpacked_func",
            "flash_attn_varlen_kvpacked_func",
        )
    },
)
slide = load_file("mixers/slide_attention")
linear = load_file("mixers/linear_attention")
conv = load_file("mixers/convolution")
mlp = load_file("mlp")
block = load_file("block")


class Rotary(nn.Module):
    def __init__(self, dim, base, interleaved, **kwargs):
        super().__init__()
        assert not interleaved
        self.freqs = base ** (-torch.arange(0, dim, 2, dtype=torch.float) / dim)

    def forward(self, qkv, **kwargs):
        theta = torch.outer(torch.arange(qkv.size(1)), self.freqs)
        z = torch.complex(*qkv[:, :, :2].chunk(2, dim=-1))
        z = z * torch.polar(torch.ones_like(theta), theta)[None, :, None, None]
        return torch.cat((torch.cat((z.real, z.imag), -1), qkv[:, :, 2:]), 2)


def cpu_attention(self, qkv, **kwargs):
    q, k, v = qkv.transpose(1, 3).unbind(2)
    i = torch.arange(q.size(2))
    offset = i[:, None] - i[None, :]
    mask = (offset >= 0) & (offset <= self.window_size[0])
    a = (q @ k.transpose(-1, -2)) / q.shape[-1] ** 0.5
    return (a.masked_fill(~mask, -torch.inf).softmax(-1) @ v).transpose(1, 2)


slide.RotaryEmbedding = Rotary
slide.FlashSelfAttention.forward = cpu_attention

norm = partial(nn.RMSNorm, eps=cfg["layer_norm_epsilon"])
d = cfg["n_embd"]


def mixer(i):
    if i in cfg["alt_mixer_layers"]:
        alt = cfg["alt_mixer"]
        return partial(
            linear.LinearAttention,
            feature_dim=alt["feature_dim"],
            num_heads=alt["num_heads"],
            feature_map=linear.TaylorExp(alt["feature_map"]["input_dim"]),
        )
    if i in cfg["alt_mixer_2_layers"]:
        return partial(
            slide.SlidingAttention,
            num_heads=cfg["n_head"],
            window_size=cfg["alt_mixer_2"]["window_size"],
            rotary_emb_dim=d // cfg["n_head"],
            qkv_proj_bias=False,
            out_proj_bias=False,
        )
    return partial(conv.BaseConv, **cfg["mixer"])


layers = nn.ModuleList(
    [
        block.Block(
            d,
            mixer_cls=mixer(i),
            norm_cls=norm,
            mlp_cls=partial(mlp.GatedMlp, hidden_features=cfg["n_inner"], activation=F.silu, bias1=False, bias2=False),
        )
        for i in range(cfg["n_layer"])
    ]
).eval()
state = torch.load(root / "original/pytorch_model.bin", weights_only=True, map_location="cpu")
layers.load_state_dict(
    {k.removeprefix("transformer.layers."): v for k, v in state.items() if k.startswith("transformer.layers.")},
    strict=True,
)


def ref(ids):
    x = F.embedding(ids, state["transformer.embeddings.word_embeddings.weight"])
    r = None
    for layer in layers:
        x, r = layer(x, r)
    return F.linear(
        F.rms_norm(x + r, (d,), state["transformer.ln_f.weight"], cfg["layer_norm_epsilon"]), state["lm_head.weight"]
    )


with torch.no_grad():
    for size in (8, 70, 135):
        ids = torch.arange(size).view(1, -1)
        expected = ref(ids)
        y = native(ids, use_cache=False).logits
        cached = native(ids[:, :-1], use_cache=True)
        z = native(ids[:, -1:], cache=cached.cache).logits
        print(
            size,
            "max error",
            (expected - y).abs().max().item(),
            "mean",
            (expected - y).abs().mean().item(),
            "cache error",
            (z - expected[:, -1:]).abs().max().item(),
            "top1 agreement",
            (expected.argmax(-1) == y.argmax(-1)).float().mean().item(),
            flush=True,
        )
        print("reference sample", expected[0, -1, :5].tolist())
        torch.testing.assert_close(y, expected, atol=3e-4, rtol=1e-4)
        torch.testing.assert_close(z, expected[:, -1:], atol=3e-4, rtol=1e-4)
    prompt = torch.tensor([[40, 1101, 257, 3303]])
    gold = prompt
    for _ in range(6):
        gold = torch.cat([gold, ref(gold)[:, -1].argmax(-1, keepdim=True)], 1)
    gen = native.generate(prompt, attention_mask=torch.ones_like(prompt), max_new_tokens=6, do_sample=False)
    print("reference", gold.tolist(), "cached generation", gen.tolist())
    torch.testing.assert_close(gen, gold)
