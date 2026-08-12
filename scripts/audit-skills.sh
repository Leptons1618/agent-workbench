#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PYTHONPATH="$ROOT/scripts/lib"
SKILLS_DIR=""
NO_SECURITY=0
JSON=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --skills-dir) SKILLS_DIR="$2"; shift 2 ;;
    --no-security) NO_SECURITY=1; shift ;;
    --json) JSON=1; shift ;;
    *) echo "Unknown arg: $1" >&2; exit 2 ;;
  esac
done
ARGS=()
[[ -n "$SKILLS_DIR" ]] && ARGS+=(--skills-dir "$SKILLS_DIR")
ARGS+=(audit)
[[ "$NO_SECURITY" -eq 1 ]] && ARGS+=(--no-security)
[[ "$JSON" -eq 1 ]] && ARGS+=(--json)
python -m workbench "${ARGS[@]}"
