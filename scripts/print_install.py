#!/usr/bin/env python3
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "lib"))
os.environ["PYTHONPATH"] = str(ROOT / "scripts" / "lib")

from workbench import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main(["print-install", *sys.argv[1:]]))
