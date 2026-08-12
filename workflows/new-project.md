# Workflow: New project

## 1. Clarify goal
Prompt: `prompts/core/challenge-assumptions.md`
Skills: grill-me / grill-with-docs

## 2. Choose stack minimally
Use `ponytail`. Prefer platform defaults over speculative frameworks.

## 3. Scaffold project
Create the app with the team's normal tooling (not invented by this workbench).

## 4. Bootstrap AI instructions
```powershell
.\scripts\bootstrap.ps1 -ProjectPath C:\path\to\new-project
```
```bash
./scripts/bootstrap.sh /path/to/new-project
```

## 5. Design (if UI)
- Stitch path: `prompts/stitch/stitch-design-system.md` then `prompts/stitch/stitch-redesign.md`
- Code path: `prompts/design/redesign.md` / `prompts/frontend/frontend-implementation.md`

## 6. Test strategy
Prompt: `prompts/testing/test-strategy.md`

## 7. Verify
Prompt: `prompts/core/final-verification.md`
