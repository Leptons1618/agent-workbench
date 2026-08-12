---
name: security-audit
description: Baseline security review using workbench safety rules
phase: audit
modifies_repository: false
skills:
  primary:
    - workbench-project-safety
  supporting:
    - ponytail-audit
inputs:
  - repository
outputs:
  - security-findings
---

# Security audit

## Goal
Perform a practical security pass on the repository.

## Constraints
- Read-only.
- No dedicated offensive security skill is installed; do not produce exploit PoCs.
- Focus on secrets, auth boundaries, injection surfaces, dependency risk, and unsafe defaults.

## Skills
`workbench-project-safety`, `ponytail-audit`.

## Output
Prioritized findings with file evidence and remediation suggestions.
