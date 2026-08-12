#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PYTHONPATH="$ROOT/scripts/lib"
PROFILE="core"
SKILLS_DIR=""
DRY_RUN=0
FORCE=0
JSON=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --profile) PROFILE="$2"; shift 2 ;;
    --skills-dir) SKILLS_DIR="$2"; shift 2 ;;
    --dry-run) DRY_RUN=1; shift ;;
    --force) FORCE=1; shift ;;
    --json) JSON=1; shift ;;
    *) echo "Unknown arg: $1" >&2; exit 2 ;;
  esac
done
ARGS=()
[[ -n "$SKILLS_DIR" ]] && ARGS+=(--skills-dir "$SKILLS_DIR")
ARGS+=(install --profile "$PROFILE")
[[ "$DRY_RUN" -eq 1 ]] && ARGS+=(--dry-run)
[[ "$FORCE" -eq 1 ]] && ARGS+=(--force)
[[ "$JSON" -eq 1 ]] && ARGS+=(--json)
python -m workbench "${ARGS[@]}"
