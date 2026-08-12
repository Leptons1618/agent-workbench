---
name: repository-cleanup
description: Find dead weight and safe deletions
phase: audit
modifies_repository: false
skills:
  primary:
    - ponytail-audit
  supporting:
    - ponytail-review
inputs:
  - repository
outputs:
  - deletion-candidates
  - simplify-candidates
---

# Repository cleanup

## Goal
Identify what can be deleted or simplified safely.

## Constraints
- Default read-only. Deletions only after explicit approval.
- No drive-by renames.

## Skills
`ponytail-audit`, then `ponytail-review` on proposed diffs if user approves cleanup.

## Output
Ranked list: delete / replace with stdlib / simplify — with paths.
