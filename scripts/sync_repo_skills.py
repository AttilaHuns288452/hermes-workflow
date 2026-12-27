#!/usr/bin/env python3
"""Sync the public repo's skills/ tree from the live ~/.hermes/skills tree.

Only shared paths are touched: a skill that exists on both sides but whose bytes
differ (SKILL.md or any supporting file). Local-only skills are NOT published and
repo-only skills are NOT pruned; both are deliberate.

The drift checker reports iteratively, so this loops until it reports clean.

  python3 scripts/sync_repo_skills.py --dry-run
  python3 scripts/sync_repo_skills.py
"""
from __future__ import annotations

import pathlib
import re
import shutil
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
LIVE = pathlib.Path.home() / ".hermes" / "skills"
CHECK = REPO / "scripts" / "repo_drift.py"


def drift() -> tuple[int, list[str]]:
    p = subprocess.run([sys.executable, str(CHECK), "--all"], capture_output=True, text=True)
    out = p.stdout + p.stderr
    paths = []
    for line in out.splitlines():
        m = re.match(r"\s+(?:stale|ref):\s+(.+?)(?:\s+\((?:missing|differs)\))?\s*$", line)
        if m:
            paths.append(m.group(1).strip())
    return p.returncode, paths


def main() -> int:
    dry = "--dry-run" in sys.argv
    for attempt in range(1, 8):
        rc, paths = drift()
        if rc == 0:
            print(f"clean after {attempt - 1} pass(es)")
            return 0
        if not paths:
            print(f"drift reported but no syncable paths parsed (rc={rc})")
            return 1
        print(f"pass {attempt}: {len(paths)} path(s)")
        for rel in paths:
            src, dst = LIVE / rel, REPO / "skills" / rel
            if not src.exists():
                print(f"  skip (not in live tree): {rel}")
                continue
            print(f"  {'would copy' if dry else 'copy'}: {rel}")
            if not dry:
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
        if dry:
            return 0
    print("still drifted after 7 passes")
    return 1


if __name__ == "__main__":
    sys.exit(main())
