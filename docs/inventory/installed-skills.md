# Installed skills inventory (Phase 1)
# Generated from ~/.agents/skills + ~/.agents/.skill-lock.json
# Date: 2026-08-12
# No skills were modified during inspection.

## Summary

| Metric | Count |
|--------|------:|
| Installed skill directories | 41 |
| Entries in `.skill-lock.json` | 33 (+ stitch:: keyed variants) |
| Verified git sources (via lock) | 33 mapped skills |
| Source unknown (not in lock) | 8 |
| Nested skill packs | 1 (`microsoft-foundry`) |

Installer ecosystem: **skills CLI** (`npx skills`) with lockfile at `~/.agents/.skill-lock.json`.

None of the installed skill directories contain a `.git` directory (copied/extracted installs).

## Verified sources (from skill-lock)

| Skill id (installed) | Lock key | Source repo | skillPath in repo | lock hash (prefix) |
|----------------------|----------|-------------|-------------------|--------------------|
| frontend-design | frontend-design | anthropics/skills | skills/frontend-design/SKILL.md | 0d5b74a14bdf |
| find-skills | find-skills | vercel-labs/skills | skills/find-skills/SKILL.md | 3013fdeb8a11 |
| vercel-react-best-practices | vercel-react-best-practices | vercel-labs/agent-skills | skills/react-best-practices/SKILL.md | 343db72180d0 |
| gcc | gcc | faugustdev/git-context-controller | SKILL.md | a8a18cfa71fb |
| caveman | caveman | juliusbrussee/caveman | caveman/SKILL.md | 825e13085d15 |
| microsoft-foundry | microsoft-foundry | microsoft/azure-skills | .github/plugins/.../microsoft-foundry/SKILL.md | 94c0e87cf2f3 |
| ponytail | ponytail | dietrichgebert/ponytail | skills/ponytail/SKILL.md | cb6e53477eaf |
| ponytail-review | ponytail-review | dietrichgebert/ponytail | skills/ponytail-review/SKILL.md | dc6d9660c429 |
| ponytail-audit | ponytail-audit | dietrichgebert/ponytail | skills/ponytail-audit/SKILL.md | 19744a9490ab |
| ponytail-help | ponytail-help | dietrichgebert/ponytail | skills/ponytail-help/SKILL.md | b7df7bc32b6e |
| ponytail-debt | ponytail-debt | dietrichgebert/ponytail | skills/ponytail-debt/SKILL.md | fe9ea82cad2b |
| ponytail-gain | ponytail-gain | dietrichgebert/ponytail | skills/ponytail-gain/SKILL.md | 13724e1903f7 |
| high-end-visual-design | high-end-visual-design | leonxlnx/taste-skill | skills/soft-skill/SKILL.md | 1b5943432ddd |
| data-visualization | data-visualization | anthropics/knowledge-work-plugins | data/skills/data-visualization/SKILL.md | cc2b5235344f |
| grill-me | grill-me | mattpocock/skills | skills/productivity/grill-me/SKILL.md | c817f6f36acd |
| grill-with-docs | grill-with-docs | mattpocock/skills | skills/engineering/grill-with-docs/SKILL.md | 5fdcdeedf2d0 |
| improve-codebase-architecture | improve-codebase-architecture | mattpocock/skills | skills/engineering/improve-codebase-architecture/SKILL.md | 6a971d1f5b10 |
| agent-browser | agent-browser | vercel-labs/agent-browser | skills/agent-browser/SKILL.md | 037e8078db4b |
| stitch-loop | stitch-loop | google-labs-code/stitch-skills | plugins/stitch-utilities/skills/stitch-loop/SKILL.md | 439a760b3c37 |
| design-md | design-md | google-labs-code/stitch-skills | plugins/stitch-utilities/skills/design-md/SKILL.md | 0a84781f35ac |
| enhance-prompt | enhance-prompt | google-labs-code/stitch-skills | plugins/stitch-utilities/skills/enhance-prompt/SKILL.md | ee608061b920 |
| taste-design | taste-design | google-labs-code/stitch-skills | plugins/stitch-utilities/skills/taste-design/SKILL.md | 9b0d4827e32e |
| react-vite-dashboard | react-vite-dashboard | google-labs-code/stitch-skills | plugins/stitch-build/skills/react-vite-dashboard/SKILL.md | d1c54acf1159 |
| remotion | remotion | google-labs-code/stitch-skills | plugins/stitch-build/skills/remotion/SKILL.md | 568c182eeeb8 |
| shadcn-ui | shadcn-ui | google-labs-code/stitch-skills | plugins/stitch-build/skills/shadcn-ui/SKILL.md | 0fee40b69181 |
| stitch-code-to-design | stitch::code-to-design | google-labs-code/stitch-skills | plugins/stitch-design/skills/code-to-design/SKILL.md | b450218e6a4e |
| stitch-extract-design-md | stitch::extract-design-md | google-labs-code/stitch-skills | plugins/stitch-design/skills/extract-design-md/SKILL.md | ea8fc30873dc |
| stitch-extract-static-html | stitch::extract-static-html | google-labs-code/stitch-skills | plugins/stitch-design/skills/extract-static-html/SKILL.md | 18d135b37eae |
| stitch-generate-design | stitch::generate-design | google-labs-code/stitch-skills | plugins/stitch-design/skills/generate-design/SKILL.md | 3662e9fef296 |
| stitch-manage-design-system | stitch::manage-design-system | google-labs-code/stitch-skills | plugins/stitch-design/skills/manage-design-system/SKILL.md | 739b7b13eb18 |
| stitch-react-components | stitch::react-components | google-labs-code/stitch-skills | plugins/stitch-build/skills/react-components/SKILL.md | bb29a6c338ce |
| stitch-react-native | stitch::react-native | google-labs-code/stitch-skills | plugins/stitch-build/skills/react-native/SKILL.md | 556f4212baac |
| stitch-upload-to-stitch | stitch::upload-to-stitch | google-labs-code/stitch-skills | plugins/stitch-design/skills/upload-to-stitch/SKILL.md | 0392a48db076 |

## Previously unknown → resolved (2026-08-12)

Verified via `npx skills add anthropics/skills -l` and GitHub contents at commit
`f17010c9bb483898c1d9c9f42dde2b3a98889434`. Paths: `skills/<name>`.

| Skill | Source | Path | Pinned ref |
|-------|--------|------|------------|
| algorithmic-art | anthropics/skills | skills/algorithmic-art | f17010c9… |
| brand-guidelines | anthropics/skills | skills/brand-guidelines | f17010c9… |
| canvas-design | anthropics/skills | skills/canvas-design | f17010c9… |
| claude-api | anthropics/skills | skills/claude-api | f17010c9… |
| doc-coauthoring | anthropics/skills | skills/doc-coauthoring | f17010c9… |
| mcp-builder | anthropics/skills | skills/mcp-builder | f17010c9… |
| theme-factory | anthropics/skills | skills/theme-factory | f17010c9… |
| web-artifacts-builder | anthropics/skills | skills/web-artifacts-builder | f17010c9… |

These were absent from the local skill-lock at inventory time; provenance is now recorded in `manifest/`.

## Overlaps / redundancy

| Cluster | Skills | Guidance |
|---------|--------|----------|
| Anti-generic UI | frontend-design, high-end-visual-design, taste-design | Use frontend-design + high-end for code UI; taste-design for Stitch DESIGN.md |
| DESIGN.md extraction | design-md, taste-design, stitch-extract-design-md | Prefer stitch-extract-design-md for code→tokens; taste-design for opinionated Stitch systems |
| Planning interviews | grill-me, grill-with-docs | Prefer grill-with-docs when ADRs/glossary desired |
| Simplicity suite | ponytail, ponytail-review, ponytail-audit, ponytail-debt, ponytail-gain, ponytail-help | Cohesive family — not redundant |
| Stitch pipeline | stitch-* + enhance-prompt + design-md | Cohesive suite |

## Possibly obsolete / niche

- `brand-guidelines` — only useful for Anthropic-branded artifacts
- `algorithmic-art`, `canvas-design`, `theme-factory` — creative niche
- `caveman` — optional communication style
- `web-artifacts-builder` — claude.ai artifacts focus
- `remotion` — video walkthroughs only

## Nested skills

`microsoft-foundry` contains nested SKILL.md paths:

- finetuning
- models/deploy-model
- models/deploy-model/capacity
- models/deploy-model/customize
- models/deploy-model/preset
