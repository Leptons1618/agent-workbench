---
name: regression-audit
description: Hunt regression risks around a change
phase: verify
modifies_repository: false
skills:
  primary:
    - workbench-project-safety
  supporting:
    - agent-browser
    - ponytail-review
inputs:
  - repository
  - change_summary
outputs:
  - regression-risks
---

# Regression audit

## Goal
List likely regressions and how to check them.

## Constraints
- Read-only unless running existing tests.
- Focus on callers/seams touched by the change.

## Output
Risk list + verification commands.
