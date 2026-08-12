---
name: code-to-stitch
description: Move existing frontend code into Stitch
phase: migrate
modifies_repository: true
skills:
  primary:
    - stitch-code-to-design
  supporting:
    - stitch-extract-static-html
    - stitch-extract-design-md
    - stitch-upload-to-stitch
inputs:
  - repository
  - stitch_project
outputs:
  - stitch-assets
  - upload-result
---

# Code to Stitch

## Goal
Convert frontend code into Stitch-friendly artifacts and upload.

## Constraints
- Follow `stitch-code-to-design` as source of truth.
- Do not skip extraction steps.

## Skills
Primary: `stitch-code-to-design` (chains extract HTML, design md, upload).

## Output
Extracted assets + Stitch upload status.
