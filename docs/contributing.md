# Contributing

## Principles

- Small diffs
- No invented skill sources
- Manifests stay human-editable YAML
- Scripts stay thin; logic in `scripts/lib/workbench.py`
- Do not vendor upstream skills without a clear reason

## Changing manifests

1. Update YAML
2. Dry-run install/audit
3. Document unresolved pins in notes

## Tests

Prefer running the scripts against a temporary skills directory (see README).

## Custom skills

Add under `skills/custom/` and register in `manifest/skills.yaml` with `source.type: local`.
