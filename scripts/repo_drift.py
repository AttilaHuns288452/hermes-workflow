#!/usr/bin/env python3
"""Repo drift check: does the public hermes-workflow repo still describe and carry
the live skill tree?

Compares ~/.hermes/skills against the repo's skills/ by frontmatter name (dir name
fallback), and checks the counts advertised in the repo's own docs.

Exit 0 = in sync (or only unpublished local work, reported).
Exit 1 = the repo is stale or its docs advertise a wrong number.
Exit 2 = the live skills root is missing, so comparison is impossible.
"""
from __future__ import annotations

import argparse
import pathlib
import re
import sys

import yaml

REPO = pathlib.Path(__file__).resolve().parents[1]
REPO_SKILLS = REPO / "skills"
LIVE = pathlib.Path.home() / ".hermes/skills"
DOC_COUNT_FILES = ["README.md", "SKILLS_CATALOG.md", "INTEGRATION.md"]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live-root", type=pathlib.Path, default=LIVE,
                        help="live skills root (default: ~/.hermes/skills)")
    parser.add_argument("--repo-root", type=pathlib.Path, default=REPO,
                        help="published repository root (default: script parent)")
    parser.add_argument("--all", action="store_true",
                        help="print all stale, unpublished, and ref drift entries")
    return parser.parse_args()


def is_archived(path: pathlib.Path) -> bool:
    return (
        ".archive" in path.parts
        or "node_modules" in path.parts
        or "__pycache__" in path.parts
        or path.suffix == ".pyc"
    )


def collect_by_path(root: pathlib.Path) -> dict[str, pathlib.Path]:
    return {
        str(f.relative_to(root)): f
        for f in root.rglob("SKILL.md")
        if not is_archived(f)
    }


def collect(root: pathlib.Path) -> dict[str, pathlib.Path]:
    out: dict[str, pathlib.Path] = {}
    for f in sorted(root.rglob("SKILL.md")):
        if is_archived(f):
            continue
        name = f.parent.name
        try:
            fm = yaml.safe_load(f.read_text(errors="replace").split("---", 2)[1])
            if isinstance(fm, dict) and fm.get("name"):
                name = str(fm["name"]).strip().casefold()
        except Exception:
            pass
        out.setdefault(name, f)
    return out


def advertised_counts(repo_root: pathlib.Path) -> list[tuple[str, int]]:
    found = []
    for rel in DOC_COUNT_FILES:
        p = repo_root / rel
        if not p.exists():
            continue
        text = p.read_text(errors="replace")
        nums = re.findall(r"\b(\d{1,3}(?:,\d{3})+|\d{3,4})\b\s*(?:repository\s+)?(?:SKILL\.md|skills)", text, re.I)
        if not nums:
            nums = re.findall(r"skills[- ](\d{3,4})", text, re.I)
        if nums:
            found.append((rel, int(nums[0].replace(",", "").replace(".", ""))))
    return found


def _supporting_files(skill_dir: pathlib.Path) -> set[pathlib.Path]:
    """Return supporting files inside skill_dir, excluding nested child skills."""
    child_skill_dirs = [
        p.parent
        for p in skill_dir.rglob("SKILL.md")
        if p.parent != skill_dir and not is_archived(p)
    ]
    out: set[pathlib.Path] = set()
    for p in skill_dir.rglob("*"):
        if not p.is_file() or is_archived(p) or ".bak" in p.name or p.name.endswith(".tmp"):
            continue
        if any(p == cd or cd in p.parents for cd in child_skill_dirs):
            continue
        out.add(p.relative_to(skill_dir))
    return out


def _same_bytes(a: pathlib.Path, b: pathlib.Path) -> bool:
    """Byte comparison that ignores line-ending style.

    Git's autocrlf converts CRLF->LF on checkout, so a PowerShell script that is
    CRLF locally and LF in the repo is not real drift. Compare normalized bytes.
    """
    x, y = a.read_bytes(), b.read_bytes()
    if x == y:
        return True
    return x.replace(b"\r\n", b"\n") == y.replace(b"\r\n", b"\n")


def main() -> int:
    args = parse_args()
    repo_root = args.repo_root.resolve()
    repo_skills = repo_root / "skills"
    live_root = args.live_root.expanduser().resolve()
    if not repo_skills.is_dir():
        raise SystemExit(f"repo skills root does not exist: {repo_skills}")
    if not live_root.is_dir():
        print(f"LIVE ROOT MISSING: {live_root}; unable to compare repository drift")
        return 2
    repo = collect(repo_skills)
    live = collect(live_root)
    repo_paths = collect_by_path(repo_skills)
    live_paths = collect_by_path(live_root)
    shared_paths = set(repo_paths) & set(live_paths)
    stale_paths = sorted(
        rel for rel in shared_paths
        if not _same_bytes(repo_paths[rel], live_paths[rel])
    )
    # Name-based output preserves the old useful summary, while path-based comparison
    # prevents duplicate frontmatter names from hiding a changed copy.
    repo_only = sorted(set(repo) - set(live))
    local_only = sorted(set(live) - set(repo))

    actual_files = len(repo_paths)
    print(f"repo SKILL.md files: {actual_files} | unique names: {len(repo)} | live: {len(live)} | shared: {len(set(repo) & set(live))}")
    print(f"stale (path content differs): {len(stale_paths)} | unpublished local: {len(local_only)} | library-only: {len(repo_only)}")
    limit = None if args.all else 5
    for rel in stale_paths[:limit]:
        print(f"  stale: {rel}")
    for n in local_only[:limit]:
        print(f"  unpublished: {n}")

    # SKILL.md-only comparison misses reference files: a skill whose body is in sync
    # can still be missing a dozen references/ files locally published (found 2026-11-16
    # on productivity/supabase - 2 refs in the repo vs 13 live). Compare every tracked
    # file under each shared skill dir, excluding nested child skill dirs.
    ref_drift: list[str] = []
    for rel in sorted(shared_paths):
        repo_dir = repo_paths[rel].parent
        live_dir = live_paths[rel].parent
        if not live_dir.is_dir():
            continue
        repo_files = _supporting_files(repo_dir)
        live_files = _supporting_files(live_dir)
        for f in sorted(live_files - repo_files):
            ref_drift.append(f"{rel.rsplit('/', 1)[0]}/{f} (missing)")
        for f in sorted(repo_files & live_files):
            if f.name == "SKILL.md" and f.parent == pathlib.Path("."):
                continue  # already reported as `stale` above; don't double count
            if not _same_bytes(repo_dir / f, live_dir / f):
                ref_drift.append(f"{rel.rsplit('/', 1)[0]}/{f} (differs)")
    if ref_drift:
        print(f"supporting files out of sync: {len(ref_drift)}")
        for x in ref_drift[:limit]:
            print(f"  ref: {x}")

    bad_counts = [(repo_root / f, n) for f, n in advertised_counts(repo_root) if n != actual_files]
    for f, n in bad_counts:
        print(f"COUNT DRIFT: {f} advertises {n}, repo holds {actual_files}")

    if bad_counts or stale_paths or ref_drift:
        print("DRIFT: repo needs a sync (skill-library-publication)")
        return 1
    print("OK: repo matches the live tree" + (" (new local work pending publication)" if local_only else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
