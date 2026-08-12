---
name: bootstrap-existing-project
description: Add AI workbench instructions to an existing project carefully
phase: bootstrap
modifies_repository: true
skills:
  primary:
    - workbench-project-safety
    - ponytail
  supporting:
    - find-skills
inputs:
  - repository
outputs:
  - project-ai-files
---

# Bootstrap existing project

## Goal
Install Agent Workbench project files without clobbering existing instructions.

## Constraints
- Inspect existing `AGENTS.md` / `CLAUDE.md` / `.cursor/` first.
- Do not overwrite without confirmation.
- Prefer `scripts/bootstrap.ps1|sh <project>`.

## Skills
`workbench-project-safety`, `ponytail`.

## Output
Created/skipped files report and recommended next prompt.
