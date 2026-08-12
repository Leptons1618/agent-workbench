---
name: challenge-assumptions
description: Stress-test a plan or design before implementation
phase: plan
modifies_repository: false
skills:
  primary:
    - grill-me
  supporting:
    - grill-with-docs
    - ponytail
inputs:
  - plan_or_design
outputs:
  - challenged-assumptions
  - revised-plan
---

# Challenge assumptions

## Goal
Expose weak assumptions in a plan before coding.

## Constraints
- Read-only unless user asks to write ADRs.
- Ask sharp questions; do not rubber-stamp.

## Skills
Primary: `grill-me`. If ADRs/glossary are wanted: `grill-with-docs`.

## Output
- Assumptions challenged
- Decisions that must be made
- Revised plan (concise)
