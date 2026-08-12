# Examples

## Dry-run core profile into a temp directory

```powershell
.\scripts\bootstrap.ps1 -Profile core -SkillsDir "$env:TEMP\awb-skills-test" -DryRun
```

## Install custom local skill only (core profile includes it)

```powershell
.\scripts\install-skills.ps1 -Profile core -SkillsDir "$env:TEMP\awb-skills-test"
```

## Audit without touching live skills

```powershell
.\scripts\audit-skills.ps1 -SkillsDir "$env:TEMP\awb-skills-test"
```

## Project bootstrap preserving AGENTS.md

```powershell
.\scripts\bootstrap.ps1 -ProjectPath "$env:TEMP\sample-app"
# if AGENTS.md exists:
.\scripts\bootstrap.ps1 -ProjectPath "$env:TEMP\sample-app" -Yes
```
