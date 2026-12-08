### Motivation

vLLM's Dockerfile is already parameterized by `UBUNTU_VERSION`, but there is
no supported way to build an Ubuntu 26.04 image. Downstreams that need the
newer LTS either fork the Dockerfile or rebuild the base layers themselves.

Add opt-in Ubuntu 26.04 build targets while keeping the default image on
Ubuntu 24.04. gdrcopy does not publish an Ubuntu 26.04 package yet, so the
26.04 targets build without it; this is documented and does not affect the
existing images. Fixes #49973.

### Modifications

- `docker/Dockerfile`
  - Add `ARG INSTALL_GDRCOPY=true`.
  - Wrap the gdrcopy install in an `if` block so a target can skip it
    explicitly. Default behavior is unchanged.
- `docker/docker-bake.hcl`
  - Add `test-ubuntu2604` and `openai-ubuntu2604` targets with
    `UBUNTU_VERSION=26.04` and `INSTALL_GDRCOPY=false`.
  - Add `openai-ubuntu2604` to the `all` group.
- `docker/versions.json`
  - Add the new `INSTALL_GDRCOPY` default. (This file is generated; the
    submitter should re-run `python tools/generate_versions_json.py` after
    installing `dockerfile-parse` to confirm the checked-in entry matches.)
- `docs/getting_started/installation/gpu.cuda.inc.md`
  - Document the new bake target and the gdrcopy limitation.

### Result

The default targets and tags are unchanged. An operator can now build an opt-in
Ubuntu 26.04 image with:

```bash
cd docker
docker buildx bake openai-ubuntu2604
```

The resulting image has no gdrcopy-based GPUDirect RDMA support; the rest of
the image is the same vLLM build.

Validation to run before submitting:

```bash
# Check that bake resolves the new target and passes the arguments.
docker buildx bake -f docker/docker-bake.hcl --print openai-ubuntu2604

# Build the target.
docker buildx bake -f docker/docker-bake.hcl openai-ubuntu2604

# Smoke test the server from the built image.
docker run --rm --gpus all vllm:openai-ubuntu26.04 \
  --model Qwen/Qwen3-0.6B --max-model-len 1024
```

> The patch was prepared without Docker/GPU access, so these commands have not
> been executed. The submitter must run at least the build and smoke test on a
> machine with a 26.04-capable CUDA base image, and paste the output in the PR.

### Duplicate check

Searched open issues and PRs for `49973`, `ubuntu26.04`, and `ubuntu 26.04`
on 2026-12-08; no open PR added a 26.04 target.

### AI assistance

AI assistance was used to inspect the Docker parametrization, draft the patch,
and write the documentation. The human submitter must review every changed
line, run the build, and be able to defend the change end-to-end.
