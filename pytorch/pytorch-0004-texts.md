# PyTorch #205005 — `torch.load(weights_only=True)` rejects `torch.__version__`

Issue: https://github.com/pytorch/pytorch/issues/205005
Patch: `pytorch-0004-weights-only-allow-TorchVersion.patch`

## Step 0 — re-check the issue (do this first)

Open the issue and confirm: no new comment saying someone will fix it, no
assignee, no linked PR. Also search the open PRs for `TorchVersion` and
`weights_only`. (On Nov 20 there was none.)

## Step 1 — comment on the issue FIRST

This change widens the default `weights_only` allowlist, which is a
security-sensitive file. Ask the maintainers before opening a PR, and ask for
the `actionable` label (without it the triage bot marks the PR low priority,
exactly as happened on your first PR).

```markdown
Hi, I'd like to work on this. I have a small patch that adds
`torch.torch_version.TorchVersion` to `_get_allowed_globals()` in
`torch/_weights_only_unpickler.py`, with a regression test.

Why I think it's safe: `TorchVersion` is a pure-Python `str` subclass with
`__slots__ = ()` and no custom `__reduce__`, so unpickling it only goes through
the existing `NEWOBJ` path, i.e. `TorchVersion.__new__(TorchVersion, "<version>")`.
It carries no state (no `BUILD`), and other `str` subclasses and unlisted
classes are still rejected.

Is allowlisting it by default the direction you want (versus asking users to
store `str(torch.__version__)`)? If so, could a maintainer mark this
`actionable`? I'll wait for a go-ahead before opening the PR.
```

If a maintainer says "no, use `str(torch.__version__)`", stop and don't open the PR.

## Step 2 — PR (only after a maintainer agrees)

### Title

```
Allow TorchVersion in the weights_only unpickler
```

### Body

```markdown
Fixes #205005

`torch.__version__` is a `torch.torch_version.TorchVersion`, a `str` subclass.
Pickling it stores `GLOBAL torch.torch_version TorchVersion` plus `NEWOBJ` with
the version string. `TorchVersion` was not in `_get_allowed_globals()`, so any
checkpoint that stores `torch.__version__` as metadata failed to load with the
default `weights_only=True`:

    UnpicklingError: ... Unsupported global: GLOBAL torch.torch_version.TorchVersion
    was not an allowed global by default.

This PR adds `torch.torch_version.TorchVersion` to the default allowlist.

Why this is safe to allowlist: `TorchVersion` is a pure-Python `str` subclass
with `__slots__ = ()` and no custom `__reduce__`. Loading it only goes through
the existing `NEWOBJ` path (`cls.__new__(cls, *args)` for non-pybind11 classes),
with no `BUILD` state. Other `str` subclasses and unlisted classes are still
rejected.

Supported by @<maintainer who agreed on the issue>

## Tests

Added `test_weights_only_torch_version` to `test/test_serialization.py`: saves a
dict containing `torch.__version__` and a tensor, loads it with
`weights_only=True`, and checks the type, equality and a version comparison
after loading.

Checked locally on a CPU build of torch 2.15 with only
`torch/_weights_only_unpickler.py` overlaid (I did not build torch from source
and could not import the full `test_serialization.py` against that older
build, so I ran the new test as a stand-alone `TestCase`):
- with the unpatched unpickler the new test errors
- with the patch it passes
- also checked by hand: ordinary state_dict / `OrderedDict` checkpoints still
  load, `str(torch.__version__)` still loads, and an arbitrary class and a
  different `str` subclass are still rejected with `UnpicklingError`
Not run: `lintrunner`, the full `test_serialization.py`, CUDA.

## Agent details (if applicable)

- **Tool**: Claude (Anthropic) via the claude.ai chat interface. Not an
  autonomous agent; it had no write access to my fork or this PR.
- **What the AI did**: Helped find the issue, wrote the patch and test, ran the
  checks described above in a sandbox, and drafted this description.
- **What I did**: [Fill in honestly: reviewed the diff, ran the test and lint
  locally, ...], applied the patch to my own fork, and I am responsible for
  this PR and will respond to review feedback myself.
```

(Remove the `Supported by` line if no maintainer has agreed yet; the bot
checks for either an `actionable` issue link or that line.)

### Steps

1. Fork `pytorch/pytorch` (if you haven't), clone it, then **use a new branch**
   (your first PR is on your fork's `main`; don't push to it):
   `git checkout -b allow-torch-version-weights-only`
2. `git am pytorch-0004-weights-only-allow-TorchVersion.patch`, then
   `git commit --amend --reset-author --no-edit`
3. Run `python test/test_serialization.py -k "weights_only"` and `lintrunner`.
4. Read `AI_POLICY.md` and follow it for the disclosure.
5. Push, open the PR, paste the text above.

## What I could not verify

- The full `test_serialization.py` and `lintrunner` (see PR text).
- Whether maintainers want this allowlisted by default. That is a policy
  decision, which is why Step 1 comes first.
