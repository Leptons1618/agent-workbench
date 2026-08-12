"""Generate prompt library markdown files."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "prompts"


def write(rel: str, meta: dict, body: str) -> None:
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["---"]
    for k, v in meta.items():
        if isinstance(v, list):
            lines.append(f"{k}:")
            for item in v:
                lines.append(f"  - {item}")
        elif isinstance(v, dict):
            lines.append(f"{k}:")
            for kk, vv in v.items():
                if isinstance(vv, list):
                    lines.append(f"  {kk}:")
                    for item in vv:
                        lines.append(f"    - {item}")
                else:
                    lines.append(f"  {kk}: {vv}")
        elif isinstance(v, bool):
            lines.append(f"{k}: {'true' if v else 'false'}")
        else:
            lines.append(f"{k}: {v}")
    lines.append("---")
    path.write_text("\n".join(lines) + "\n\n" + body.strip() + "\n", encoding="utf-8")
    print("wrote", rel)


PROMPTS = [
    (
        "core/inspect-before-change.md",
        {
            "name": "inspect-before-change",
            "description": "Inspect repository context before any modification",
            "phase": "discover",
            "modifies_repository": False,
            "skills": {
                "primary": ["workbench-project-safety"],
                "supporting": ["ponytail"],
            },
            "inputs": ["repository"],
            "outputs": ["inspection-notes", "risks", "proposed-approach"],
        },
        """
# Inspect before change

## Goal
Understand the codebase and existing agent instructions before editing.

## Constraints
- Read-only. Do not modify files.
- Read `AGENTS.md`, `CLAUDE.md`, `.ai/`, `.cursor/` if present.
- Prefer evidence (paths, symbols) over assumptions.

## Skills
Read and follow: `workbench-project-safety`. Optionally `ponytail` for scope discipline.

## Steps
1. Identify project type, package managers, and entrypoints.
2. Note existing AI instructions and conflicts.
3. List high-risk areas (auth, migrations, deploy, generated code).
4. Propose the smallest next action.

## Output
- Short inspection notes
- Risks
- Proposed approach (still read-only until user approves edits)
""",
    ),
    (
        "core/challenge-assumptions.md",
        {
            "name": "challenge-assumptions",
            "description": "Stress-test a plan or design before implementation",
            "phase": "plan",
            "modifies_repository": False,
            "skills": {
                "primary": ["grill-me"],
                "supporting": ["grill-with-docs", "ponytail"],
            },
            "inputs": ["plan_or_design"],
            "outputs": ["challenged-assumptions", "revised-plan"],
        },
        """
# Challenge assumptions

## Goal
Expose weak assumptions in a plan before coding.

## Constraints
- Read-only unless user asks to write ADRs.
- Ask sharp questions; do not rubber-stamp.

## Skills
Primary: `grill-me`. If ADRs/glossary are wanted: `grill-with-docs`.

## Output
- Assumptions challenged
- Decisions that must be made
- Revised plan (concise)
""",
    ),
    (
        "core/final-verification.md",
        {
            "name": "final-verification",
            "description": "Verify work against acceptance criteria before claiming done",
            "phase": "verify",
            "modifies_repository": False,
            "skills": {
                "primary": ["workbench-project-safety"],
                "supporting": ["agent-browser", "ponytail"],
            },
            "inputs": ["change_summary", "acceptance_criteria"],
            "outputs": ["verification-report"],
        },
        """
# Final verification

## Goal
Confirm the change meets the request with evidence.

## Constraints
- Do not expand scope.
- Prefer commands/tests that already exist in the repo.

## Skills
`workbench-project-safety`. Use `agent-browser` only for UI verification when relevant.

## Output
- What was verified
- What was not verified
- Residual risks
""",
    ),
    (
        "discovery/repository-discovery.md",
        {
            "name": "repository-discovery",
            "description": "Map an unfamiliar repository quickly",
            "phase": "discover",
            "modifies_repository": False,
            "skills": {"primary": ["find-skills"], "supporting": ["gcc", "caveman"]},
            "inputs": ["repository"],
            "outputs": ["repo-map", "tech-stack", "hotspots"],
        },
        """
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
""",
    ),
    (
        "discovery/codebase-archaeology.md",
        {
            "name": "codebase-archaeology",
            "description": "Trace history and seams for a risky area",
            "phase": "discover",
            "modifies_repository": False,
            "skills": {
                "primary": ["improve-codebase-architecture"],
                "supporting": ["ponytail-audit"],
            },
            "inputs": ["repository", "area_of_interest"],
            "outputs": ["seam-map", "dependency-notes"],
        },
        """
# Codebase archaeology

## Goal
Understand how a risky area evolved and which seams matter.

## Constraints
- Read-only.
- Prefer git history and call graphs over speculation.

## Skills
`improve-codebase-architecture`; optionally `ponytail-audit` for bloat signals.

## Output
- Seam map
- Ownership/boundaries
- Safe edit points
""",
    ),
    (
        "architecture/architecture-audit.md",
        {
            "name": "architecture-audit",
            "description": "Audit an existing project's architecture",
            "phase": "audit",
            "modifies_repository": False,
            "skills": {
                "primary": ["improve-codebase-architecture", "ponytail-audit"],
                "supporting": ["ponytail-review", "grill-me"],
            },
            "inputs": ["repository", "project_context"],
            "outputs": [
                "architecture-report",
                "prioritized-findings",
                "remediation-plan",
            ],
        },
        """
# Architecture audit

## Goal
Produce an evidence-based architecture assessment.

## Constraints
- Read-only. No refactors in this prompt.
- Every finding needs a path or concrete symptom.

## Skills
Read: `improve-codebase-architecture`, `ponytail-audit`. Supporting: `ponytail-review`, `grill-me`.

## Output
1. Architecture report (current shape)
2. Prioritized findings
3. Remediation plan (no implementation yet)
""",
    ),
    (
        "architecture/architecture-plan.md",
        {
            "name": "architecture-plan",
            "description": "Plan an architecture change with decisions captured",
            "phase": "plan",
            "modifies_repository": False,
            "skills": {
                "primary": ["grill-with-docs", "improve-codebase-architecture"],
                "supporting": ["grill-me", "ponytail"],
            },
            "inputs": ["repository", "goal"],
            "outputs": ["plan", "adrs-optional"],
        },
        """
# Architecture plan

## Goal
Design a minimal change plan for an architectural goal.

## Constraints
- Default read-only. Write ADRs only if user asks.
- Prefer the smallest plan that works (`ponytail`).

## Skills
`grill-with-docs`, `improve-codebase-architecture`.

## Output
- Goals / non-goals
- Options considered
- Chosen approach + sequence
- Verification plan
""",
    ),
    (
        "architecture/architecture-refactor.md",
        {
            "name": "architecture-refactor",
            "description": "Execute a planned architecture refactor carefully",
            "phase": "implement",
            "modifies_repository": True,
            "skills": {
                "primary": ["improve-codebase-architecture", "ponytail"],
                "supporting": ["ponytail-review", "ponytail-debt"],
            },
            "inputs": ["repository", "approved_plan"],
            "outputs": ["diff", "verification"],
        },
        """
# Architecture refactor

## Goal
Implement an approved architecture plan with minimal blast radius.

## Constraints
- Modify only what the plan requires.
- Stop and ask if the plan is missing.

## Skills
`improve-codebase-architecture`, `ponytail`. Review with `ponytail-review` before finalizing.

## Output
- Change summary
- Verification commands/results
- Follow-ups / `ponytail:` debt notes if intentional shortcuts remain
""",
    ),
    (
        "cleanup/repository-cleanup.md",
        {
            "name": "repository-cleanup",
            "description": "Find dead weight and safe deletions",
            "phase": "audit",
            "modifies_repository": False,
            "skills": {
                "primary": ["ponytail-audit"],
                "supporting": ["ponytail-review"],
            },
            "inputs": ["repository"],
            "outputs": ["deletion-candidates", "simplify-candidates"],
        },
        """
# Repository cleanup

## Goal
Identify what can be deleted or simplified safely.

## Constraints
- Default read-only. Deletions only after explicit approval.
- No drive-by renames.

## Skills
`ponytail-audit`, then `ponytail-review` on proposed diffs if user approves cleanup.

## Output
Ranked list: delete / replace with stdlib / simplify — with paths.
""",
    ),
    (
        "cleanup/dependency-cleanup.md",
        {
            "name": "dependency-cleanup",
            "description": "Find unnecessary or overlapping dependencies",
            "phase": "audit",
            "modifies_repository": False,
            "skills": {"primary": ["ponytail-audit"], "supporting": ["ponytail"]},
            "inputs": ["repository"],
            "outputs": ["dependency-findings"],
        },
        """
# Dependency cleanup

## Goal
Reduce dependency surface without breaking behavior.

## Constraints
- Read-only unless user approves removals.
- Confirm usage with search before recommending removal.

## Skills
`ponytail-audit` / `ponytail`.

## Output
- Unused / redundant dependencies
- Suggested replacements (stdlib/native first)
- Risk notes
""",
    ),
    (
        "frontend/frontend-audit.md",
        {
            "name": "frontend-audit",
            "description": "Audit UI quality and React/Next performance posture",
            "phase": "audit",
            "modifies_repository": False,
            "skills": {
                "primary": ["frontend-design", "vercel-react-best-practices"],
                "supporting": ["high-end-visual-design", "ponytail-review"],
            },
            "inputs": ["repository"],
            "outputs": ["frontend-findings"],
        },
        """
# Frontend audit

## Goal
Assess UI quality and frontend performance practices.

## Constraints
- Read-only.
- Respect existing design system tokens.

## Skills
`frontend-design`, `vercel-react-best-practices`. Supporting: `high-end-visual-design`.

## Output
Prioritized findings across UX, accessibility, performance, and maintainability.
""",
    ),
    (
        "frontend/frontend-implementation.md",
        {
            "name": "frontend-implementation",
            "description": "Implement a frontend change with design and performance skills",
            "phase": "implement",
            "modifies_repository": True,
            "skills": {
                "primary": ["frontend-design", "vercel-react-best-practices"],
                "supporting": ["shadcn-ui", "ponytail"],
            },
            "inputs": ["repository", "ui_goal"],
            "outputs": ["implementation", "verification"],
        },
        """
# Frontend implementation

## Goal
Implement a UI change that matches project patterns.

## Constraints
- Reuse existing components.
- Keep the diff small.

## Skills
`frontend-design`, `vercel-react-best-practices`. Use `shadcn-ui` only if the project already uses it or user asks.

## Output
Working UI change + how to verify.
""",
    ),
    (
        "design/current-design-extraction.md",
        {
            "name": "current-design-extraction",
            "description": "Extract the current design system from code",
            "phase": "discover",
            "modifies_repository": False,
            "skills": {
                "primary": ["stitch-extract-design-md"],
                "supporting": ["design-md", "taste-design"],
            },
            "inputs": ["repository"],
            "outputs": ["design-md-draft"],
        },
        """
# Current design extraction

## Goal
Extract a DESIGN.md-like description from existing frontend code.

## Constraints
- Prefer read-only extraction.
- Do not invent a new brand; document what exists.

## Skills
Primary: `stitch-extract-design-md`. Supporting: `design-md`, `taste-design`.

## Output
Design tokens, typography, components, and anti-patterns observed.
""",
    ),
    (
        "design/ux-audit.md",
        {
            "name": "ux-audit",
            "description": "Audit UX quality against premium UI standards",
            "phase": "audit",
            "modifies_repository": False,
            "skills": {
                "primary": ["high-end-visual-design", "frontend-design"],
                "supporting": ["taste-design"],
            },
            "inputs": ["repository_or_screens"],
            "outputs": ["ux-findings"],
        },
        """
# UX audit

## Goal
Critique UX/visual quality with concrete fixes.

## Constraints
- Read-only.
- Separate brand constraints from taste preferences.

## Skills
`high-end-visual-design`, `frontend-design`.

## Output
Findings with severity and suggested remedies.
""",
    ),
    (
        "design/redesign.md",
        {
            "name": "redesign",
            "description": "Plan or execute a UI redesign",
            "phase": "implement",
            "modifies_repository": True,
            "skills": {
                "primary": ["frontend-design", "high-end-visual-design"],
                "supporting": ["taste-design", "enhance-prompt"],
            },
            "inputs": ["repository", "redesign_goal"],
            "outputs": ["redesign-plan-or-diff"],
        },
        """
# Redesign

## Goal
Redesign a surface without losing product identity.

## Constraints
- Confirm whether code edits or Stitch-first workflow is desired.
- Do not discard existing brand tokens casually.

## Skills
Code path: `frontend-design` + `high-end-visual-design`.
Stitch path: `enhance-prompt` + `taste-design`.

## Output
Plan first if scope is large; otherwise implement the smallest vertical slice.
""",
    ),
    (
        "stitch/code-to-stitch.md",
        {
            "name": "code-to-stitch",
            "description": "Move existing frontend code into Stitch",
            "phase": "migrate",
            "modifies_repository": True,
            "skills": {
                "primary": ["stitch-code-to-design"],
                "supporting": [
                    "stitch-extract-static-html",
                    "stitch-extract-design-md",
                    "stitch-upload-to-stitch",
                ],
            },
            "inputs": ["repository", "stitch_project"],
            "outputs": ["stitch-assets", "upload-result"],
        },
        """
# Code to Stitch

## Goal
Convert frontend code into Stitch-friendly artifacts and upload.

## Constraints
- Follow `stitch-code-to-design` as source of truth.
- Do not skip extraction steps.

## Skills
Primary: `stitch-code-to-design` (chains extract HTML, design md, upload).

## Output
Extracted assets + Stitch upload status.
""",
    ),
    (
        "stitch/stitch-redesign.md",
        {
            "name": "stitch-redesign",
            "description": "Redesign screens in Stitch from prompts/tokens",
            "phase": "design",
            "modifies_repository": False,
            "skills": {
                "primary": ["enhance-prompt", "stitch-generate-design"],
                "supporting": ["taste-design", "stitch-manage-design-system"],
            },
            "inputs": ["design_goal", "design_system"],
            "outputs": ["stitch-screens"],
        },
        """
# Stitch redesign

## Goal
Produce improved Stitch screens from a clear prompt and design system.

## Constraints
- Enhance the prompt before generation.
- Prefer existing design system over ad-hoc styles.

## Skills
`enhance-prompt`, `stitch-generate-design`; supporting `taste-design`, `stitch-manage-design-system`.

## Output
Generated/edited screens and the prompt used.
""",
    ),
    (
        "stitch/stitch-design-system.md",
        {
            "name": "stitch-design-system",
            "description": "Create or update a Stitch design system",
            "phase": "design",
            "modifies_repository": True,
            "skills": {
                "primary": ["taste-design", "stitch-manage-design-system"],
                "supporting": ["design-md"],
            },
            "inputs": ["brand_or_repo"],
            "outputs": ["design-md", "stitch-design-system"],
        },
        """
# Stitch design system

## Goal
Create or update DESIGN.md / Stitch design system assets.

## Skills
`taste-design`, `stitch-manage-design-system`.

## Output
Design system document and applied Stitch system changes.
""",
    ),
    (
        "figma/stitch-to-figma.md",
        {
            "name": "stitch-to-figma",
            "description": "Hand off Stitch designs toward Figma workflows",
            "phase": "handoff",
            "modifies_repository": False,
            "skills": {
                "primary": ["stitch-manage-design-system"],
                "supporting": ["stitch-upload-to-stitch"],
            },
            "inputs": ["stitch_project"],
            "outputs": ["handoff-notes"],
        },
        """
# Stitch to Figma

## Goal
Prepare a clean handoff from Stitch toward Figma.

## Constraints
- No dedicated Figma skill is installed in this workbench inventory.
- Document tokens, screens, and gaps explicitly; do not invent a Figma plugin workflow.

## Skills
Use Stitch management skills for source-of-truth assets; produce handoff notes for Figma.

## Output
Handoff checklist: screens, tokens, unresolved gaps.
""",
    ),
    (
        "figma/figma-to-code.md",
        {
            "name": "figma-to-code",
            "description": "Implement UI from design specs with installed frontend skills",
            "phase": "implement",
            "modifies_repository": True,
            "skills": {
                "primary": ["frontend-design", "vercel-react-best-practices"],
                "supporting": ["shadcn-ui", "high-end-visual-design"],
            },
            "inputs": ["design_spec", "repository"],
            "outputs": ["implementation"],
        },
        """
# Figma to code

## Goal
Implement UI from a design spec (Figma export, screenshots, or notes).

## Constraints
- No dedicated Figma skill is installed; treat the provided spec as input evidence.
- Match project component patterns.

## Skills
`frontend-design`, `vercel-react-best-practices`.

## Output
Implementation + visual/functional verification notes.
""",
    ),
    (
        "backend/backend-audit.md",
        {
            "name": "backend-audit",
            "description": "Audit backend structure and complexity",
            "phase": "audit",
            "modifies_repository": False,
            "skills": {
                "primary": ["ponytail-audit", "improve-codebase-architecture"],
                "supporting": ["ponytail-review"],
            },
            "inputs": ["repository"],
            "outputs": ["backend-findings"],
        },
        """
# Backend audit

## Goal
Assess backend modularity, complexity, and obvious risks.

## Constraints
- Read-only.
- No dedicated backend framework skill is installed; rely on architecture/simplicity skills + repo evidence.

## Skills
`ponytail-audit`, `improve-codebase-architecture`.

## Output
Findings across structure, data access, error handling, and operability.
""",
    ),
    (
        "backend/performance-audit.md",
        {
            "name": "performance-audit",
            "description": "Find performance hotspots with evidence",
            "phase": "audit",
            "modifies_repository": False,
            "skills": {
                "primary": ["vercel-react-best-practices"],
                "supporting": ["ponytail-audit", "data-visualization"],
            },
            "inputs": ["repository"],
            "outputs": ["performance-findings"],
        },
        """
# Performance audit

## Goal
Identify likely performance issues with file-level evidence.

## Constraints
- Read-only.
- For React/Next, use `vercel-react-best-practices`. For other stacks, measure/inspect before recommending.

## Output
Hotspots, hypothesized impact, and next measurement steps.
""",
    ),
    (
        "backend/backend-optimization.md",
        {
            "name": "backend-optimization",
            "description": "Apply approved backend/performance optimizations",
            "phase": "implement",
            "modifies_repository": True,
            "skills": {"primary": ["ponytail"], "supporting": ["ponytail-review"]},
            "inputs": ["repository", "approved_findings"],
            "outputs": ["diff", "verification"],
        },
        """
# Backend optimization

## Goal
Implement approved optimizations only.

## Constraints
- No speculative caching layers.
- Verify with existing benchmarks/tests when present.

## Skills
`ponytail`, then `ponytail-review`.

## Output
Diff + verification evidence.
""",
    ),
    (
        "testing/test-strategy.md",
        {
            "name": "test-strategy",
            "description": "Propose a minimal practical test strategy",
            "phase": "plan",
            "modifies_repository": False,
            "skills": {"primary": ["ponytail"], "supporting": ["agent-browser"]},
            "inputs": ["repository", "risk_areas"],
            "outputs": ["test-strategy"],
        },
        """
# Test strategy

## Goal
Define the smallest test strategy that protects critical behavior.

## Constraints
- Prefer existing test runners.
- Avoid introducing new frameworks unless necessary.

## Skills
`ponytail`; `agent-browser` for critical UI paths if needed.

## Output
Test layers, critical paths, and gaps.
""",
    ),
    (
        "testing/regression-audit.md",
        {
            "name": "regression-audit",
            "description": "Hunt regression risks around a change",
            "phase": "verify",
            "modifies_repository": False,
            "skills": {
                "primary": ["workbench-project-safety"],
                "supporting": ["agent-browser", "ponytail-review"],
            },
            "inputs": ["repository", "change_summary"],
            "outputs": ["regression-risks"],
        },
        """
# Regression audit

## Goal
List likely regressions and how to check them.

## Constraints
- Read-only unless running existing tests.
- Focus on callers/seams touched by the change.

## Output
Risk list + verification commands.
""",
    ),
    (
        "security/security-audit.md",
        {
            "name": "security-audit",
            "description": "Baseline security review using workbench safety rules",
            "phase": "audit",
            "modifies_repository": False,
            "skills": {
                "primary": ["workbench-project-safety"],
                "supporting": ["ponytail-audit"],
            },
            "inputs": ["repository"],
            "outputs": ["security-findings"],
        },
        """
# Security audit

## Goal
Perform a practical security pass on the repository.

## Constraints
- Read-only.
- No dedicated offensive security skill is installed; do not produce exploit PoCs.
- Focus on secrets, auth boundaries, injection surfaces, dependency risk, and unsafe defaults.

## Skills
`workbench-project-safety`, `ponytail-audit`.

## Output
Prioritized findings with file evidence and remediation suggestions.
""",
    ),
    (
        "project-bootstrap/bootstrap-existing-project.md",
        {
            "name": "bootstrap-existing-project",
            "description": "Add AI workbench instructions to an existing project carefully",
            "phase": "bootstrap",
            "modifies_repository": True,
            "skills": {
                "primary": ["workbench-project-safety", "ponytail"],
                "supporting": ["find-skills"],
            },
            "inputs": ["repository"],
            "outputs": ["project-ai-files"],
        },
        """
# Bootstrap existing project

## Goal
Install Agent Workbench project files without clobbering existing instructions.

## Constraints
- Inspect existing `AGENTS.md` / `CLAUDE.md` / `.cursor/` first.
- Do not overwrite without confirmation.
- Prefer `scripts/bootstrap.ps1|sh <project>`.

## Skills
`workbench-project-safety`, `ponytail`.

## Output
Created/skipped files report and recommended next prompt.
""",
    ),
]


if __name__ == "__main__":
    for rel, meta, body in PROMPTS:
        write(rel, meta, body)
    print("total", len(PROMPTS))
