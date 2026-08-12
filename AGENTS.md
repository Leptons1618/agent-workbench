# Agent Workbench instructions

This repository is the workbench itself.

## Rules

- Do not invent skill source URLs.
- Do not modify the user's live `~/.agents/skills` unless they explicitly run install/update against that path.
- Prefer temporary `AGENT_SKILLS_DIR` / `--skills-dir` for experiments.
- Keep the system small: YAML manifests + thin scripts + Python stdlib core.
- Upstream skills are not vendored unless custom/local.

## Layout

See `docs/architecture.md`.

## Useful commands

```powershell
$env:PYTHONPATH = ".\scripts\lib"
python -m workbench profiles
python -m workbench prereqs
python -m workbench audit --skills-dir $env:TEMP\awb-skills-test
```
