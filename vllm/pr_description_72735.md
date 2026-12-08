### Motivation

`POST /v2/embed` accepts a heterogeneous `inputs` array whose items may each
contain text, an image, or both. `ServingEmbedding._build_cohere_response_from_ctx()`
decides how to split `prompt_tokens` into `input_tokens` and `image_tokens`
with a request-wide `has_image_input` flag: as soon as one item contains an
image, every prompt token in the request is billed as an image token.

For the request below, the response currently reports
`{"input_tokens": 0, "image_tokens": 8}`; the text-only item's 3 tokens are
lost from `input_tokens`.

```json
{
  "model": "multimodal-embedding-model",
  "inputs": [
    {"content": [{"type": "text", "text": "A blue square."}]},
    {"content": [{"type": "image_url", "image_url": {"url": "data:image/png;base64,..."}}]}
  ],
  "embedding_types": ["float"]
}
```

This corrupts billed-unit metadata used by clients for quota, billing, and
telemetry. Fixes #72735.

### Modifications

- In `vllm/entrypoints/pooling/embed/serving.py`, classify each request item
  independently:
  - `inputs`: an item is an image item if any of its content parts has
    `type == "image_url"`;
  - `images`: every item is an image item;
  - `texts`: every item is a text item.
- Sum `image_tokens` from the `prompt_token_ids` of the corresponding
  `PoolingRequestOutput`, and keep `input_tokens = total_tokens - image_tokens`.
- Add regression tests in
  `tests/entrypoints/pooling/embed/test_io_processor.py` for mixed,
  text-only, and image-only batches.

### Result

For the mixed example above the billed units become
`{"input_tokens": 3, "image_tokens": 5}`. Text-only and image-only requests
keep their existing accounting.

Tests added:

```bash
.venv/bin/python -m pytest \
  tests/entrypoints/pooling/embed/test_io_processor.py \
  -k CohereBilledUnits -v
```

Validation performed on branch commit `5f0fe02`:

- Python 3.11.7, CPU-only PyTorch 2.14.0+cpu, `VLLM_TARGET_DEVICE=cpu`
- `pytest tests/entrypoints/pooling/embed/test_io_processor.py -q`
  → `77 passed in 33.37s`
- New tests only (`-k CohereBilledUnits -v`)
  → `3 passed, 74 deselected in 1.95s`

### Duplicate check

Searched open issues and PRs for `72735`, `cohere embed billed_units`, and
`cohere image_tokens` on 2026-12-08; no open PR covered this behavior.

### AI assistance

AI assistance was used to analyze the issue, draft the patch, and write the
tests. The human submitter must review every changed line, run the tests, and
be able to defend the change end-to-end.
