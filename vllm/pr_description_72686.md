### Motivation

Large JSON requests (base64-encoded images, batches of embedding inputs) can
cost more to upload than the same JSON compressed on the client. The Python
OpenAI-compatible frontend currently ignores `Content-Encoding`, so clients
cannot send zstd- or Brotli-compressed request bodies.

Add opt-in request decompression for `Content-Encoding: zstd` and `br`, with
bounded compressed and decoded sizes so a small request cannot expand without
limit. Requests without a recognized encoding are unchanged. Fixes #72686.

### Modifications

- Add `zstandard >= 0.23.0` and `brotli >= 1.1.0` to
  `requirements/common.txt`.
- Add `vllm/entrypoints/serve/middleware/decompress.py`:
  - `RequestDecompressionMiddleware` handles HTTP requests whose
    `Content-Encoding` is `zstd` or `br`;
  - compressed input and decoded output are both capped at
    `VLLM_HTTP_MAX_REQUEST_BODY_SIZE` (default 32 MiB; a zero value falls back
    to the 32 MiB bound because decompression always needs a limit);
  - malformed bodies return 400, oversized bodies 413, and unsupported
    encodings 415;
  - after decoding, the middleware removes `Content-Encoding` and rewrites
    `Content-Length` before replaying the body to the app.
- Register the middleware in
  `vllm/entrypoints/serve/middleware/register.py`. It is added before the
  authentication middleware, so authentication remains outermost and rejects
  unauthenticated requests before any decompression work.
- Add CPU tests in
  `tests/entrypoints/serve/middleware/test_request_decompression.py` covering
  zstd/brotli round trips, pass-through, header rewriting, unsupported
  encodings, malformed bodies, and both size limits.

### Result

A client can now send:

```bash
zstd -c request.json | curl -X POST http://localhost:8000/v1/embeddings \
  -H 'Content-Type: application/json' \
  -H 'Content-Encoding: zstd' \
  --data-binary @-
```

and the endpoint sees the same JSON as an uncompressed POST. Brotli (`br`)
works the same way. Existing clients are unaffected.

Tests added:

```bash
.venv/bin/python -m pytest \
  tests/entrypoints/serve/middleware/test_request_decompression.py -v
```

Validation performed on branch commit `1800d52`:

- Python 3.11.7, CPU-only PyTorch 2.14.0+cpu, `VLLM_TARGET_DEVICE=cpu`
- `pytest tests/entrypoints/serve/middleware/test_request_decompression.py -q`
  → `9 passed in 4.16s`

### Design note

This adds two runtime dependencies. Before investing further, it is worth
asking maintainers in the issue whether the dependency addition and the
always-on middleware are acceptable; if they prefer an opt-in flag or a
different codec set, the middleware can be gated or trimmed.

### Duplicate check

Searched open issues and PRs for `72686`, `Content-Encoding zstd`, and
`compressed request body` on 2026-12-08; no open PR implemented request-body
decompression.

### AI assistance

AI assistance was used to design the middleware, draft the patch, and write
the tests. The human submitter must review every changed line, run the tests,
and be able to defend the change end-to-end.
