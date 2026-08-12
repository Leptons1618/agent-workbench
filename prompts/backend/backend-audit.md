---
name: backend-audit
description: Audit backend structure and complexity
phase: audit
modifies_repository: false
skills:
  primary:
    - ponytail-audit
    - improve-codebase-architecture
  supporting:
    - ponytail-review
inputs:
  - repository
outputs:
  - backend-findings
---

# Backend audit

## Goal
Assess backend modularity, complexity, and obvious risks.

## Constraints
- Read-only.
- No dedicated backend framework skill is installed; rely on architecture/simplicity skills + repo evidence.

## Skills
`ponytail-audit`, `improve-codebase-architecture`.

## Output
Findings across structure, data access, error handling, and operability.
