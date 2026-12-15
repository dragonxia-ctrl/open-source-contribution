Fixes #29466

This adds BASED to `AutoModel` and `AutoModelForCausalLM`. The original HazyResearch checkpoints declare `model_type="gpt2"` but use three different token mixers. The conversion script reads the mixer schedule, splits the fused projections, and saves a native Transformers checkpoint. The model guide includes the conversion command and a generation example with the GPT-2 tokenizer.

The modular implementation reuses Mistral's sliding-window attention and gated MLP. It adds gated depthwise convolution and causal linear attention with the second-order Taylor feature map. Linear attention computes products within chunks and carries a running key sum and key-value state between chunks. The cache also supports rolling back draft tokens during assisted generation.

## Validation

```bash
python -m pytest -p no:rerunfailures tests/models/based -q
RUN_SLOW=1 python -m pytest -p no:rerunfailures tests/models/based -q -k convert_and_generate
```

- On CPU, 153 fast tests passed and 187 tests were skipped. The passing tests cover generation, compilation, a direct comparison against the explicit Taylor kernel, and cached decoding across chunk and window boundaries with left padding.
- The slow integration test converts [hazyresearch/based-360m](https://huggingface.co/hazyresearch/based-360m), reloads it through the auto class, checks logits and verifies a greedy completion.
- I compared the converted model in float32 with [HazyResearch/based at 32c1bd4](https://github.com/HazyResearch/based/tree/32c1bd4e09c8f7f718b0ed3f2e0a333908297879) using input IDs `0..n-1` for lengths 8, 70 and 135. The maximum absolute logit difference was 2.19e-5 and the top prediction matched at all 213 positions. Cached greedy generation matched the reference for six steps.

The reference run used CPU equivalents for the CUDA-only sliding-window attention, rotary embeddings and RMSNorm. I haven't tested the fused CUDA paths or the 1B weights.
