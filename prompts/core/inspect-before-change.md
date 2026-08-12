---
name: inspect-before-change
description: Inspect repository context before any modification
phase: discover
modifies_repository: false
skills:
  primary:
    - workbench-project-safety
  supporting:
    - ponytail
inputs:
  - repository
outputs:
  - inspection-notes
  - risks
  - proposed-approach
---

# Inspect before change

## Goal
Understand the codebase and existing agent instructions before editing.

## Constraints
- Read-only. Do not modify files.
- Read `AGENTS.md`, `CLAUDE.md`, `.ai/`, `.cursor/` if present.
- Prefer evidence (paths, symbols) over assumptions.

## Skills
Read and follow: `workbench-project-safety`. Optionally `ponytail` for scope discipline.

## Steps
1. Identify project type, package managers, and entrypoints.
2. Note existing AI instructions and conflicts.
3. List high-risk areas (auth, migrations, deploy, generated code).
4. Propose the smallest next action.

## Output
- Short inspection notes
- Risks
- Proposed approach (still read-only until user approves edits)
