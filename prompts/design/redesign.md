---
name: redesign
description: Plan or execute a UI redesign
phase: implement
modifies_repository: true
skills:
  primary:
    - frontend-design
    - high-end-visual-design
  supporting:
    - taste-design
    - enhance-prompt
inputs:
  - repository
  - redesign_goal
outputs:
  - redesign-plan-or-diff
---

# Redesign

## Goal
Redesign a surface without losing product identity.

## Constraints
- Confirm whether code edits or Stitch-first workflow is desired.
- Do not discard existing brand tokens casually.

## Skills
Code path: `frontend-design` + `high-end-visual-design`.
Stitch path: `enhance-prompt` + `taste-design`.

## Output
Plan first if scope is large; otherwise implement the smallest vertical slice.
