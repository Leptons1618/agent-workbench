# Workflow: Architecture modernization

## 1. Audit (read-only)
Prompt: `prompts/architecture/architecture-audit.md`
Skills: improve-codebase-architecture, ponytail-audit

## 2. Challenge the plan
Prompt: `prompts/core/challenge-assumptions.md`
Prefer `grill-with-docs` if ADRs are needed.

## 3. Plan
Prompt: `prompts/architecture/architecture-plan.md`

## 4. Execute in slices
Prompt: `prompts/architecture/architecture-refactor.md`
One seam at a time. Verify after each slice.

## 5. Cleanup debt
Optional: ponytail-debt ledger for intentional shortcuts.

## 6. Final verification
Prompt: `prompts/core/final-verification.md`
