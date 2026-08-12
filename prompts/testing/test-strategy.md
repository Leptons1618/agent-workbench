---
name: test-strategy
description: Propose a minimal practical test strategy
phase: plan
modifies_repository: false
skills:
  primary:
    - ponytail
  supporting:
    - agent-browser
inputs:
  - repository
  - risk_areas
outputs:
  - test-strategy
---

# Test strategy

## Goal
Define the smallest test strategy that protects critical behavior.

## Constraints
- Prefer existing test runners.
- Avoid introducing new frameworks unless necessary.

## Skills
`ponytail`; `agent-browser` for critical UI paths if needed.

## Output
Test layers, critical paths, and gaps.
