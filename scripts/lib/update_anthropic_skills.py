"""Update Anthropic skills provenance and normalize skills.yaml."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "lib"))

from yaml_simple import dump, load  # noqa: E402

ANTHROPIC = {
    "algorithmic-art": {
        "path": "skills/algorithmic-art",
        "category": "design",
        "tags": ["creative", "p5"],
        "priority": "low",
        "optional": True,
        "notes": "Verified in anthropics/skills via npx skills add anthropics/skills -l @ pinned SHA.",
    },
    "brand-guidelines": {
        "path": "skills/brand-guidelines",
        "category": "design",
        "tags": ["brand", "anthropic"],
        "priority": "low",
        "optional": True,
        "notes": "Verified in anthropics/skills via npx skills -l @ pinned SHA.",
    },
    "canvas-design": {
        "path": "skills/canvas-design",
        "category": "design",
        "tags": ["creative"],
        "priority": "low",
        "optional": True,
        "notes": "Verified in anthropics/skills via npx skills -l @ pinned SHA.",
    },
    "claude-api": {
        "path": "skills/claude-api",
        "category": "ai",
        "tags": ["anthropic", "api"],
        "priority": "medium",
        "optional": True,
        "notes": "Verified in anthropics/skills via npx skills -l @ pinned SHA.",
    },
    "doc-coauthoring": {
        "path": "skills/doc-coauthoring",
        "category": "core",
        "tags": ["docs"],
        "priority": "medium",
        "optional": True,
        "notes": "Verified in anthropics/skills via npx skills -l @ pinned SHA.",
    },
    "mcp-builder": {
        "path": "skills/mcp-builder",
        "category": "ai",
        "tags": ["mcp"],
        "priority": "medium",
        "optional": True,
        "notes": "Verified in anthropics/skills via npx skills -l @ pinned SHA.",
    },
    "theme-factory": {
        "path": "skills/theme-factory",
        "category": "design",
        "tags": ["themes"],
        "priority": "low",
        "optional": True,
        "notes": "Verified in anthropics/skills via npx skills -l @ pinned SHA.",
    },
    "web-artifacts-builder": {
        "path": "skills/web-artifacts-builder",
        "category": "frontend",
        "tags": ["artifacts", "react"],
        "priority": "low",
        "optional": True,
        "notes": "Verified in anthropics/skills via npx skills -l @ pinned SHA.",
    },
}


def clean_str(v):
    if v is None:
        return ""
    if isinstance(v, str):
        return v
    return v


def main() -> None:
    path = ROOT / "manifest" / "skills.yaml"
    doc = load(path.read_text(encoding="utf-8"))
    skills = doc["skills"]
    by_id = {s["id"]: s for s in skills}

    for sid, meta in ANTHROPIC.items():
        s = by_id[sid]
        s["source"] = {
            "type": "git",
            "id": "anthropics-skills",
            "path": meta["path"],
            "lock_key": sid,
            "npx_skill": sid,
        }
        s["enabled"] = True
        s["optional"] = meta["optional"]
        s["category"] = meta["category"]
        s["tags"] = meta["tags"]
        s["priority"] = meta["priority"]
        s["notes"] = meta["notes"]
        s["last_verified"] = "2026-08-12"
        s["lock_hash"] = clean_str(s.get("lock_hash"))
        s["checksum"] = clean_str(s.get("checksum"))

    # Ensure frontend-design has npx_skill
    fd = by_id["frontend-design"]
    fd["source"]["npx_skill"] = "frontend-design"
    fd["source"]["path"] = "skills/frontend-design"

    # Normalize all skills: empty strings, add npx_skill default, install.method
    for s in skills:
        for key in ("lock_hash", "checksum", "last_verified", "notes"):
            if s.get(key) is None:
                s[key] = ""
            elif isinstance(s.get(key), str) and s[key].strip() == "" and s[key] != "":
                s[key] = ""
        src = s.setdefault("source", {})
        if src.get("type") == "git" and not src.get("npx_skill"):
            src_path = src.get("path") or ""
            if not (src_path.endswith("react-best-practices") or src_path.endswith("soft-skill")):
                src.setdefault("npx_skill", s["id"])

        install = s.setdefault("install", {})
        install.setdefault("target", "user")
        install.setdefault("method", "npx-skills")  # primary; git is fallback

    # Explicit npx skill names where folder id differs from CLI skill selector
    special_npx = {
        "vercel-react-best-practices": "vercel-react-best-practices",
        "high-end-visual-design": "high-end-visual-design",
        "stitch-code-to-design": "stitch::code-to-design",
        "stitch-extract-design-md": "stitch::extract-design-md",
        "stitch-extract-static-html": "stitch::extract-static-html",
        "stitch-generate-design": "stitch::generate-design",
        "stitch-manage-design-system": "stitch::manage-design-system",
        "stitch-react-components": "stitch::react-components",
        "stitch-react-native": "stitch::react-native",
        "stitch-upload-to-stitch": "stitch::upload-to-stitch",
    }
    for sid, npx_name in special_npx.items():
        if sid in by_id and by_id[sid].get("source", {}).get("type") == "git":
            by_id[sid]["source"]["npx_skill"] = npx_name

    # local skills: method local
    for s in skills:
        if s.get("source", {}).get("type") == "local":
            s["install"]["method"] = "local"

    path.write_text(dump(doc), encoding="utf-8")
    print("updated", len(ANTHROPIC), "anthropic skills; total", len(skills))


if __name__ == "__main__":
    main()
