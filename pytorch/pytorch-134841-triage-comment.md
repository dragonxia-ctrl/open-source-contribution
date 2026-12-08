# PyTorch #134841 — triage comment (no code change)

Issue: https://github.com/pytorch/pytorch/issues/134841
("LPPool2d lacks a check for the validity of norm_type")

## Step 0 — re-check right before posting

Open the issue and confirm it is still open and nobody has already posted
"already fixed". Re-run the check below if more than a few days have passed.

## What I verified (Nov 21, 2026)

1. On a pip-installed `torch==2.15.0` (CPU, Linux), the issue's example now
   fails early with a clear error:

   ```
   >>> torch.nn.LPPool2d(norm_type=0.0, kernel_size=2)
   ValueError: norm_type must be a non-zero value, but got 0.0
   ```

2. On `main` (checked out at commit `cb41f4e`, Nov 20, 2026), the check is
   present in all six places:
   - `torch/nn/functional.py`: `lp_pool1d`, `lp_pool2d`, `lp_pool3d`
   - `torch/nn/modules/pooling.py`: `LPPool1d/2d/3d` (shared base `__init__`)

3. There is a regression test on `main`:
   `test_lp_pool_norm_type_zero` in `test/nn/test_pooling.py`, covering the
   three functional variants and the three modules.

4. The docstring was updated too: `lp_pool2d` now says `norm_type` "Must be
   non-zero; positive and negative infinity are supported."

I could not tell which commit introduced it, so the comment below does not name
one.

## Comment to post

```markdown
This looks fixed already, so I think it can be closed.

On a stock `torch==2.15.0` (CPU) the example from the report now fails at
construction:

    >>> torch.nn.LPPool2d(norm_type=0.0, kernel_size=2)
    ValueError: norm_type must be a non-zero value, but got 0.0

On current `main` the same check is in `F.lp_pool1d/2d/3d` and in the
`LPPool1d/2d/3d` modules, the `lp_pool*` docstrings say `norm_type` must be
non-zero, and `test_lp_pool_norm_type_zero` in `test/nn/test_pooling.py` covers
all six. The two earlier PRs for this issue (#143310, #181073) were closed as
stale and are no longer needed.

Could a maintainer close this as completed? If I missed a remaining case
(e.g. a NaN `norm_type`), please say which and I can look into it.
```

## Notes

- This is a non-code contribution; it is still useful (it removes a stale open
  issue that other contributors, like the authors of the two stale PRs, keep
  trying to fix).
- I did not test a NaN `norm_type`, which is why the comment asks instead of
  claiming everything is covered.
- No AI-disclosure section is needed for an issue comment, but if you want to
  be transparent, say that you checked this with an AI assistant's help.
