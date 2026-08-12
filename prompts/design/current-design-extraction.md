---
name: current-design-extraction
description: Extract the current design system from code
phase: discover
modifies_repository: false
skills:
  primary:
    - stitch-extract-design-md
  supporting:
    - design-md
    - taste-design
inputs:
  - repository
outputs:
  - design-md-draft
---

# Current design extraction

## Goal
Extract a DESIGN.md-like description from existing frontend code.

## Constraints
- Prefer read-only extraction.
- Do not invent a new brand; document what exists.

## Skills
Primary: `stitch-extract-design-md`. Supporting: `design-md`, `taste-design`.

## Output
Design tokens, typography, components, and anti-patterns observed.
