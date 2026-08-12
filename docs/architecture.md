# Architecture

## Goals

Keep Agent Workbench understandable: manifests, prompts, thin scripts, and a small Python core. Not a framework.

## Components

| Path | Role |
|------|------|
| `manifest/` | Source of truth for skills, profiles, routing |
| `prompts/` | Reusable task prompts with metadata |
| `workflows/` | Ordered prompt sequences |
| `skills/custom/` | Vendored local skills |
| `skills/overlays/` | Behavior customizations without editing upstream |
| `templates/` | Files copied into target projects |
| `scripts/` | PowerShell + bash wrappers |
| `scripts/lib/workbench.py` | Shared implementation (stdlib only) |
| `docs/` | Human documentation |
| `docs/inventory/` | Snapshot of inspected local skills |

## Skill install model

1. Read profile → skill ids
2. Resolve skill → source id → repository URL (verified only)
3. Git clone source (ref if pinned)
4. Copy skill subfolder into `$AGENT_SKILLS_DIR` / `~/.agents/skills`
5. Record checksum when verified
6. Apply overlays beside skills under `_workbench_overlays/` (does not mutate `SKILL.md`)

## Precedence

```text
upstream skill
  → workbench overlays/defaults
  → project AGENTS.md + .ai/
  → current user request
```

## Non-goals

- Replacing `npx skills`
- Vendoring all upstream skill contents into git
- Blind auto-updates
