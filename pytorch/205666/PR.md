# PyTorch #205666 — `__torch_function__` returning a computed tensor fails fake conversion at AOTAutograd

Issue: https://github.com/pytorch/pytorch/issues/205666
Patch: `pytorch-0006-torch-function-fake-conversion.patch`

## Step 0 — re-check the issue (do this first)

Confirm: still open, unassigned, no linked PR, and no newer comment from a
maintainer or another contributor. At the time this was prepared the only
comment was the "I'd like to work on this issue" claim from @dragonxia-ctrl
(2026-12-05), and the issue's timeline had no cross-referenced PRs. If someone
else has picked it up since, stop.

## Step 1 — comment on the issue

Someone already claimed it, so comment with the approach before/while opening
the PR (short version below). If the claim was you, just open the PR.

```markdown
I traced the failure to fake conversion rather than Dynamo's graph. The
Dynamo graph is correct (`sin` -> `add` -> `sum`); the real tensor appears
when AOTAutograd converts the subclass input to a fake.
`FakeTensorConverter.from_real_tensor` calls the meta converter, which reads
`_base` on the `as_subclass` view, and that attribute access dispatches
through `__torch_function__`. The implementation's post-processing then runs
a real `aten.add` while FakeTensorMode is active.

The fix is to run the meta conversion under
`torch._C.DisableTorchFunctionSubclass()`. I have a patch and a regression
test; opening a PR now.
```

## Step 2 — PR

### Title

```
[dynamo] Do not dispatch __torch_function__ while converting to fake
```

### Body

````markdown
Fixes #205666

A tensor subclass whose `__torch_function__` returns a computed tensor
(`func(*args) + 1.0`) compiles with `backend="eager"` but fails under
AOTAutograd:

```text
AssertionError: Please convert all Tensors to FakeTensors first or instantiate
FakeTensorMode with 'allow_non_fake_inputs'.
Found in aten.add.Tensor(tensor([...], size=(2,), dtype=torch.float64), 1.0)
```

The Dynamo graph is correct (`sin` -> `add` -> `sum`). The real tensor shows
up when AOTAutograd converts the subclass *input* to a fake:
`FakeTensorConverter.from_real_tensor` calls the meta converter, which reads
metadata such as `_base`. `as_subclass` produces a view, so `_base` is
queried; that attribute access dispatches through the subclass's
`__torch_function__`, and the implementation's `+ 1.0` runs on the real base
tensor while a `FakeTensorMode` is active.

Run the meta conversion under `torch._C.DisableTorchFunctionSubclass()`, so
internal metadata queries do not invoke user overrides. The traced ops still
get their normal `__torch_function__` semantics; this only affects the
conversion of a real tensor to a fake.

Minimal repro from the issue:

```python
import torch

class Plus1(torch.Tensor):
    @classmethod
    def __torch_function__(cls, func, types, args=(), kwargs=None):
        with torch._C.DisableTorchFunctionSubclass():
            out = func(*args, **(kwargs or {}))
        return out + 1.0 if torch.is_tensor(out) else out

def fn(x):
    return x.sin().sum()

x = torch.tensor([1.0, 2.0], dtype=torch.float64).as_subclass(Plus1)
print(torch.compile(fn, backend="aot_eager", fullgraph=True)(x))
```

### Tests

Added `test_torch_function_computed_return_with_aot_autograd` in
`test/dynamo/test_subclasses.py`. It compiles a subclass whose
`__torch_function__` returns `func(*args) + 1.0`, with the extra op both
inside and outside the disabled block, and compares against eager.

Verified on torch 2.15.0+cpu:
- before the change, both variants fail under `backend="aot_eager"` with the
  `Please convert all Tensors to FakeTensors first` assertion;
- with `FakeTensorConverter.from_real_tensor` wrapped in
  `DisableTorchFunctionSubclass` (the same change as this patch), both
  variants compile and match eager bit-for-bit, and a pass-through subclass
  is unaffected.

Not run: a from-source build of current `main`, the full
`test/dynamo/test_subclasses.py`, and `lintrunner`.

### Agent details (if applicable)

- **Tool**: Claude Code (Anthropic), run locally with shell and file access.
- **What the AI did**: found the issue through the GitHub search API,
  reproduced it on torch 2.15.0+cpu, traced the failure to
  `FakeTensorConverter.from_real_tensor`, wrote the patch and regression
  test, and verified the fix by monkeypatching that method.
- **What I did**: [Fill in honestly: reviewed the diff, ran
  `python test/dynamo/test_subclasses.py -k torch_function` and
  `lintrunner` on a build of `main`, ...], applied the patch to my fork, and
  I am responsible for this PR and will respond to review feedback myself.
````

### Steps

1. Fork `pytorch/pytorch` if needed, clone it, and branch from `main`:
   `git checkout -b fake-tensor-torch-function-conversion`
2. `git am pytorch-0006-torch-function-fake-conversion.patch`, then
   `git commit --amend --reset-author --no-edit`.
3. Run `python test/dynamo/test_subclasses.py -k torch_function` and
   `lintrunner`.
4. Read `AI_POLICY.md` and follow it for the disclosure.
5. Push, open the PR, paste the text above.

## What I could not verify

- The patch against a from-source build of current `main` (no PyTorch build
  environment here); the end-to-end check used torch 2.15.0+cpu with the same
  `from_real_tensor` wrap applied by monkeypatch.
- The full `test/dynamo/test_subclasses.py`, `lintrunner`, and GPU/other
  accelerator behavior. The conversion path is device-independent, and the
  repro is CPU-only.
- Whether maintainers would rather wrap the individual `_base`/`_is_view`
  reads in `meta_utils.py` instead of the whole conversion call. The wider
  guard also covers future metadata queries made by the converter.
