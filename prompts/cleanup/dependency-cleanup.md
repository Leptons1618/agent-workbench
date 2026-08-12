---
name: dependency-cleanup
description: Find unnecessary or overlapping dependencies
phase: audit
modifies_repository: false
skills:
  primary:
    - ponytail-audit
  supporting:
    - ponytail
inputs:
  - repository
outputs:
  - dependency-findings
---

# Dependency cleanup

## Goal
Reduce dependency surface without breaking behavior.

## Constraints
- Read-only unless user approves removals.
- Confirm usage with search before recommending removal.

## Skills
`ponytail-audit` / `ponytail`.

## Output
- Unused / redundant dependencies
- Suggested replacements (stdlib/native first)
- Risk notes
