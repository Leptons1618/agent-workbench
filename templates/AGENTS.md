# AGENTS.md (project template)

This project uses [Agent Workbench](../../README.md) conventions.

## Precedence

1. Upstream skill instructions
2. Workbench defaults / overlays (`skills/overlays/`)
3. This file and `.ai/` project instructions
4. The current user request (wins for the task at hand)

## Default behavior

- Inspect before changing.
- Prefer evidence over assumptions.
- Do not overwrite agent instruction files without explicit confirmation.
- Prefer the smallest relevant skill set from `.ai/skill-routing.md` / workbench `manifest/skill-routing.yaml`.
- Prefer simplicity (`ponytail`) unless complexity is justified.

## Project context

See `.ai/project-context.md`.

## Common workflows

See `.ai/workflows/` and the workbench `workflows/` directory.
