---
name: backend-optimization
description: Apply approved backend/performance optimizations
phase: implement
modifies_repository: true
skills:
  primary:
    - ponytail
  supporting:
    - ponytail-review
inputs:
  - repository
  - approved_findings
outputs:
  - diff
  - verification
---

# Backend optimization

## Goal
Implement approved optimizations only.

## Constraints
- No speculative caching layers.
- Verify with existing benchmarks/tests when present.

## Skills
`ponytail`, then `ponytail-review`.

## Output
Diff + verification evidence.
