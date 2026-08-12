# Agent Workbench

Curated, version-controlled AI engineering environment: **pinned agent skills**, reusable prompts/workflows, overlays, and bootstrap scripts.

Clone → validate → install skills with `npx skills` (pinned commits) → bootstrap any project.

## Install skills (primary)

Requires Node.js 18+ (`npx`). Skills install globally to `~/.agents/skills`.

**Core profile (recommended start):**

```bash
npm run print-install:core
```

That prints the exact pinned commands. Example shape:

```bash
npx skills add anthropics/skills@f17010c9bb483898c1d9c9f42dde2b3a98889434 --skill doc-coauthoring -g -y
npx skills add dietrichgebert/ponytail@2ed6c52c9d7e5e56942508591085fd45dea277d3 --skill ponytail ponytail-review ponytail-audit -g -y
npx skills add mattpocock/skills@84fdeffd12f2ee307994d1eb6feb48173b6e0502 --skill grill-me grill-with-docs improve-codebase-architecture -g -y
npx skills add vercel-labs/skills@c6f69c631292444cc541ac6d91e2226b0ff247da --skill find-skills -g -y
```

**All eight Anthropic skills** (reviewed at the same commit):

```bash
npx skills add anthropics/skills@f17010c9bb483898c1d9c9f42dde2b3a98889434 \
  --skill algorithmic-art brand-guidelines canvas-design claude-api \
  doc-coauthoring mcp-builder theme-factory web-artifacts-builder frontend-design \
  -g -y
```

Print any profile:

```bash
npm run print-install -- --profile frontend
# or
python scripts/print_install.py --profile full
```

## Manual / git fallback (provenance)

Every external source in `manifest/sources.yaml` has:

- `repository` — GitHub URL  
- `ref` — **exact commit SHA** reviewed for this workbench  
- `npx_package` — skills CLI package id  

Fallback install (copies skill folders; useful for isolated dirs / auditing):

```bash
# PowerShell
.\scripts\bootstrap.ps1 -Profile core -SkillsDir "$env:TEMP\awb-skills" -DryRun
$env:PYTHONPATH = ".\scripts\lib"
python -m workbench --skills-dir "$env:TEMP\awb-skills" install --profile core --method git
```

```bash
export PYTHONPATH=./scripts/lib
./scripts/bootstrap.sh --profile core --skills-dir /tmp/awb-skills --dry-run
python -m workbench --skills-dir /tmp/awb-skills install --profile core --method git
```

Do **not** use unpinned `main`/`master` for production bootstrap.

## What this manages

| Area | Location |
|------|----------|
| Skill catalog + pins | `manifest/skills.yaml`, `manifest/sources.yaml` |
| Install profiles | `manifest/profiles.yaml` |
| Task → skill routing | `manifest/skill-routing.yaml` |
| Prompts / workflows | `prompts/`, `workflows/` |
| Overlays (never edit upstream) | `skills/overlays/` |
| Local custom skills | `skills/custom/` |

External skills are supply-chain inputs. Provenance is always: **repo + skill + commit SHA**.

## Validate locally (same checks as CI)

```bash
npm run validate
# or
python scripts/validate.py
```

Validates manifests (required fields, pinned SHAs, no duplicates, profile/routing refs) and dry-runs bootstrap **without** installing third-party skills into your agent environment.

## Bootstrap this workbench / a project

```powershell
.\scripts\bootstrap.ps1 -Profile core -DryRun
.\scripts\bootstrap.ps1 -ProjectPath C:\path\to\project
```

```bash
./scripts/bootstrap.sh --profile core --dry-run
./scripts/bootstrap.sh /path/to/project
```

Project bootstrap preserves existing `AGENTS.md` unless forced.

## Requirements

- Python 3.10+
- Git
- Node.js 18+ / npx (primary skill install)

## Security

See `docs/skill-management.md`. CI and `npm run validate` never execute skill instructions.

## Docs

- `docs/architecture.md` — layout  
- `docs/skill-management.md` — pins, review, rollback  
- `docs/prompt-system.md` — prompts/workflows  
- `docs/inventory/installed-skills.md` — original machine inventory  

## License

MIT — see `LICENSE`. Upstream skills keep their own licenses.
