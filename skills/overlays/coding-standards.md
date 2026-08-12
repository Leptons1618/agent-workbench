# Coding standards (workbench overlay)

Applies on top of upstream skills. Does not replace them.

## Precedence

upstream skill → workbench defaults → this overlay → project instructions → current user request

## Standards

- Match the repository's existing style; do not introduce a second style guide.
- Prefer standard library and already-installed tools.
- No speculative abstractions or config for values that never change.
- Delete dead code when you touch a area and the user asked for cleanup; otherwise leave unrelated code alone.
- Never commit secrets. Never add `.env` values to git.
- Tests: add or update when changing behavior in a tested codebase; do not invent a large test framework.
