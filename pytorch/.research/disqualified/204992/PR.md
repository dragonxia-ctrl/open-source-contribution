# PyTorch #204992 — `torch.compile(optimizer.step)` evaluates step constants in float32 for float64 parameters

Issue: https://github.com/pytorch/pytorch/issues/204992
Patch: `pytorch-0007-optimizer-step-dtype.patch`

## Step 0 — re-check the issue (do this first)

Confirm: still open, no assignee, no linked PR, no newer comment proposing a
fix. At the time this was prepared the issue had zero comments and no linked
PR, and the repro reproduced on 2.15.0+cpu with the exact numbers from the
report.

## Step 1 — comment on the issue first?

This one changes the dtype of the `step` state for float64 parameters, a
small behavior change, and the issue has had no maintainer response yet. It is
worth posting a one-paragraph "I'd like to fix this by making the CPU step
counter follow the parameter dtype; does that direction sound right?" comment
before (or together with) the PR. See the draft below.

```markdown
Hi, I'd like to work on this. The minimal fix I have is to let
`_get_scalar_dtype()` take the parameter dtype and return float64 for float64
parameters when the step counter is hosted on CPU, then pass `p.dtype` at the
non-capturable/non-fused call sites in Adam, AdamW, NAdam, RAdam, Adamax, and
Adagrad. Capturable/fused counters and float32 parameters keep their current
dtypes, and the existing default-dtype-float64 behavior is preserved.

This does change the dtype of the CPU `step` state for float64 parameters
(including in eager), which is a small BC change for code that inspects
`state["step"].dtype`. Is that acceptable, or would you rather fix only the
compiled path (for example by casting the step tensor to float64 inside the
graph when compiling)?
```

If a maintainer prefers the other direction, adjust before opening the PR.

## Step 2 — PR

### Title

```
[optim] Use the parameter dtype for the step counter
```

### Body

````markdown
Fixes #204992

The step counter is created with `_get_scalar_dtype()`, which follows
`torch.get_default_dtype()` rather than the parameter dtype. With float64
parameters under the default float32 dtype the counter is float32. Eager
converts it to a Python float via `_get_value()` and evaluates the
bias-correction constants in float64, while `torch.compile` keeps the tensor
and evaluates them in float32, so Adam, AdamW, NAdam, RAdam, Adamax, and
Adagrad drift from eager:

```text
Adam  eager=0.9576326827003621 compiled=0.9576329068518615 rel=2.3e-07
```

Teach `_get_scalar_dtype()` about the parameter dtype and pass `p.dtype` when
the counter is hosted on CPU (the non-capturable, non-fused path). Float64
parameters now get a float64 counter, so the compiled graph evaluates
`beta ** step` and `1 - beta ** step` in float64 like eager. Capturable and
fused counters keep their existing dtype, float32 parameters are unchanged,
and the existing "default dtype is float64" behavior is preserved.

This changes the dtype of the CPU `step` state for float64 parameters, in
eager as well. Checkpoints are unaffected: the counter is only created when
the state is empty, and loaded state keeps its stored dtype.

### Tests

Added `test_float64_params_compiled_step_matches_eager` in
`test/dynamo/test_optimizers.py`, covering Adam, AdamW, NAdam, RAdam, Adamax,
and Adagrad. For each, it compiles `optimizer.step()` with `aot_eager`, does
three steps on float64 parameters, and compares against eager exactly
(`rtol=0, atol=0`; the default tolerances would not catch the ~1e-7 drift).

Verified on torch 2.15.0+cpu against patched copies of the same optimizer
files:
- without the patch, the new test fails on all six optimizers;
- with the patch, it passes, and all six parameters are bit-identical to
  eager.

Not run: a from-source build of current `main`, the full
`test/dynamo/test_optimizers.py` and `test/optim/test_optim.py`, `lintrunner`,
and mypy.

### Agent details (if applicable)

- **Tool**: Claude Code (Anthropic), run locally with shell and file access.
- **What the AI did**: found the issue through the GitHub search API,
  reproduced the reported numbers on torch 2.15.0+cpu, wrote the patch and
  test, and ran the new test against patched copies of the optimizer sources.
  It did not run the full test suites.
- **What I did**: [Fill in honestly: reviewed the diff, ran
  `python test/dynamo/test_optimizers.py -k float64` and `lintrunner` on a
  build of `main`, ...], applied the patch to my fork, and I am responsible
  for this PR and will respond to review feedback myself.
````

### Steps

1. Fork `pytorch/pytorch` if needed, clone it, and branch from `main`:
   `git checkout -b optimizer-step-param-dtype`
2. `git am pytorch-0007-optimizer-step-dtype.patch`, then
   `git commit --amend --reset-author --no-edit`.
3. Run `python test/dynamo/test_optimizers.py -k float64`,
   `python test/optim/test_optim.py -k Adam` (smoke) and `lintrunner`.
4. Read `AI_POLICY.md` and follow it for the disclosure.
5. Push, open the PR, paste the text above.

## What I could not verify

- The patch against a build of current `main`: 2.15's `torch/optim` is
  missing `torch.optim._utils`, which current `main` imports, so the
  end-to-end run used copies of 2.15's optimizer sources with the identical
  hunks.
- The full optimizer and dynamo test suites, `lintrunner`, and mypy.
- complex128 parameters: the helper only special-cases `torch.float64`, so
  complex128 keeps the old float32 counter. That is outside the issue's
  scope; mention it as a possible follow-up if reviewers want it covered.
