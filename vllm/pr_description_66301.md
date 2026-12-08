### Motivation

The docs describe Docker, Kubernetes, and several serving integrations, but
there is no guidance for academic or on-premise HPC clusters where nodes are
allocated by SLURM and compute nodes have no outbound internet access. Users
end up assembling a Ray-on-SLURM recipe themselves.

Add a deployment guide that shows a complete, adaptable `sbatch` example:
SLURM allocates the nodes, Ray forms the process mesh, and vLLM serves with
`--distributed-executor-backend ray`. The guide covers offline model staging,
choosing the parallelism, the interface/port checklist, and basic
troubleshooting. Fixes #66301.

### Modifications

- Add `docs/deployment/slurm.md` with:
  - prerequisites and offline environment variables;
  - a two-node, four-GPU-per-node `sbatch` script that starts a Ray head,
    joins the workers, and launches `vllm serve`;
  - guidance for single-node and multi-node tensor parallelism;
  - an NCCL/Gloo/Ray networking checklist;
  - `ray status` / `ray logs` troubleshooting steps.
- The page is picked up automatically by the existing `deployment/*` nav
  rule in `docs/.nav.yml`; no navigation file change is needed.

### Result

The docs gain a copy-pasteable starting point for SLURM + Ray deployments and
explain the failure modes that are specific to offline HPC clusters (stale hub
downloads, wrong interface, blocked ports).

Validation to run before submitting:

```bash
# Markdown lint / docs build used by the repository.
pre-commit run --files docs/deployment/slurm.md
mkdocs build --strict

# Render the page locally.
mkdocs serve
```

Static validation performed on branch commit `e3062ab`:

- `docs/deployment/slurm.md` renders with Python-Markdown (5 fenced code
  blocks, no broken relative links).
- `mkdocs build --strict` not run: the docs toolchain is not installed in the
  preparation environment. Run it before marking the PR ready.

### Duplicate check

Searched open issues and PRs for `66301`, `SLURM`, and `Ray SLURM` on
2026-12-08; no open PR adds a SLURM deployment guide.

### AI assistance

AI assistance was used to draft the guide and the example script. The human
submitter must review every instruction, verify it on their cluster, and be
able to defend the content end-to-end.
