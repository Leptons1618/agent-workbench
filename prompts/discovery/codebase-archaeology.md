---
name: codebase-archaeology
description: Trace history and seams for a risky area
phase: discover
modifies_repository: false
skills:
  primary:
    - improve-codebase-architecture
  supporting:
    - ponytail-audit
inputs:
  - repository
  - area_of_interest
outputs:
  - seam-map
  - dependency-notes
---

# Codebase archaeology

## Goal
Understand how a risky area evolved and which seams matter.

## Constraints
- Read-only.
- Prefer git history and call graphs over speculation.

## Skills
`improve-codebase-architecture`; optionally `ponytail-audit` for bloat signals.

## Output
- Seam map
- Ownership/boundaries
- Safe edit points
