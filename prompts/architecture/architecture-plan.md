---
name: architecture-plan
description: Plan an architecture change with decisions captured
phase: plan
modifies_repository: false
skills:
  primary:
    - grill-with-docs
    - improve-codebase-architecture
  supporting:
    - grill-me
    - ponytail
inputs:
  - repository
  - goal
outputs:
  - plan
  - adrs-optional
---

# Architecture plan

## Goal
Design a minimal change plan for an architectural goal.

## Constraints
- Default read-only. Write ADRs only if user asks.
- Prefer the smallest plan that works (`ponytail`).

## Skills
`grill-with-docs`, `improve-codebase-architecture`.

## Output
- Goals / non-goals
- Options considered
- Chosen approach + sequence
- Verification plan
