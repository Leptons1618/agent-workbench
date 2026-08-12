---
name: repository-discovery
description: Map an unfamiliar repository quickly
phase: discover
modifies_repository: false
skills:
  primary:
    - find-skills
  supporting:
    - gcc
    - caveman
inputs:
  - repository
outputs:
  - repo-map
  - tech-stack
  - hotspots
---

# Repository discovery

## Goal
Produce a usable map of an unfamiliar repo.

## Constraints
- Read-only.
- Do not invent architecture that is not evidenced in the tree.

## Skills
Use `find-skills` if specialized skill gaps appear. Optional: `gcc` for durable notes.

## Output
- Tech stack
- Top-level layout
- Build/test commands
- Hotspots / complexity areas
