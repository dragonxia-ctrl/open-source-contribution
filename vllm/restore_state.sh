#!/usr/bin/env bash
# Restore and verify the vLLM contribution workspace snapshot from 2026-12-08.
#
# Usage:
#   bash restore_state.sh --check     # verify local state (default, no changes)
#   bash restore_state.sh --rebuild   # recreate /tmp/vllm_fork and /tmp/vllm_test_venv
#   bash restore_state.sh --online    # also query the five PRs on GitHub
#
# The GitHub token is read from ~/.git-credentials and is never printed.
set -uo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
INDEX_DIR="$(cd -- "$SCRIPT_DIR/.." && pwd)"
STATE_JSON="$SCRIPT_DIR/state.json"

FORK_DIR="${VLLM_FORK_DIR:-/tmp/vllm_fork}"
VENV_DIR="${VLLM_VENV_DIR:-/tmp/vllm_test_venv}"
FORK_URL="https://github.com/dragonxia-ctrl/vllm.git"
UPSTREAM_URL="https://github.com/vllm-project/vllm.git"

# Baseline commit that was validated before this snapshot was committed.
INDEX_BASELINE="381e3ccbc510054b1f6deeca1fa0a1690e159b09"
BASE_SHA="dc0702a0459636bc09e243e5212f67c8cc707939"

BRANCHES=(
  "fix/72735-cohere-embed-billing"
  "fix/70055-hisparse-late-ack"
  "feat/72686-request-body-decompression"
  "feat/49973-ubuntu-2604-image"
  "docs/66301-slurm-ray-deployment"
)
SHAS=(
  "5f0fe02442eab08c5ca9af45a17150b6a9d0359e"
  "136ebe3999b228990a72fd7709900f6684c3fac7"
  "1800d52ca7138c6e39c6e8288721f46198f6a41e"
  "4db9987c593ab1d4fb3e65f0aba1bbe2cb340c99"
  "e3062ab4d8b9416f9e168334632b6a2dad5ab49c"
)
PRS=(72800 72801 72802 72803 72804)

MODE="check"
ONLINE=0
FAILURES=0
WARNINGS=0

usage() {
  cat <<'EOF'
Usage: bash restore_state.sh [MODE] [OPTIONS]

Modes:
  --check       Verify the repository, fork branches, and test venv (default).
  --rebuild     Recreate missing /tmp/vllm_fork and /tmp/vllm_test_venv.
  --online      Also query the five draft PRs through the GitHub API.

Environment overrides:
  VLLM_FORK_DIR   fork checkout path (default: /tmp/vllm_fork)
  VLLM_VENV_DIR   test venv path     (default: /tmp/vllm_test_venv)

Examples:
  bash restore_state.sh --check
  bash restore_state.sh --rebuild
  bash restore_state.sh --check --online
EOF
}

ok()   { printf '  [OK]   %s\n' "$*"; }
warn() { printf '  [WARN] %s\n' "$*"; WARNINGS=$((WARNINGS + 1)); }
fail() { printf '  [FAIL] %s\n' "$*"; FAILURES=$((FAILURES + 1)); }

while (($#)); do
  case "$1" in
    --check)   MODE="check" ;;
    --rebuild) MODE="rebuild" ;;
    --online)  ONLINE=1 ;;
    -h|--help) usage; exit 0 ;;
    *) printf 'Unknown argument: %s\n\n' "$1" >&2; usage; exit 2 ;;
  esac
  shift
done

check_index() {
  printf '\n[1/4] Index repository\n'
  if [ ! -d "$INDEX_DIR/.git" ]; then
    fail "not a git repository: $INDEX_DIR"
    return
  fi

  local head
  head="$(git -C "$INDEX_DIR" rev-parse HEAD 2>/dev/null || true)"
  if [ -z "$head" ]; then
    fail "cannot read HEAD in $INDEX_DIR"
    return
  fi
  if [ "$head" = "$INDEX_BASELINE" ]; then
    ok "HEAD is the snapshot baseline: ${head:0:7}"
  elif git -C "$INDEX_DIR" merge-base --is-ancestor "$INDEX_BASELINE" "$head" 2>/dev/null; then
    ok "HEAD ${head:0:7} contains the snapshot baseline ${INDEX_BASELINE:0:7}"
  else
    warn "HEAD ${head:0:7} does not contain baseline ${INDEX_BASELINE:0:7}"
  fi

  local dirty
  dirty="$(git -C "$INDEX_DIR" status --porcelain 2>/dev/null | head -n 5)"
  if [ -z "$dirty" ]; then
    ok "working tree is clean"
  else
    warn "working tree has uncommitted changes:"
    printf '%s\n' "$dirty" | sed 's/^/         /'
  fi

  local remote
  remote="$(git -C "$INDEX_DIR" remote get-url origin 2>/dev/null || true)"
  if printf '%s' "$remote" | grep -q 'dragonxia-ctrl/open-source-contribution'; then
    ok "origin is $remote"
  else
    warn "unexpected origin: ${remote:-<none>}"
  fi
}

check_fork() {
  printf '\n[2/4] vLLM fork\n'
  if [ ! -d "$FORK_DIR/.git" ]; then
    fail "fork checkout missing: $FORK_DIR (run: bash $0 --rebuild)"
    return
  fi

  if git -C "$FORK_DIR" cat-file -e "${BASE_SHA}^{commit}" 2>/dev/null; then
    ok "base commit present: ${BASE_SHA:0:7}"
  else
    warn "base commit ${BASE_SHA:0:7} is not present; fetch or rebuild"
  fi

  local i branch expected actual_local actual_remote
  for i in "${!BRANCHES[@]}"; do
    branch="${BRANCHES[$i]}"
    expected="${SHAS[$i]}"
    actual_local="$(git -C "$FORK_DIR" rev-parse --verify "refs/heads/$branch" 2>/dev/null || true)"
    actual_remote="$(git -C "$FORK_DIR" rev-parse --verify "refs/remotes/origin/$branch" 2>/dev/null || true)"

    if [ -n "$actual_local" ] && [ "$actual_local" = "$expected" ]; then
      ok "local $branch @ ${expected:0:7}"
    elif [ -n "$actual_remote" ] && [ "$actual_remote" = "$expected" ]; then
      warn "origin/$branch matches ${expected:0:7}, but local branch is missing or stale"
      printf '         restore with: git -C %q branch --track %q origin/%q\n' \
        "$FORK_DIR" "$branch" "$branch"
    elif [ -n "$actual_local" ] || [ -n "$actual_remote" ]; then
      warn "$branch has moved (local=${actual_local:0:7}, origin=${actual_remote:0:7}, snapshot=${expected:0:7})"
    else
      fail "branch missing locally and on origin: $branch (run --rebuild)"
    fi
  done
}

check_venv() {
  printf '\n[3/4] Test environment\n'
  if [ ! -x "$VENV_DIR/bin/python" ]; then
    fail "venv missing: $VENV_DIR (run: bash $0 --rebuild)"
    return
  fi

  local pyver
  pyver="$("$VENV_DIR/bin/python" -c 'import sys; print(".".join(map(str, sys.version_info[:3])))' 2>/dev/null || true)"
  if [ -n "$pyver" ]; then
    ok "python $pyver at $VENV_DIR"
  else
    fail "venv python is not runnable: $VENV_DIR/bin/python"
    return
  fi

  if (
    cd "$FORK_DIR" 2>/dev/null || exit 1
    VLLM_FORK_DIR="$FORK_DIR" VLLM_TARGET_DEVICE=cpu "$VENV_DIR/bin/python" - <<'PY'
import importlib.metadata as md
import importlib.util
import os
import sys

import torch
import vllm

expected_root = os.path.realpath(os.environ["VLLM_FORK_DIR"])
vllm_path = os.path.realpath(vllm.__file__)
if not vllm_path.startswith(expected_root + os.sep):
    print(f"  vllm imported from {vllm_path}, expected under {expected_root}")
    sys.exit(1)

version = md.version("vllm")
print(f"  torch {torch.__version__}, vllm {version}")
if "+cpu" not in torch.__version__:
    print("  torch is not CPU-only")
    sys.exit(1)

required = ("tblib", "zstandard", "brotli", "pytest", "dockerfile_parse", "hcl2", "markdown")
missing = [name for name in required if importlib.util.find_spec(name) is None]
if missing:
    print("  missing modules: " + ", ".join(missing))
    sys.exit(1)
PY
  ); then
    ok "editable vLLM, CPU torch, and test dependencies are importable"
  else
    fail "test environment is incomplete (run: bash $0 --rebuild)"
  fi
}

check_state_json() {
  printf '\n[4/4] State files\n'
  if [ ! -f "$STATE_JSON" ]; then
    fail "missing $STATE_JSON"
    return
  fi
  if python3 -m json.tool "$STATE_JSON" >/dev/null 2>&1; then
    ok "state.json is valid JSON"
  else
    fail "state.json is not valid JSON"
  fi
}

rebuild_fork() {
  printf '\n[rebuild] vLLM fork\n'
  if [ -d "$FORK_DIR/.git" ]; then
    if git -C "$FORK_DIR" fetch --depth=2 origin '+refs/heads/*:refs/remotes/origin/*'; then
      ok "fetched origin branches"
    else
      fail "git fetch failed for $FORK_DIR"
      return
    fi
  else
    mkdir -p "$(dirname "$FORK_DIR")"
    if git clone --depth 2 --no-single-branch "$FORK_URL" "$FORK_DIR"; then
      ok "cloned $FORK_URL"
    else
      fail "git clone failed: $FORK_URL"
      return
    fi
  fi

  if ! git -C "$FORK_DIR" remote get-url upstream >/dev/null 2>&1; then
    git -C "$FORK_DIR" remote add upstream "$UPSTREAM_URL" || warn "could not add upstream remote"
  fi
  if git -C "$FORK_DIR" fetch upstream main --depth=50; then
    ok "fetched upstream main"
  else
    warn "could not fetch upstream main (offline?)"
  fi

  local i branch
  for i in "${!BRANCHES[@]}"; do
    branch="${BRANCHES[$i]}"
    if git -C "$FORK_DIR" show-ref --verify --quiet "refs/heads/$branch"; then
      continue
    fi
    if ! git -C "$FORK_DIR" show-ref --verify --quiet "refs/remotes/origin/$branch"; then
      git -C "$FORK_DIR" fetch origin "$branch" || {
        fail "could not fetch origin/$branch"
        continue
      }
    fi
    if git -C "$FORK_DIR" branch --track "$branch" "origin/$branch"; then
      ok "created local branch $branch"
    else
      warn "could not create local branch $branch"
    fi
  done
}

rebuild_venv() {
  printf '\n[rebuild] Python test environment\n'
  if ! command -v python3.11 >/dev/null 2>&1; then
    fail "python3.11 is required but was not found"
    return
  fi

  if ! python3.11 -m venv "$VENV_DIR"; then
    fail "could not create venv at $VENV_DIR"
    return
  fi
  ok "venv ready at $VENV_DIR"

  if ! "$VENV_DIR/bin/pip" install --upgrade pip wheel; then
    fail "pip bootstrap failed"
    return
  fi
  if ! "$VENV_DIR/bin/pip" install "torch==2.14.0" --index-url https://download.pytorch.org/whl/cpu; then
    fail "CPU torch install failed"
    return
  fi
  if ! (
    cd "$FORK_DIR" || exit 1
    VLLM_TARGET_DEVICE=empty "$VENV_DIR/bin/pip" install -e .
  ); then
    fail "editable vLLM install failed"
    return
  fi
  if ! "$VENV_DIR/bin/pip" install \
    "pytest==9.2.0" \
    "tblib==3.2.2" \
    "zstandard==0.26.0" \
    "brotli==1.2.1" \
    "dockerfile-parse==2.0.1" \
    "python-hcl2==8.2.0" \
    "Markdown==3.11.4"; then
    fail "test dependency install failed"
    return
  fi
  ok "installed vLLM and test dependencies"
}

online_check() {
  printf '\n[online] GitHub PR status\n'
  if ! command -v curl >/dev/null 2>&1; then
    warn "curl not found; skipping online check"
    return
  fi
  if ! command -v jq >/dev/null 2>&1; then
    warn "jq not found; skipping online check"
    return
  fi
  if [ ! -f "$HOME/.git-credentials" ]; then
    warn "~/.git-credentials not found; skipping online check"
    return
  fi

  local token
  token="$(sed -nE 's#^https://[^:]+:([^@]+)@github\.com$#\1#p' "$HOME/.git-credentials" | head -n 1)"
  if [ -z "$token" ]; then
    warn "no GitHub token found in ~/.git-credentials; skipping online check"
    return
  fi

  local i pr response state draft head expected
  for i in "${!PRS[@]}"; do
    pr="${PRS[$i]}"
    expected="${SHAS[$i]}"
    response="$(curl -fsSL -H "Authorization: Bearer $token" \
      "https://api.github.com/repos/vllm-project/vllm/pulls/$pr" 2>/dev/null || true)"
    if [ -z "$response" ]; then
      warn "#$pr could not be queried"
      continue
    fi
    state="$(printf '%s' "$response" | jq -r '.state // "unknown"')"
    draft="$(printf '%s' "$response" | jq -r '.draft // false')"
    head="$(printf '%s' "$response" | jq -r '.head.sha // ""')"
    if [ "$head" = "$expected" ]; then
      ok "#$pr state=$state draft=$draft head=${head:0:7} (matches snapshot)"
    else
      warn "#$pr state=$state draft=$draft head=${head:0:7} != snapshot ${expected:0:7}"
    fi
  done
  unset token
}

if [ "$MODE" = "rebuild" ]; then
  rebuild_fork
  rebuild_venv
fi

check_index
check_fork
check_venv
check_state_json

if [ "$ONLINE" -eq 1 ]; then
  online_check
fi

printf '\nNext steps:\n'
cat <<'EOF'
  1. Read STATE.md for the full snapshot and pending work.
  2. Human-review each diff and re-run the tests listed in STATE.md.
  3. Only after validation, mark the draft PRs ready for review one at a time.
  4. Never print or commit the token in ~/.git-credentials.
EOF

if [ "$FAILURES" -gt 0 ]; then
  printf '\n%d failure(s), %d warning(s).\n' "$FAILURES" "$WARNINGS"
  printf 'If /tmp was cleared, run: bash %s --rebuild\n' "$0"
  exit 1
fi

printf '\nAll required checks passed (%d warning(s)).\n' "$WARNINGS"
