#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PYTHONPATH="$ROOT/scripts/lib"

PROFILE="core"
PROJECT=""
SKILLS_DIR=""
DRY_RUN=0
FORCE=0
YES=0
JSON=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --profile) PROFILE="$2"; shift 2 ;;
    --skills-dir) SKILLS_DIR="$2"; shift 2 ;;
    --dry-run) DRY_RUN=1; shift ;;
    --force) FORCE=1; shift ;;
    --yes) YES=1; shift ;;
    --json) JSON=1; shift ;;
    --help|-h)
      echo "Usage: ./scripts/bootstrap.sh [--profile core|frontend|design|full] [--skills-dir DIR] [--dry-run]"
      echo "       ./scripts/bootstrap.sh /path/to/project [--yes] [--force]"
      exit 0
      ;;
    *)
      if [[ -z "$PROJECT" && "$1" != -* ]]; then
        PROJECT="$1"; shift
      else
        echo "Unknown arg: $1" >&2; exit 2
      fi
      ;;
  esac
done

ARGS=()
[[ -n "$SKILLS_DIR" ]] && ARGS+=(--skills-dir "$SKILLS_DIR")

if [[ -n "$PROJECT" ]]; then
  ARGS+=(project-bootstrap "$PROJECT")
  [[ "$FORCE" -eq 1 ]] && ARGS+=(--force)
  [[ "$YES" -eq 1 ]] && ARGS+=(--yes)
else
  ARGS+=(bootstrap --profile "$PROFILE")
  [[ "$DRY_RUN" -eq 1 ]] && ARGS+=(--dry-run)
  [[ "$FORCE" -eq 1 ]] && ARGS+=(--force)
fi
[[ "$JSON" -eq 1 ]] && ARGS+=(--json)

echo "python -m workbench ${ARGS[*]}"
python -m workbench "${ARGS[@]}"
