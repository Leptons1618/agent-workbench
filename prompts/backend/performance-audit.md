---
name: performance-audit
description: Find performance hotspots with evidence
phase: audit
modifies_repository: false
skills:
  primary:
    - vercel-react-best-practices
  supporting:
    - ponytail-audit
    - data-visualization
inputs:
  - repository
outputs:
  - performance-findings
---

# Performance audit

## Goal
Identify likely performance issues with file-level evidence.

## Constraints
- Read-only.
- For React/Next, use `vercel-react-best-practices`. For other stacks, measure/inspect before recommending.

## Output
Hotspots, hypothesized impact, and next measurement steps.
