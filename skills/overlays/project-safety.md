# Project safety (workbench overlay)

## Precedence

upstream skill → workbench defaults → this overlay → project instructions → current user request

## Hard rules

1. Do not modify `~/.agents/skills` unless the user explicitly runs an install/update command targeting that directory.
2. Do not overwrite `AGENTS.md` / `CLAUDE.md` without confirmation.
3. Do not run destructive git commands unless explicitly requested.
4. Do not install skills from `source.type: unknown`.
5. Treat skill updates as supply-chain changes: show diff intent, require confirmation, record new checksum.
6. Default audits to read-only.
