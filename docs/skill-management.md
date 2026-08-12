# Skill management & security

Skills are third-party instructions (and sometimes scripts). Treat them like supply-chain dependencies.

## Primary install: skills CLI

```bash
npx skills add <owner/repo>@<commit-sha> --skill <name> -g -y
```

Print pinned commands from this repo:

```bash
npm run print-install:core
python scripts/print_install.py --profile full
```

## Provenance (always record)

For every external skill:

```text
source repository
npx package
skill name (npx --skill)
pinned commit SHA (sources.yaml ref)
skill path in repo (skills.yaml source.path)
```

## Source verification

Accept a source only when evidenced by:

1. `~/.agents/.skill-lock.json` (skills CLI), or
2. `npx skills add <pkg> -l` listing, or
3. A repository you personally verified, or
4. A local/custom skill under `skills/custom/`

If unverified → `source.type: unknown`, `enabled: false`, never auto-install.

## Version pinning

- `manifest/sources.yaml` `ref` **must** be a 40-character commit SHA.
- Prefer SHA over tags/branches.
- Keep `lock_hash` from the skills CLI lockfile when available.
- After a deliberate install you trust, `python -m workbench pin --yes`.

Avoid “always pull latest”.

## Git fallback

```bash
python -m workbench install --profile core --method git --skills-dir /tmp/awb-skills
```

Checks out the pinned SHA and copies the skill path. Used for isolated installs and auditing.

## Review before installation

1. Read `SKILL.md`
2. Skim for install hooks / shell / network calls
3. `npm run validate`
4. Dry-run / print-install
5. Install deliberately
6. `audit-skills`

## Suspicious skills

`python -m workbench audit` flags many heuristics (binaries, pipe-to-shell, credential patterns, destructive commands). Heuristics are not proof of safety.

## Update / rollback

1. `audit-skills`
2. Review upstream commit
3. Update `sources.yaml` `ref` to the new SHA
4. Re-run print-install / install
5. To roll back: set `ref` to the previous SHA and reinstall

## CI

GitHub Actions runs `python scripts/validate.py` only — parse/validate + dry-run. No third-party skill execution.
