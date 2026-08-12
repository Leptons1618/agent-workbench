#!/usr/bin/env python3
"""Local + CI validation entrypoint (no network skill installs)."""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT / "scripts" / "lib"
sys.path.insert(0, str(LIB))
os.environ["PYTHONPATH"] = str(LIB)

from workbench import main as workbench_main  # noqa: E402


def main() -> int:
    print("== validate manifests ==")
    rc = workbench_main(["validate"])
    if rc != 0:
        return rc

    print("\n== dry-run bootstrap (core, isolated skills dir, git method) ==")
    with tempfile.TemporaryDirectory(prefix="awb-validate-") as tmp:
        rc = workbench_main(
            [
                "--skills-dir",
                tmp,
                "bootstrap",
                "--profile",
                "core",
                "--dry-run",
                "--method",
                "git",
            ]
        )
        if rc != 0:
            return rc

    print("\n== print-install (core) ==")
    rc = workbench_main(["print-install", "--profile", "core"])
    if rc != 0:
        return rc

    print("\nOK: validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
