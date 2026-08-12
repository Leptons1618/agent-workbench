---
name: architecture-refactor
description: Execute a planned architecture refactor carefully
phase: implement
modifies_repository: true
skills:
  primary:
    - improve-codebase-architecture
    - ponytail
  supporting:
    - ponytail-review
    - ponytail-debt
inputs:
  - repository
  - approved_plan
outputs:
  - diff
  - verification
---

# Architecture refactor

## Goal
Implement an approved architecture plan with minimal blast radius.

## Constraints
- Modify only what the plan requires.
- Stop and ask if the plan is missing.

## Skills
`improve-codebase-architecture`, `ponytail`. Review with `ponytail-review` before finalizing.

## Output
- Change summary
- Verification commands/results
- Follow-ups / `ponytail:` debt notes if intentional shortcuts remain
