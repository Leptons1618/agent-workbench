# Workflow: Production readiness

## 1. Architecture / complexity
Prompt: `prompts/architecture/architecture-audit.md`

## 2. Cleanup candidates
Prompt: `prompts/cleanup/repository-cleanup.md` and `dependency-cleanup.md`

## 3. Frontend performance (if applicable)
Prompt: `prompts/frontend/frontend-audit.md`

## 4. Security baseline
Prompt: `prompts/security/security-audit.md`

## 5. Regression / test gaps
Prompt: `prompts/testing/test-strategy.md` then `regression-audit.md`

## 6. Fix only approved items
Implement with `ponytail`; review with `ponytail-review`.

## 7. Final verification
Prompt: `prompts/core/final-verification.md`
