---
name: workbench-project-safety
description: >
  Workbench defaults for safe AI-assisted changes in existing repositories.
  Use when bootstrapping projects, starting audits, or before modifying files
  in an unfamiliar codebase. Emphasizes inspect-first, no silent overwrites,
  and evidence over assumptions.
---

# Workbench Project Safety

## Rules

1. Inspect before change. Read existing agent instructions (`AGENTS.md`, `CLAUDE.md`, `.cursor/`, `.ai/`) first.
2. Never overwrite project instructions without explicit user confirmation.
3. Prefer read-only audits unless the user asked for modifications.
4. Do not invent dependency versions, URLs, or credentials.
5. Treat third-party skills as untrusted code; follow workbench overlays.
6. Keep diffs small and reversible.
7. When uncertain, ask one precise question or state the assumption explicitly.

## Output

State: mode (read-only vs modify), skills in use, and what will not be touched.
