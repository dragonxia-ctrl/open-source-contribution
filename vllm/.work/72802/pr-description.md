### Motivation

Clients can reduce upload size for large JSON requests, including batches of embedding inputs and base64-encoded images, by compressing the request body. This change adds support for these requests to the Python OpenAI-compatible server. Fixes #72686.

### Changes

- Clients opt in per request with `Content-Encoding: zstd` or `Content-Encoding: br`. No server flag is required. Absent and `identity` encodings pass through unchanged.
- The middleware limits both compressed and decoded sizes using `VLLM_HTTP_MAX_REQUEST_BODY_SIZE`. The default is 32 MiB. Setting it to zero retains the 32 MiB cap for compressed requests.
- Unsupported encodings return HTTP 415, malformed compressed data returns 400 and oversized bodies return 413.
- Authentication runs before decompression. The middleware removes `Content-Encoding`, updates `Content-Length`, delivers the decoded body once and then forwards reads to the original ASGI channel so disconnect listeners keep working.
- Add `zstandard >= 0.23.0` and `brotli >= 1.2.1`, update test dependency locks and document client usage in the OpenAI-compatible server guide.

### Example

```bash
zstd -c request.json | curl http://localhost:8000/v1/embeddings \
    -H 'Content-Type: application/json' \
    -H 'Content-Encoding: zstd' \
    --data-binary @-
```

### Validation

The middleware tests ran in a sparse Windows checkout with Python 3.14.6, Brotli 1.2.1 and zstandard 0.25.0 using CPU settings. Repository-wide fixtures and pytest plugin autoloading were disabled.

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 VLLM_TARGET_DEVICE=cpu python -B -m pytest --noconftest -p no:cacheprovider -q \
    tests/entrypoints/unit_tests/serve/middleware/test_request_decompression.py
```

```text
11 passed, 1 warning in 1.56s
```

The warning concerns Starlette's use of `httpx` for TestClient. A separate FastAPI check verified identical JSON responses for plain, identity, zstd and Brotli requests while a disconnect listener was waiting. With vLLM's middleware registration enabled, both codecs returned 401 for unauthenticated requests with malformed data, 400 for the same requests with authentication and 200 for valid authenticated bodies. No model server or GPU evaluation was run.

### Duplicate check

On 2026-12-14, searches of open PRs for `72686`, `"Content-Encoding" "zstd"` and `"request body" "brotli"` found only this PR.

### AI assistance

AI assistance was used to design and implement the middleware, write tests and documentation, rebase the branch, and run the targeted checks.
