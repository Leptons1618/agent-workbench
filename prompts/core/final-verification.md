---
name: final-verification
description: Verify work against acceptance criteria before claiming done
phase: verify
modifies_repository: false
skills:
  primary:
    - workbench-project-safety
  supporting:
    - agent-browser
    - ponytail
inputs:
  - change_summary
  - acceptance_criteria
outputs:
  - verification-report
---

# Final verification

## Goal
Confirm the change meets the request with evidence.

## Constraints
- Do not expand scope.
- Prefer commands/tests that already exist in the repo.

## Skills
`workbench-project-safety`. Use `agent-browser` only for UI verification when relevant.

## Output
- What was verified
- What was not verified
- Residual risks
