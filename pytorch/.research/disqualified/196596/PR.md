# PyTorch #196596 — Inductor `addmm` decomposition propagates NaN when `alpha == 0`

Issue: https://github.com/pytorch/pytorch/issues/196596
Patch: `pytorch-0006-addmm-alpha-zero-decomposition.patch`

## Step 0 — re-check the issue (do this first)

Confirm: still open, no assignee, no linked PR, no new comment proposing a
fix. At the time this was prepared the issue had zero comments and no linked
PR. Related PR #190936 (out_dtype handling) is closed unmerged; it is not a
fix for this issue.

## Step 1 — PR

The fix is small, matches the issue's own suggested approach, and the issue is
already labeled `actionable`, so it can be opened directly.

### Title

```
[inductor] Fall back for addmm when alpha == 0
```

### Body

````markdown
Fixes #196596

`torch.addmm` ignores the matmul result when `alpha == 0`, including NaN and
inf values. The Inductor `addmm` decomposition rewrites the op as
`alpha * out + beta * self`, and `0 * nan` is nan, so a NaN in `mat1` or `mat2`
leaked into compiled results:

```python
import torch

def f_alpha0(x, a, b):
    return torch.addmm(x, a, b, alpha=0)

x = torch.randn(4)
a = torch.full((1, 4), float("nan"))
b = torch.randn(4, 4)
print("eager:   ", f_alpha0(x, a, b))                    # finite
print("compiled:", torch.compile(f_alpha0, fullgraph=True)(x, a, b))  # nan x4
```

`eager` and `aot_eager` give the expected result; `aot_eager_decomp_partition`
and `inductor` return NaNs, so this is the decomposition, not the backend.
CUDA already returns `NotImplemented` for `beta == 0`, and current `main`
handles `beta == 0` inline in `add_input`; neither covers `alpha == 0`.

Return `NotImplemented` when `alpha` is statically known to be zero, so
`tuned_addmm` handles the op. `statically_known_true` avoids introducing a
guard for an unbacked `alpha`. Other values of `alpha` keep the existing
rewrites, including the small-shape specializations.

The `beta == 0` part of the issue's suggested
`if beta == 0 or alpha == 0: return NotImplemented` is not needed on current
`main`, because `add_input` already skips `self` when `beta == 0`.

### Tests

Added `test_addmm_alpha_zero_nan` to `test/inductor/test_torchinductor.py`
(`CommonTemplate`, so it runs on CPU and GPU). It compiles `alpha=0` and
`alpha=0, beta=0` with NaNs in `mat1` and compares against eager.

Verified on torch 2.15.0+cpu:
- before: `alpha=0` eager is finite while `aot_eager_decomp_partition`
  returns NaNs; `alpha=0, beta=0` compiled also returns NaNs.
- with the same `return NotImplemented` fallback registered in the
  decomposition table, both cases match eager exactly (`torch.equal`), and an
  `alpha=0.5` control still decomposes and matches within float tolerance.

Not run: a from-source build of current `main`, `lintrunner`, and the full
`test_torchinductor.py` (which needs a C++ compiler for Inductor codegen).

### Agent details (if applicable)

- **Tool**: Claude Code (Anthropic), run locally with shell and file access.
- **What the AI did**: found the issue through the GitHub search API, wrote
  the patch and test, reproduced the bug on torch 2.15.0+cpu with
  `aot_eager_decomp_partition`, and verified the fallback there.
- **What I did**: [Fill in honestly: reviewed the diff, ran
  `python test/inductor/test_torchinductor.py -k addmm` and `lintrunner` on a
  build of `main`, ...], applied the patch to my fork, and I am responsible
  for this PR and will respond to review feedback myself.
````

### Steps

1. Fork `pytorch/pytorch` if needed, clone it, and branch from `main`:
   `git checkout -b addmm-alpha-zero-decomp`
2. `git am pytorch-0006-addmm-alpha-zero-decomposition.patch`, then
   `git commit --amend --reset-author --no-edit`.
3. Run `python test/inductor/test_torchinductor.py -k addmm` and
   `lintrunner`.
4. Read `AI_POLICY.md` and follow it for the disclosure.
5. Push, open the PR, paste the text above.

## What I could not verify

- The new test against current `main` and `lintrunner` (no PyTorch source
  build here; Inductor CPU codegen needs `cl`, which is not installed).
- CUDA/XPU numerics for `alpha == 0`; the verification above is CPU. The fix
  makes those devices take the same ATen path as eager, so they should match
  by construction, but the GPU test in `CommonTemplate` should confirm it in
  CI.
