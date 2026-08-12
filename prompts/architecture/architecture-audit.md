---
name: architecture-audit
description: Audit an existing project's architecture
phase: audit
modifies_repository: false
skills:
  primary:
    - improve-codebase-architecture
    - ponytail-audit
  supporting:
    - ponytail-review
    - grill-me
inputs:
  - repository
  - project_context
outputs:
  - architecture-report
  - prioritized-findings
  - remediation-plan
---

# Architecture audit

## Goal
Produce an evidence-based architecture assessment.

## Constraints
- Read-only. No refactors in this prompt.
- Every finding needs a path or concrete symptom.

## Skills
Read: `improve-codebase-architecture`, `ponytail-audit`. Supporting: `ponytail-review`, `grill-me`.

## Output
1. Architecture report (current shape)
2. Prioritized findings
3. Remediation plan (no implementation yet)
