### Motivation

`HiSparseConnector.request_finished_all_groups()` currently only removes the
request from the scheduler-side `requests` table. If an external async prefix
GET is still in flight when the request is aborted, the pending host import
stays recorded. When every rank later reports `finished_recving` with an empty
`failed_recving` set, `update_connector_output()` calls
`finish_host_import(failed=False, restore=False)`, which still runs
`complete_host_import()`: one wasted import completion, plus host/GPU pages
held until the unneeded restores finish. There is no leak or correctness
issue, but the work is avoidable. Fixes #70055.

### Modifications

- In `HiSparseConnectorScheduler.update_connector_output()`, compute whether
  the request is still active (`request_id in self.requests`). A late ACK for
  a request that already finished/aborted is treated as a failed import
  (`failed=True`), so `finish_host_import()` drops the pending import instead
  of publishing pages and planning restores.
- `restore` continues to use the same active check.
- Add a regression test in
  `tests/v1/kv_connector/unit/test_hisparse_connector.py`: allocate a request,
  record a pending host import, remove the request from the scheduler table
  (abort), then deliver `finished_recving`. The test asserts that
  `complete_host_import` is not called and the pending import is cleared.

### Result

An ACK that arrives after the owning request is gone no longer completes a
host import for a released request. Normal, still-active imports are
unchanged.

Test added:

```bash
.venv/bin/python -m pytest \
  tests/v1/kv_connector/unit/test_hisparse_connector.py \
  -k late_import_ack -v
```

Validation performed on branch commit `136ebe3`:

- Python 3.11.7, CPU-only PyTorch 2.14.0+cpu, `VLLM_TARGET_DEVICE=cpu`
- `pytest tests/v1/kv_connector/unit/test_hisparse_connector.py -q`
  → `15 passed, 2 xfailed in 7.47s` (the two xfails are pre-existing)
- New test only (`-k late_import_ack -v`)
  → `1 passed, 16 deselected in 1.05s`

### Duplicate check

Searched open issues and PRs for `70055`, `HiSparse late import`, and
`complete_host_import abort` on 2026-12-08; no open PR covered this case.

### AI assistance

AI assistance was used to trace the connector path, draft the patch, and write
the test. The human submitter must review every changed line, run the test,
and be able to defend the change end-to-end.
