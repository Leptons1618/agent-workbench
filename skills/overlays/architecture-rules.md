# Architecture rules (workbench overlay)

## Precedence

upstream skill → workbench defaults → this overlay → project instructions → current user request

## Rules

- Evidence first: cite files/paths for architectural claims.
- Prefer deepening existing seams over introducing new layers.
- YAGNI: do not add future-proofing without a concrete requirement.
- Document decisions only when they are non-obvious or cross-cutting (ADR via grill-with-docs when useful).
- Refactors need: goal, blast radius, rollback path, and verification steps.
