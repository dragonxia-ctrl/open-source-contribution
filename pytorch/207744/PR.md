# PyTorch #207744 — CUDA `ctc_loss_log_alpha_gpu_kernel` reads per-batch metadata before the bounds check

Issue: https://github.com/pytorch/pytorch/issues/207744
Patch: `pytorch-0005-ctc-loss-bounds-check.patch`

## Step 0 — re-check the issue (do this first)

Open the issue and confirm: still open, no assignee, no linked PR, no newer
comment saying someone else is working on it. At the time this was prepared
there were two comments: @eqy's "we'd accept a PR for this" and
@dragonxia-ctrl's "I'd like to take this — could it be assigned to me?"
(2026-12-05). The issue was still unassigned. If that has changed, stop.

## Step 1 — open the PR

The issue body already states the fix, a maintainer said a PR would be
accepted, and the claim comment is already there, so just open the PR.

### Title

```
[CUDA] Check batch bounds before loading CTC loss metadata
```

### Body

````markdown
Fixes #207744

`ctc_loss_log_alpha_gpu_kernel` loads `input_lengths[b]`, `target_lengths[b]`,
and `tg_batch_offsets[b]` before checking `if (b >= batch_size) return;`. The
kernel is launched with
`threads_batch = std::min(max_threads / threads_target, (int) batch_size)` and
`grid.y = (batch_size + threads_batch - 1) / threads_batch`, so whenever
`batch_size` is not a multiple of `threads_batch` the trailing threads read out
of bounds.

At `-O2` NVCC usually sinks the unused loads below the early return, which is
why release builds do not fail. It is still undefined behavior, and it faults
under `-G`, `TORCH_USE_CUDA_DSA`, or any build/compiler that does not sink the
loads. With `B=17, T=40, C=5, S=32` the launch has `grid.y = 3` and 24 batch
slots for 17 batches; the issue reporter measured 225 invalid reads and
`cudaErrorLaunchFailure (719)` under `compute-sanitizer --tool memcheck` on a
`-G` build.

Move the early return before the loads, matching
`ctc_loss_backward_log_beta_gpu_kernel` in the same file, which already checks
`b` first.

Repro from the issue:

```python
import torch
import torch.nn.functional as F

B, T, C, S = 17, 40, 5, 32
log_probs = torch.randn(T, B, C, device="cuda").log_softmax(2)
targets = torch.randint(1, C, (B, S), device="cuda", dtype=torch.long)
input_lengths = torch.full((B,), T, device="cuda", dtype=torch.long)
target_lengths = torch.full((B,), S, device="cuda", dtype=torch.long)
loss = F.ctc_loss(log_probs, targets, input_lengths, target_lengths)
```

### Tests

No new test. The reads are dead once the early return is moved and NVCC sinks
them at the `-O2` used in CI, so a numerical test passes before and after the
fix; the meaningful check is the `compute-sanitizer`/debug-build repro above.
The change is otherwise a pure reordering: every thread with
`b < batch_size` loads the same values in the same order and executes the same
code.

Not run here: a CUDA build or GPU (none available in the environment where
this patch was prepared).

### Agent details (if applicable)

- **Tool**: Claude Code (Anthropic), run locally with shell and file access.
- **What the AI did**: found the issue through the GitHub search API, wrote
  the patch and this description, and verified the source ordering against the
  backward kernel. It had no CUDA hardware, so it could not run the repro or
  `compute-sanitizer`.
- **What I did**: [Fill in honestly: reviewed the diff, ran the repro under
  `compute-sanitizer` on a `-G` build if you can, ...], applied the patch to
  my fork, and I am responsible for this PR and will respond to review
  feedback myself.
````

### Steps

1. Fork `pytorch/pytorch` if needed, clone it, and branch from `main`:
   `git checkout -b ctc-loss-batch-bounds`
2. `git am pytorch-0005-ctc-loss-bounds-check.patch`, then
   `git commit --amend --reset-author --no-edit`.
3. Read `AI_POLICY.md` and follow it for the disclosure.
4. Push, open the PR, paste the text above.

## What I could not verify

- The compute-sanitizer run (no GPU/nvcc in this environment). The issue has
  the reporter's before/after numbers, and the fix is the same reordering they
  already tested.
- Whether CI runs a `TORCH_USE_CUDA_DSA` or sanitizer job that would exercise
  this automatically.
