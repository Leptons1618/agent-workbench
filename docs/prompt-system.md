# Prompt system

## Layout

```text
prompts/
  core/ discovery/ architecture/ cleanup/
  frontend/ design/ stitch/ figma/
  backend/ testing/ security/
  project-bootstrap/
```

Each prompt has YAML frontmatter:

- `name`, `description`, `phase`
- `modifies_repository`
- `skills.primary` / `skills.supporting`
- `inputs` / `outputs`

The prompt tells the agent **which skills to read**. The skill remains the methodology source of truth.

## Workflows

`workflows/*.md` sequence prompts for larger jobs (existing project, redesign, production readiness, etc.).

## Routing

`manifest/skill-routing.yaml` maps tasks → smallest relevant skill set. Project overrides can live in `.ai/skill-routing.md`.

## Adding a prompt

1. Keep it short and technology-agnostic where possible.
2. State modify vs read-only clearly.
3. Point at skills; do not paste entire skill bodies.
4. Link it from a workflow if it is a major path.
