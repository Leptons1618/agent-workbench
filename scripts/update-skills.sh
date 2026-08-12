#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PYTHONPATH="$ROOT/scripts/lib"
SKILLS_DIR=""
YES=0
JSON=0
SKILLS=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --skills-dir) SKILLS_DIR="$2"; shift 2 ;;
    --yes) YES=1; shift ;;
    --json) JSON=1; shift ;;
    --*) echo "Unknown arg: $1" >&2; exit 2 ;;
    *) SKILLS+=("$1"); shift ;;
  esac
done
if [[ ${#SKILLS[@]} -eq 0 ]]; then
  echo "Usage: ./scripts/update-skills.sh [--yes] <skill-id> [skill-id...]" >&2
  exit 2
fi
ARGS=()
[[ -n "$SKILLS_DIR" ]] && ARGS+=(--skills-dir "$SKILLS_DIR")
ARGS+=(update "${SKILLS[@]}")
[[ "$YES" -eq 1 ]] && ARGS+=(--yes)
[[ "$JSON" -eq 1 ]] && ARGS+=(--json)
python -m workbench "${ARGS[@]}"
