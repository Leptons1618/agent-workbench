# Workflow: UI redesign

## Decide path
- **Code-first**: redesign in the repo
- **Stitch-first**: design in Stitch, then generate components

## Code-first
1. `prompts/design/current-design-extraction.md`
2. `prompts/design/ux-audit.md`
3. `prompts/design/redesign.md`
4. `prompts/frontend/frontend-implementation.md`
5. `prompts/core/final-verification.md` (+ agent-browser if useful)

## Stitch-first
1. `prompts/stitch/code-to-stitch.md` (if migrating existing UI)
2. `prompts/stitch/stitch-design-system.md`
3. `prompts/stitch/stitch-redesign.md`
4. `prompts/stitch/` → react via stitch-react-components skill / routing task `stitch-to-react`
5. Verify

Skills to prefer (smallest set): frontend-design, high-end-visual-design for code; taste-design + stitch-generate-design for Stitch.
