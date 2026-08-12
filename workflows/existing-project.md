# Workflow: Existing project

Use this sequence for a repo that already exists.

## 1. Inspect
Prompt: `prompts/core/inspect-before-change.md`
Skills: workbench-project-safety

## 2. Discover
Prompt: `prompts/discovery/repository-discovery.md`

## 3. Bootstrap AI instructions (optional)
```powershell
.\scripts\bootstrap.ps1 -ProjectPath C:\path\to\project
```
```bash
./scripts/bootstrap.sh /path/to/project
```

## 4. Choose a track
- Architecture → `prompts/architecture/architecture-audit.md`
- Frontend → `prompts/frontend/frontend-audit.md`
- Cleanup → `prompts/cleanup/repository-cleanup.md`
- Security → `prompts/security/security-audit.md`

## 5. Plan before large changes
Prompt: `prompts/core/challenge-assumptions.md` or `prompts/architecture/architecture-plan.md`

## 6. Implement narrowly
Prefer the matching implementation prompt. Keep diffs small (`ponytail`).

## 7. Verify
Prompt: `prompts/core/final-verification.md`
