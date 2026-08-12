"""Agent Workbench — skill install/audit/update/bootstrap (stdlib only)."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

from yaml_simple import dump as yaml_dump
from yaml_simple import load_file as yaml_load


ROOT = Path(__file__).resolve().parents[2]
MANIFEST_DIR = ROOT / "manifest"
SCRIPTS_DIR = ROOT / "scripts"
DEFAULT_SKILLS_DIR = Path.home() / ".agents" / "skills"
LOCK_PATH = Path.home() / ".agents" / ".skill-lock.json"


# ---------------------------------------------------------------------------
# Paths / IO
# ---------------------------------------------------------------------------

def skills_dir(override: str | None = None) -> Path:
    if override:
        return Path(override).expanduser().resolve()
    env = os.environ.get("AGENT_SKILLS_DIR")
    if env:
        return Path(env).expanduser().resolve()
    return DEFAULT_SKILLS_DIR


def load_manifests() -> dict[str, Any]:
    return {
        "sources": yaml_load(str(MANIFEST_DIR / "sources.yaml")),
        "skills": yaml_load(str(MANIFEST_DIR / "skills.yaml")),
        "profiles": yaml_load(str(MANIFEST_DIR / "profiles.yaml")),
        "routing": yaml_load(str(MANIFEST_DIR / "skill-routing.yaml")),
    }


def source_map(manifests: dict[str, Any]) -> dict[str, Any]:
    return {s["id"]: s for s in manifests["sources"].get("sources", [])}


def skill_map(manifests: dict[str, Any]) -> dict[str, Any]:
    return {s["id"]: s for s in manifests["skills"].get("skills", [])}


# ---------------------------------------------------------------------------
# Profiles
# ---------------------------------------------------------------------------

def resolve_profile(profiles_doc: dict[str, Any], name: str) -> list[str]:
    profiles = profiles_doc.get("profiles", {})
    if name not in profiles:
        known = ", ".join(sorted(profiles))
        raise SystemExit(f"Unknown profile '{name}'. Known: {known}")
    seen: set[str] = set()
    ordered: list[str] = []

    def walk(pname: str) -> None:
        if pname in seen:
            return
        seen.add(pname)
        prof = profiles.get(pname)
        if not prof:
            raise SystemExit(f"Profile '{pname}' missing while resolving extends")
        for parent in prof.get("extends") or []:
            walk(parent)
        for sid in prof.get("skills") or []:
            if sid not in ordered:
                ordered.append(sid)

    walk(name)
    return ordered


# ---------------------------------------------------------------------------
# Hashing / validation
# ---------------------------------------------------------------------------

def folder_checksum(path: Path) -> str:
    """Stable SHA1 over relative paths + file contents (sorted)."""
    h = hashlib.sha1()
    if not path.exists():
        return ""
    files = sorted(p for p in path.rglob("*") if p.is_file())
    for f in files:
        rel = f.relative_to(path).as_posix()
        h.update(rel.encode("utf-8"))
        h.update(b"\0")
        h.update(f.read_bytes())
        h.update(b"\0")
    return h.hexdigest()


SUSPICIOUS_PATTERNS = [
    (r"curl\s+[^\n]*\|\s*(ba)?sh", "piped remote shell"),
    (r"wget\s+[^\n]*\|\s*(ba)?sh", "piped remote shell"),
    (r"Invoke-Expression\s*\(?\s*[^)]*Download", "PowerShell download+exec"),
    (r"rm\s+-rf\s+/(?:\s|$)", "destructive root delete"),
    (r"Remove-Item\s+-Recurse\s+-Force\s+[C-Z]:\\", "destructive drive delete"),
    (r"AWS_SECRET|AZURE_CLIENT_SECRET|GITHUB_TOKEN|PRIVATE_KEY", "credential material"),
    (r"keylog|clipboard\.monitor|Get-Clipboard\s*-", "surveillance-like access"),
    (r"eval\s*\(\s*base64|fromhex\(|\\x[0-9a-fA-F]{2}", "possible obfuscation"),
]


def security_scan(skill_path: Path) -> list[str]:
    findings: list[str] = []
    if not skill_path.exists():
        return ["missing"]
    for f in skill_path.rglob("*"):
        if not f.is_file():
            continue
        rel = f.relative_to(skill_path).as_posix()
        if f.suffix.lower() in {".exe", ".dll", ".so", ".dylib", ".bin"}:
            findings.append(f"unexpected binary: {rel}")
            continue
        if f.stat().st_size > 2_000_000:
            findings.append(f"large file: {rel} ({f.stat().st_size} bytes)")
        try:
            text = f.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for pat, label in SUSPICIOUS_PATTERNS:
            if re.search(pat, text, re.I):
                findings.append(f"{label} in {rel}")
    # install hooks
    for hook in ("install.sh", "install.ps1", "setup.py", "postinstall.js"):
        if (skill_path / hook).exists():
            findings.append(f"install hook present: {hook}")
    return findings


# ---------------------------------------------------------------------------
# Install / update
# ---------------------------------------------------------------------------

def ensure_git() -> None:
    if shutil.which("git") is None:
        raise SystemExit("Missing prerequisite: git")


def ensure_node_for_skills_cli(required: bool = False) -> bool:
    ok = shutil.which("node") is not None and shutil.which("npx") is not None
    if required and not ok:
        raise SystemExit("Missing prerequisite: node/npx (needed for skills CLI install path)")
    return ok


def npx_package_ref(source: dict[str, Any]) -> str:
    pkg = source.get("npx_package") or ""
    if not pkg:
        repo = source.get("repository") or ""
        # https://github.com/owner/repo.git -> owner/repo
        m = re.search(r"github\.com[:/]([^/]+)/([^/.]+)", repo)
        if m:
            pkg = f"{m.group(1)}/{m.group(2)}"
    ref = source.get("ref")
    if pkg and ref:
        return f"{pkg}@{ref}"
    return pkg


def npx_skill_name(skill: dict[str, Any]) -> str:
    return (skill.get("source") or {}).get("npx_skill") or skill["id"]


def npx_add_command(source: dict[str, Any], skill_names: list[str], *, global_install: bool = True) -> str:
    pkg = npx_package_ref(source)
    if not pkg:
        raise ValueError(f"Source {source.get('id')} missing npx_package/repository")
    parts = ["npx", "skills", "add", pkg, "--skill", *skill_names]
    if global_install:
        parts.append("-g")
    parts.append("-y")
    return " ".join(parts)


def print_install_commands(profile: str | None = None) -> list[str]:
    """Group enabled skills by source and emit primary npx commands + git fallback notes."""
    manifests = load_manifests()
    skills = skill_map(manifests)
    sources = source_map(manifests)
    if profile:
        ids = resolve_profile(manifests["profiles"], profile)
    else:
        ids = [s["id"] for s in manifests["skills"].get("skills", []) if s.get("enabled", True)]

    by_source: dict[str, list[str]] = {}
    local_cmds: list[str] = []
    lines: list[str] = []
    for sid in ids:
        skill = skills.get(sid)
        if not skill or skill.get("enabled") is False:
            continue
        stype = (skill.get("source") or {}).get("type")
        if stype == "local":
            local_cmds.append(
                f"# local: copy {skill.get('source', {}).get('path')} -> ~/.agents/skills/{sid}"
            )
            continue
        if stype == "unknown":
            lines.append(f"# SKIP {sid}: source unknown")
            continue
        src_id = (skill.get("source") or {}).get("id")
        if not src_id or src_id not in sources:
            lines.append(f"# SKIP {sid}: missing source id")
            continue
        by_source.setdefault(src_id, []).append(npx_skill_name(skill))

    lines.append("# Primary install (skills CLI, pinned commit via package@sha)")
    for src_id, names in sorted(by_source.items()):
        source = sources[src_id]
        # dedupe preserve order
        seen = set()
        uniq = []
        for n in names:
            if n not in seen:
                seen.add(n)
                uniq.append(n)
        lines.append(npx_add_command(source, uniq, global_install=True))
        lines.append(
            f"# provenance: {source.get('repository')} @ {source.get('ref')}"
        )
    if local_cmds:
        lines.append("# Local/custom skills")
        lines.extend(local_cmds)
    lines.append("# Fallback: python -m workbench install --profile <name> --method git")
    return lines


def clone_source(source: dict[str, Any], cache_dir: Path) -> Path:
    ensure_git()
    repo = source.get("repository")
    if not repo:
        raise SystemExit(f"Source '{source.get('id')}' has no repository URL")
    ref = source.get("ref")
    if not ref:
        raise SystemExit(
            f"Source '{source.get('id')}' has no pinned ref (commit SHA required for reproducible git install)"
        )
    dest = cache_dir / source["id"]
    if dest.exists():
        shutil.rmtree(dest)
    # Prefer exact commit: clone then checkout SHA (shallow by SHA needs full or blobless)
    proc = subprocess.run(
        ["git", "clone", repo, str(dest)], capture_output=True, text=True
    )
    if proc.returncode != 0:
        raise SystemExit(f"git clone failed for {repo}:\n{proc.stderr}")
    co = subprocess.run(
        ["git", "checkout", str(ref)], cwd=dest, capture_output=True, text=True
    )
    if co.returncode != 0:
        raise SystemExit(f"git checkout {ref} failed for {repo}:\n{co.stderr}")
    return dest


def skill_source_path(repo_root: Path, skill: dict[str, Any], source: dict[str, Any]) -> Path:
    sp = skill.get("source", {}).get("path") or source.get("default_skill_path")
    if not sp:
        # common layouts
        candidates = [
            repo_root / "skills" / skill["id"] ,
            repo_root / skill["id"],
            repo_root,
        ]
        for c in candidates:
            if (c / "SKILL.md").exists():
                return c
        raise SystemExit(f"Cannot locate skill folder for {skill['id']} in {repo_root}")
    path = repo_root / sp
    if path.is_file() and path.name == "SKILL.md":
        return path.parent
    if (path / "SKILL.md").exists():
        return path
    if path.exists():
        return path
    raise SystemExit(f"Skill path not found: {path}")


def install_skill(
    skill: dict[str, Any],
    source: dict[str, Any] | None,
    target_root: Path,
    *,
    force: bool = False,
    dry_run: bool = False,
    repo_cache: dict[str, Path] | None = None,
    method: str | None = None,
) -> dict[str, Any]:
    sid = skill["id"]
    dest = target_root / sid
    result = {"id": sid, "action": "skip", "detail": ""}

    if skill.get("enabled") is False:
        result["detail"] = "disabled in manifest"
        return result

    stype = (skill.get("source") or {}).get("type") or (source or {}).get("type")
    if stype == "unknown":
        result["action"] = "blocked"
        result["detail"] = "source unknown — resolve before install"
        return result

    method = method or (skill.get("install") or {}).get("method") or "npx-skills"

    if stype == "local":
        local_path = ROOT / (skill.get("source", {}).get("path") or f"skills/custom/{sid}")
        if not local_path.exists():
            result["action"] = "error"
            result["detail"] = f"local path missing: {local_path}"
            return result
        if dest.exists() and not force:
            result["action"] = "exists"
            result["detail"] = str(dest)
            return result
        if dry_run:
            result["action"] = "would-install"
            result["detail"] = f"local {local_path}"
            return result
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(local_path, dest)
        result["action"] = "installed"
        result["detail"] = f"local -> {dest}"
        result["checksum"] = folder_checksum(dest)
        findings = security_scan(dest)
        if findings:
            result["security"] = findings
        return result

    if stype not in {"git", "github"}:
        result["action"] = "blocked"
        result["detail"] = f"unsupported source type: {stype}"
        return result

    if source is None:
        result["action"] = "error"
        result["detail"] = "source definition missing"
        return result

    if not source.get("ref"):
        result["action"] = "blocked"
        result["detail"] = "source ref (commit SHA) is required"
        return result

    use_npx = method == "npx-skills" and target_root.resolve() == DEFAULT_SKILLS_DIR.resolve()
    npx_cmd = None
    try:
        npx_cmd = npx_add_command(source, [npx_skill_name(skill)], global_install=True)
    except ValueError as exc:
        if use_npx:
            result["action"] = "error"
            result["detail"] = str(exc)
            return result

    if dest.exists() and not force:
        result["action"] = "exists"
        result["detail"] = str(dest)
        return result

    if dry_run:
        if use_npx and npx_cmd:
            result["action"] = "would-install"
            result["detail"] = f"npx: {npx_cmd}"
        else:
            result["action"] = "would-install"
            result["detail"] = (
                f"git-fallback: {source.get('repository')}@{source.get('ref')} "
                f"(npx primary only targets ~/.agents/skills)"
            )
        return result

    if use_npx and npx_cmd:
        ensure_node_for_skills_cli(required=True)
        proc = subprocess.run(npx_cmd, shell=True, capture_output=True, text=True)
        if proc.returncode != 0:
            result["action"] = "error"
            result["detail"] = f"npx failed: {proc.stderr or proc.stdout}"
            return result
        result["action"] = "installed"
        result["detail"] = f"npx -> {dest if dest.exists() else DEFAULT_SKILLS_DIR}"
        if dest.exists():
            result["checksum"] = folder_checksum(dest)
            findings = security_scan(dest)
            if findings:
                result["security"] = findings
        return result

    # Git provenance fallback (also used for non-default skills dirs / CI isolation)
    cache_key = source["id"]
    if repo_cache is not None and cache_key in repo_cache:
        repo = repo_cache[cache_key]
        src_path = skill_source_path(repo, skill, source)
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(src_path, dest)
    else:
        tmp_parent = Path(tempfile.mkdtemp(prefix="awb-"))
        try:
            repo = clone_source(source, tmp_parent)
            if repo_cache is not None:
                repo_cache[cache_key] = repo
                repo_cache[f"_tmp_{cache_key}"] = tmp_parent
            src_path = skill_source_path(repo, skill, source)
            if dest.exists():
                shutil.rmtree(dest)
            shutil.copytree(src_path, dest)
            if repo_cache is None:
                shutil.rmtree(tmp_parent, ignore_errors=True)
        except Exception:
            shutil.rmtree(tmp_parent, ignore_errors=True)
            raise

    checksum = folder_checksum(dest)
    expected = skill.get("checksum") or ""
    result["action"] = "installed"
    result["detail"] = f"git-fallback -> {dest}"
    result["checksum"] = checksum
    if expected and expected != checksum:
        result["warning"] = (
            f"checksum mismatch (manifest={expected[:12]}… installed={checksum[:12]}…); "
            "upstream content may differ from last pin"
        )
    findings = security_scan(dest)
    if findings:
        result["security"] = findings
    return result


def install_profile(
    profile: str,
    target: Path,
    *,
    force: bool = False,
    dry_run: bool = False,
    include_disabled: bool = False,
    method: str | None = None,
) -> list[dict[str, Any]]:
    manifests = load_manifests()
    skills = skill_map(manifests)
    sources = source_map(manifests)
    ids = resolve_profile(manifests["profiles"], profile)
    target.mkdir(parents=True, exist_ok=True)
    results = []
    repo_cache: dict[str, Path] = {}
    try:
        for sid in ids:
            skill = skills.get(sid)
            if not skill:
                results.append({"id": sid, "action": "error", "detail": "not in skills.yaml"})
                continue
            if skill.get("enabled") is False and not include_disabled:
                results.append({"id": sid, "action": "skip", "detail": "disabled"})
                continue
            src_id = (skill.get("source") or {}).get("id")
            source = sources.get(src_id) if src_id else None
            if source is None and (skill.get("source") or {}).get("repository"):
                source = {
                    "id": src_id or sid,
                    "type": skill["source"].get("type", "git"),
                    "repository": skill["source"]["repository"],
                    "ref": skill["source"].get("ref"),
                    "npx_package": skill["source"].get("npx_package"),
                }
            results.append(
                install_skill(
                    skill,
                    source,
                    target,
                    force=force,
                    dry_run=dry_run,
                    repo_cache=None if dry_run else repo_cache,
                    method=method,
                )
            )
        if profile in {"full", "core"}:
            for skill in skills.values():
                if (skill.get("source") or {}).get("type") == "local" and skill.get(
                    "enabled", True
                ):
                    if skill["id"] in ids:
                        continue
                    results.append(
                        install_skill(
                            skill,
                            None,
                            target,
                            force=force,
                            dry_run=dry_run,
                            repo_cache=repo_cache,
                            method=method,
                        )
                    )
    finally:
        for key, path in list(repo_cache.items()):
            if key.startswith("_tmp_"):
                shutil.rmtree(path, ignore_errors=True)
    return results


SHA1_RE = re.compile(r"^[0-9a-f]{40}$", re.I)
GITHUB_REPO_RE = re.compile(r"^https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+(?:\.git)?$")


def validate_manifests() -> list[dict[str, str]]:
    """Deterministic manifest validation. No network. No skill execution."""
    errors: list[dict[str, str]] = []
    try:
        manifests = load_manifests()
    except Exception as exc:  # noqa: BLE001
        return [{"level": "error", "code": "parse", "message": str(exc)}]

    sources = manifests["sources"].get("sources") or []
    skills = manifests["skills"].get("skills") or []
    profiles = manifests["profiles"].get("profiles") or {}
    routing = manifests["routing"].get("tasks") or {}

    source_ids: set[str] = set()
    for src in sources:
        sid = src.get("id")
        if not sid:
            errors.append({"level": "error", "code": "source.id", "message": "source missing id"})
            continue
        if sid in source_ids:
            errors.append({"level": "error", "code": "source.duplicate", "message": f"duplicate source id: {sid}"})
        source_ids.add(sid)
        repo = src.get("repository") or ""
        if not GITHUB_REPO_RE.match(repo):
            errors.append(
                {
                    "level": "error",
                    "code": "source.repository",
                    "message": f"{sid}: malformed or non-github repository URL: {repo}",
                }
            )
        ref = src.get("ref")
        if not ref:
            errors.append({"level": "error", "code": "source.ref", "message": f"{sid}: missing pinned ref"})
        elif not SHA1_RE.match(str(ref)):
            errors.append(
                {
                    "level": "error",
                    "code": "source.ref",
                    "message": f"{sid}: ref must be a 40-char commit SHA (got {ref!r})",
                }
            )
        if src.get("type") not in {"git", "github", "local"}:
            errors.append({"level": "error", "code": "source.type", "message": f"{sid}: bad type"})
        if not src.get("npx_package") and src.get("type") in {"git", "github"}:
            errors.append(
                {"level": "error", "code": "source.npx_package", "message": f"{sid}: missing npx_package"}
            )

    skill_ids: set[str] = set()
    for skill in skills:
        sid = skill.get("id")
        if not sid:
            errors.append({"level": "error", "code": "skill.id", "message": "skill missing id"})
            continue
        if sid in skill_ids:
            errors.append({"level": "error", "code": "skill.duplicate", "message": f"duplicate skill id: {sid}"})
        skill_ids.add(sid)
        src = skill.get("source") or {}
        stype = src.get("type")
        if stype == "unknown":
            if skill.get("enabled"):
                errors.append(
                    {
                        "level": "error",
                        "code": "skill.unknown_enabled",
                        "message": f"{sid}: enabled skill cannot have unknown source",
                    }
                )
            continue
        if stype == "local":
            path = ROOT / (src.get("path") or f"skills/custom/{sid}")
            if not (path / "SKILL.md").exists() and not path.exists():
                errors.append(
                    {"level": "error", "code": "skill.local", "message": f"{sid}: local path missing: {path}"}
                )
            continue
        if stype not in {"git", "github"}:
            errors.append({"level": "error", "code": "skill.source.type", "message": f"{sid}: bad source type"})
            continue
        src_id = src.get("id")
        if not src_id or src_id not in source_ids:
            errors.append(
                {"level": "error", "code": "skill.source.id", "message": f"{sid}: unknown source id {src_id}"}
            )
        if not src.get("path"):
            errors.append({"level": "error", "code": "skill.source.path", "message": f"{sid}: missing source.path"})
        if skill.get("enabled") and not src.get("npx_skill"):
            errors.append(
                {"level": "error", "code": "skill.npx_skill", "message": f"{sid}: missing source.npx_skill"}
            )

    for pname, prof in profiles.items():
        for sid in prof.get("skills") or []:
            if sid not in skill_ids:
                errors.append(
                    {
                        "level": "error",
                        "code": "profile.skill",
                        "message": f"profile {pname} references unknown skill {sid}",
                    }
                )
        for parent in prof.get("extends") or []:
            if parent not in profiles:
                errors.append(
                    {
                        "level": "error",
                        "code": "profile.extends",
                        "message": f"profile {pname} extends unknown {parent}",
                    }
                )

    for task, spec in routing.items():
        for bucket in ("primary", "supporting"):
            for sid in spec.get(bucket) or []:
                if sid not in skill_ids:
                    errors.append(
                        {
                            "level": "error",
                            "code": "routing.skill",
                            "message": f"task {task} references unknown skill {sid}",
                        }
                    )

    # Stable ordering check: skill ids should be unique (already) — warn if source list unsorted? skip
    return errors


# ---------------------------------------------------------------------------
# Audit
# ---------------------------------------------------------------------------

def audit_skills(target: Path, *, security: bool = True) -> list[dict[str, Any]]:
    manifests = load_manifests()
    skills = skill_map(manifests)
    rows = []
    installed = set()
    if target.exists():
        installed = {
            p.name
            for p in target.iterdir()
            if p.is_dir() and not p.name.startswith("_")
        }

    for sid, skill in sorted(skills.items()):
        dest = target / sid
        status = "MISSING"
        detail = ""
        stype = (skill.get("source") or {}).get("type", "unknown")
        if stype == "unknown":
            status = "SOURCE UNKNOWN"
            if dest.exists():
                status = "SOURCE UNKNOWN (installed)"
        elif skill.get("enabled") is False and not dest.exists():
            status = "DISABLED"
        elif not dest.exists():
            status = "MISSING"
        else:
            current = folder_checksum(dest)
            expected = skill.get("checksum") or ""
            lock_hash = skill.get("lock_hash") or ""
            if expected:
                if current == expected:
                    status = "OK"
                else:
                    status = "UPDATE AVAILABLE"
                    detail = f"installed={current[:12]}… expected={expected[:12]}…"
            else:
                status = "OK (unpinned)"
                detail = f"checksum={current[:12]}…"
                if lock_hash:
                    detail += f" lock_hash={lock_hash[:12]}… (skills-cli algo; not directly comparable)"

        row = {
            "id": sid,
            "status": status,
            "detail": detail,
            "enabled": skill.get("enabled", True),
            "category": skill.get("category"),
            "source_type": stype,
        }
        if security and dest.exists():
            findings = security_scan(dest)
            if findings:
                row["security"] = findings
                if status.startswith("OK"):
                    row["status"] = "REVIEW"
        rows.append(row)

    extras = sorted(installed - set(skills))
    for sid in extras:
        rows.append(
            {
                "id": sid,
                "status": "UNMANAGED",
                "detail": "installed but not in manifest",
                "enabled": None,
                "category": None,
                "source_type": "unknown",
            }
        )
    return rows


def read_live_lock() -> dict[str, Any]:
    if not LOCK_PATH.exists():
        return {}
    try:
        data = json.loads(LOCK_PATH.read_text(encoding="utf-8"))
        return data.get("skills") or {}
    except (OSError, json.JSONDecodeError):
        return {}


# ---------------------------------------------------------------------------
# Update (deliberate)
# ---------------------------------------------------------------------------

def update_skills(
    ids: list[str],
    target: Path,
    *,
    yes: bool = False,
    dry_run: bool = True,
) -> list[dict[str, Any]]:
    manifests = load_manifests()
    skills = skill_map(manifests)
    sources = source_map(manifests)
    results = []
    for sid in ids:
        skill = skills.get(sid)
        if not skill:
            results.append({"id": sid, "action": "error", "detail": "unknown skill"})
            continue
        src_id = (skill.get("source") or {}).get("id")
        source = sources.get(src_id) if src_id else None
        if not yes and not dry_run:
            raise SystemExit("Refusing update without --yes (or use --dry-run)")
        results.append(
            install_skill(
                skill, source, target, force=True, dry_run=dry_run or not yes, repo_cache=None
            )
        )
        if results[-1].get("action") == "installed" and results[-1].get("checksum"):
            # update manifest checksum in memory then write
            skill["checksum"] = results[-1]["checksum"]
            skill["last_verified"] = date.today().isoformat()
    if any(r.get("action") == "installed" for r in results):
        write_skills_manifest(list(skills.values()), manifests["skills"])
    return results


def write_skills_manifest(skill_list: list[dict[str, Any]], original_doc: dict[str, Any]) -> None:
    doc = dict(original_doc)
    # preserve order by original ids then append
    by_id = {s["id"]: s for s in skill_list}
    ordered = []
    for s in original_doc.get("skills", []):
        ordered.append(by_id.pop(s["id"], s))
    ordered.extend(by_id.values())
    doc["skills"] = ordered
    path = MANIFEST_DIR / "skills.yaml"
    path.write_text(yaml_dump(doc), encoding="utf-8")


# ---------------------------------------------------------------------------
# Bootstrap workbench / project
# ---------------------------------------------------------------------------

def check_prerequisites() -> list[dict[str, str]]:
    checks = []
    for name, fn in [
        ("python", lambda: sys.version.split()[0]),
        ("git", lambda: subprocess.check_output(["git", "--version"], text=True).strip()),
        ("node", lambda: subprocess.check_output(["node", "-v"], text=True).strip() if shutil.which("node") else None),
        ("npx", lambda: "yes" if shutil.which("npx") else None),
    ]:
        try:
            if name in {"node", "npx"} and not shutil.which(name):
                checks.append({"name": name, "status": "missing", "detail": "optional for skills CLI; git install path still works"})
                continue
            detail = fn()
            if not detail:
                checks.append({"name": name, "status": "missing", "detail": ""})
            else:
                checks.append({"name": name, "status": "ok", "detail": str(detail)})
        except Exception as exc:  # noqa: BLE001
            checks.append({"name": name, "status": "missing", "detail": str(exc)})
    checks.append({"name": "os", "status": "ok", "detail": platform.platform()})
    return checks


def apply_overlays(target_skills: Path, overlays_dir: Path | None = None) -> list[str]:
    """Copy overlay notes next to skills as OVERLAY.md markers (never modify SKILL.md)."""
    overlays_dir = overlays_dir or (ROOT / "skills" / "overlays")
    applied = []
    if not overlays_dir.exists():
        return applied
    marker_dir = target_skills / "_workbench_overlays"
    marker_dir.mkdir(parents=True, exist_ok=True)
    for f in overlays_dir.glob("*.md"):
        dest = marker_dir / f.name
        shutil.copy2(f, dest)
        applied.append(str(dest))
    # also copy index
    index = marker_dir / "README.md"
    index.write_text(
        "# Workbench overlays\n\n"
        "These files customize agent behavior without modifying upstream skills.\n"
        "Precedence: upstream skill → workbench defaults → overlays → project instructions → user request.\n",
        encoding="utf-8",
    )
    return applied


def bootstrap_workbench(
    profile: str,
    target: Path,
    *,
    dry_run: bool = False,
    force: bool = False,
    method: str | None = None,
) -> dict[str, Any]:
    report: dict[str, Any] = {
        "when": datetime.now(timezone.utc).isoformat(),
        "profile": profile,
        "skills_dir": str(target),
        "prerequisites": check_prerequisites(),
        "install": [],
        "overlays": [],
        "validation": [],
        "install_commands": print_install_commands(profile),
    }
    missing_req = [
        c
        for c in report["prerequisites"]
        if c["name"] in {"python", "git"} and c["status"] != "ok"
    ]
    if missing_req:
        report["ok"] = False
        report["error"] = f"Missing required prerequisites: {[c['name'] for c in missing_req]}"
        return report

    report["install"] = install_profile(
        profile, target, force=force, dry_run=dry_run, method=method
    )
    if not dry_run:
        report["overlays"] = apply_overlays(target)
        report["validation"] = audit_skills(target, security=True)
    report["ok"] = not any(r.get("action") == "error" for r in report["install"])
    return report


def bootstrap_project(project: Path, *, force: bool = False, yes: bool = False) -> dict[str, Any]:
    project = project.expanduser().resolve()
    if not project.exists():
        raise SystemExit(f"Project path does not exist: {project}")

    existing = []
    for name in ("AGENTS.md", "CLAUDE.md", ".cursor", ".github", ".ai"):
        if (project / name).exists():
            existing.append(name)

    report = {"project": str(project), "existing": existing, "written": [], "skipped": []}

    def write_file(rel: str, content: str) -> None:
        dest = project / rel
        if dest.exists() and not force:
            if not yes:
                report["skipped"].append(rel)
                return
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists() and not force:
            report["skipped"].append(rel + " (exists)")
            return
        dest.write_text(content, encoding="utf-8")
        report["written"].append(rel)

    # Integrate carefully with existing AGENTS.md
    agents_src = (ROOT / "templates" / "AGENTS.md").read_text(encoding="utf-8")
    agents_dest = project / "AGENTS.md"
    if agents_dest.exists() and not force:
        report["skipped"].append("AGENTS.md (exists — not overwritten)")
        # write companion instead
        write_file(".ai/AGENTS.workbench.md", agents_src)
        note = (
            "\n\n<!-- agent-workbench -->\n"
            "See `.ai/AGENTS.workbench.md` for Agent Workbench defaults. "
            "Do not remove project-specific instructions above.\n"
        )
        # only append marker once
        current = agents_dest.read_text(encoding="utf-8")
        if "agent-workbench" not in current and yes:
            agents_dest.write_text(current.rstrip() + note, encoding="utf-8")
            report["written"].append("AGENTS.md (appended workbench pointer)")
        elif "agent-workbench" not in current:
            report["skipped"].append("AGENTS.md append (pass --yes to append pointer)")
    else:
        write_file("AGENTS.md", agents_src)

    # templates
    mapping = {
        ".ai/project-context.md": ROOT / "templates" / "project-context" / "project-context.md",
        ".ai/skill-routing.md": ROOT / "templates" / ".ai" / "skill-routing.md",
        ".ai/workflows/README.md": ROOT / "templates" / ".ai" / "workflows" / "README.md",
        ".ai/prompts/README.md": ROOT / "templates" / ".ai" / "prompts" / "README.md",
    }
    for rel, src in mapping.items():
        if src.exists():
            write_file(rel, src.read_text(encoding="utf-8"))

    # copy selected workflow pointers
    for wf in ("existing-project.md", "new-project.md"):
        src = ROOT / "workflows" / wf
        if src.exists():
            write_file(f".ai/workflows/{wf}", src.read_text(encoding="utf-8"))

    report["ok"] = True
    return report


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def print_table(rows: list[dict[str, Any]]) -> None:
    if not rows:
        print("(none)")
        return
    width = max(len(r["id"]) for r in rows)
    print(f"{'Skill'.ljust(width)}  Status")
    print("-" * (width + 2 + 24))
    for r in rows:
        extra = f"  {r['detail']}" if r.get("detail") else ""
        print(f"{r['id'].ljust(width)}  {r['status']}{extra}")
        if r.get("security"):
            for s in r["security"]:
                print(f"{' ' * width}  ! {s}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="workbench", description="Agent Workbench CLI")
    parser.add_argument("--skills-dir", help="Override skills install directory (or set AGENT_SKILLS_DIR)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_boot = sub.add_parser("bootstrap", help="Bootstrap workbench skills for a profile")
    p_boot.add_argument("--profile", default="core")
    p_boot.add_argument("--dry-run", action="store_true")
    p_boot.add_argument("--force", action="store_true")
    p_boot.add_argument(
        "--method",
        choices=["npx-skills", "git"],
        help="Install method override (default: per-skill / npx-skills)",
    )
    p_boot.add_argument("--json", action="store_true")

    p_inst = sub.add_parser("install", help="Install skills for a profile")
    p_inst.add_argument("--profile", default="core")
    p_inst.add_argument("--dry-run", action="store_true")
    p_inst.add_argument("--force", action="store_true")
    p_inst.add_argument("--method", choices=["npx-skills", "git"])
    p_inst.add_argument("--json", action="store_true")

    p_audit = sub.add_parser("audit", help="Audit installed skills vs manifest")
    p_audit.add_argument("--no-security", action="store_true")
    p_audit.add_argument("--json", action="store_true")

    p_upd = sub.add_parser("update", help="Deliberately update specific skills")
    p_upd.add_argument("skills", nargs="+", help="Skill ids to update")
    p_upd.add_argument("--yes", action="store_true", help="Apply changes (otherwise dry-run)")
    p_upd.add_argument("--dry-run", action="store_true", default=True)
    p_upd.add_argument("--json", action="store_true")

    p_proj = sub.add_parser("project-bootstrap", help="Bootstrap AI instructions into a project")
    p_proj.add_argument("path")
    p_proj.add_argument("--force", action="store_true", help="Overwrite existing generated files")
    p_proj.add_argument("--yes", action="store_true", help="Allow appending pointer to existing AGENTS.md")
    p_proj.add_argument("--json", action="store_true")

    p_pre = sub.add_parser("prereqs", help="Check prerequisites")
    p_pre.add_argument("--json", action="store_true")

    p_prof = sub.add_parser("profiles", help="List profiles / resolve skills")
    p_prof.add_argument("--profile")
    p_prof.add_argument("--json", action="store_true")

    p_pin = sub.add_parser(
        "pin",
        help="Record workbench checksums for currently installed skills (deliberate)",
    )
    p_pin.add_argument("skills", nargs="*", help="Skill ids (default: all installed managed skills)")
    p_pin.add_argument("--yes", action="store_true", help="Write skills.yaml")
    p_pin.add_argument("--json", action="store_true")

    p_val = sub.add_parser("validate", help="Validate manifests (no network, no skill install)")
    p_val.add_argument("--json", action="store_true")

    p_print = sub.add_parser("print-install", help="Print primary npx skills install commands")
    p_print.add_argument("--profile", default=None)
    p_print.add_argument("--json", action="store_true")

    args = parser.parse_args(argv)
    target = skills_dir(args.skills_dir)

    if args.cmd == "validate":
        errs = validate_manifests()
        if args.json:
            print(json.dumps(errs, indent=2))
        else:
            if not errs:
                print("OK: manifests valid")
            else:
                for e in errs:
                    print(f"{e['level'].upper()} {e['code']}: {e['message']}")
        return 1 if any(e["level"] == "error" for e in errs) else 0

    if args.cmd == "print-install":
        lines = print_install_commands(args.profile)
        if args.json:
            print(json.dumps(lines, indent=2))
        else:
            for line in lines:
                print(line)
        return 0

    if args.cmd == "prereqs":
        rows = check_prerequisites()
        if args.json:
            print(json.dumps(rows, indent=2))
        else:
            for r in rows:
                print(f"{r['name']}: {r['status']} {r.get('detail','')}")
        return 0

    if args.cmd == "profiles":
        manifests = load_manifests()
        if args.profile:
            ids = resolve_profile(manifests["profiles"], args.profile)
            if args.json:
                print(json.dumps(ids, indent=2))
            else:
                print(f"Profile {args.profile}: {len(ids)} skills")
                for i in ids:
                    print(f"  - {i}")
        else:
            profiles = manifests["profiles"].get("profiles", {})
            if args.json:
                print(json.dumps(profiles, indent=2))
            else:
                for name, prof in profiles.items():
                    print(f"{name}: {prof.get('description','')}")
        return 0

    if args.cmd == "pin":
        manifests = load_manifests()
        skills = skill_map(manifests)
        ids = args.skills or [
            sid
            for sid in skills
            if (target / sid).exists() and (skills[sid].get("source") or {}).get("type") != "unknown"
        ]
        planned = []
        for sid in ids:
            skill = skills.get(sid)
            if not skill:
                planned.append({"id": sid, "action": "error", "detail": "unknown"})
                continue
            dest = target / sid
            if not dest.exists():
                planned.append({"id": sid, "action": "missing", "detail": str(dest)})
                continue
            checksum = folder_checksum(dest)
            planned.append(
                {
                    "id": sid,
                    "action": "pin",
                    "checksum": checksum,
                    "previous": skill.get("checksum") or "",
                }
            )
            if args.yes:
                skill["checksum"] = checksum
                skill["last_verified"] = date.today().isoformat()
        if args.yes:
            write_skills_manifest(list(skills.values()), manifests["skills"])
        if args.json:
            print(json.dumps(planned, indent=2))
        else:
            mode = "APPLIED" if args.yes else "DRY-RUN"
            print(f"Pin checksums ({mode}):")
            for row in planned:
                print(
                    f"  {row['id']}: {row['action']} {row.get('checksum', row.get('detail',''))[:24]}"
                )
            if not args.yes:
                print("Re-run with --yes to write manifest/skills.yaml")
        return 0

    if args.cmd in {"bootstrap", "install"}:
        method = getattr(args, "method", None)
        if args.cmd == "bootstrap":
            report = bootstrap_workbench(
                args.profile, target, dry_run=args.dry_run, force=args.force, method=method
            )
        else:
            report = {
                "install": install_profile(
                    args.profile,
                    target,
                    force=args.force,
                    dry_run=args.dry_run,
                    method=method,
                ),
                "install_commands": print_install_commands(args.profile),
                "ok": True,
            }
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            print(f"Target: {target}")
            if args.cmd == "bootstrap":
                print("Prerequisites:")
                for c in report.get("prerequisites", []):
                    print(f"  {c['name']}: {c['status']} {c.get('detail','')}")
                print("Primary install commands:")
                for line in report.get("install_commands") or []:
                    print(f"  {line}")
            print("Install results:")
            for r in report.get("install", []):
                line = f"  {r['id']}: {r['action']}"
                if r.get("detail"):
                    line += f" — {r['detail']}"
                if r.get("warning"):
                    line += f" WARNING: {r['warning']}"
                print(line)
                for s in r.get("security") or []:
                    print(f"    ! {s}")
            if report.get("overlays"):
                print(f"Overlays applied: {len(report['overlays'])}")
            if report.get("error"):
                print(report["error"])
                return 1
        return 0 if report.get("ok", True) else 1

    if args.cmd == "audit":
        rows = audit_skills(target, security=not args.no_security)
        if args.json:
            print(json.dumps(rows, indent=2))
        else:
            print(f"Skills dir: {target}")
            print_table(rows)
        return 0

    if args.cmd == "update":
        # default dry-run unless --yes
        dry = not args.yes
        results = update_skills(args.skills, target, yes=args.yes, dry_run=dry)
        if args.json:
            print(json.dumps(results, indent=2))
        else:
            mode = "DRY-RUN" if dry else "APPLIED"
            print(f"Update ({mode}):")
            for r in results:
                print(f"  {r['id']}: {r['action']} {r.get('detail','')}")
            if dry:
                print("Re-run with --yes to apply.")
        return 0

    if args.cmd == "project-bootstrap":
        report = bootstrap_project(Path(args.path), force=args.force, yes=args.yes)
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            print(f"Project: {report['project']}")
            if report["existing"]:
                print(f"Existing agent files: {', '.join(report['existing'])}")
            print("Written:")
            for w in report["written"]:
                print(f"  + {w}")
            print("Skipped:")
            for s in report["skipped"]:
                print(f"  = {s}")
        return 0

    return 1


def _ensure_path() -> None:
    lib = str(Path(__file__).resolve().parent)
    if lib not in sys.path:
        sys.path.insert(0, lib)


_ensure_path()

if __name__ == "__main__":
    raise SystemExit(main())
