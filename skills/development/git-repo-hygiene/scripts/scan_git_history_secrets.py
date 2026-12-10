#!/usr/bin/env python3
"""Scan every git object in a repository for high-confidence secret patterns.

Usage:
    python3 scan_git_history_secrets.py [--repo PATH] [--max-mb N] [--json] [--fail-on-hit]

Exit codes:
    0 = scan completed (review the report)
    2 = hits found, only when --fail-on-hit is passed

Design notes:
- Streams ``git cat-file --batch-all-objects --batch``. Feeding every SHA to
  ``git cat-file --batch`` through stdin before reading stdout deadlocks once
  both pipes fill.
- Masks every match. Never prints a full credential.
- Skips binary blobs and blobs larger than --max-mb (default 5 MiB).
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

PATTERNS = {
    "sk-key": re.compile(r"(?<![A-Za-z0-9])sk-(?:ant-|or-v1-|proj-)?[A-Za-z0-9][A-Za-z0-9_-]{15,}"),
    "github-token": re.compile(r"(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{30,}"),
    "google-api-key": re.compile(r"AIza[0-9A-Za-z_-]{30,}"),
    "aws-access-key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "slack-token": re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),
    "private-key": re.compile(r"-----BEGIN (?:RSA |OPENSSH |EC |PGP |DSA )?PRIVATE KEY-----"),
    "jwt": re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}"),
    "telegram-token": re.compile(r"\b[0-9]{8,10}:[A-Za-z0-9_-]{30,}"),
    "discord-token": re.compile(r"[MN][A-Za-z\d]{23}\.[\w-]{6}\.[\w-]{27}"),
    "supabase-secret": re.compile(r"sb_secret_[A-Za-z0-9_-]{10,}"),
    "db-url-credentials": re.compile(
        r"(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis)://[^\s:@/]+:[^\s@/]{4,}@"
    ),
}


def mask(value: str) -> str:
    return value if len(value) <= 14 else value[:6] + "..." + value[-4:]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", default=".")
    parser.add_argument("--max-mb", type=int, default=5)
    parser.add_argument("--json", action="store_true", help="emit machine-readable JSON")
    parser.add_argument("--fail-on-hit", action="store_true")
    args = parser.parse_args()

    repo = Path(args.repo).expanduser().resolve()
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=repo,
                          capture_output=True, text=True)
    if head.returncode != 0:
        print(f"not a git repository: {repo}", file=sys.stderr)
        return 1

    listing = subprocess.run(["git", "rev-list", "--objects", "--all"], cwd=repo,
                             capture_output=True).stdout.splitlines()
    paths: dict[str, str] = {}
    for line in listing:
        sha, _, path = line.partition(b" ")
        key = sha.decode()
        value = path.decode("utf-8", "replace")
        if value and (key not in paths or len(value) < len(paths[key])):
            paths[key] = value

    proc = subprocess.Popen(["git", "cat-file", "--batch-all-objects", "--batch"],
                            cwd=repo, stdout=subprocess.PIPE)
    assert proc.stdout is not None
    max_bytes = args.max_mb * 1024 * 1024
    hits = []
    counts: Counter[str] = Counter()
    blobs = skipped_binary = skipped_large = 0

    while True:
        header = proc.stdout.readline()
        if not header:
            break
        parts = header.rstrip(b"\n").split(b" ")
        if len(parts) != 3:
            break
        sha, obj_type, size_raw = parts[0].decode(), parts[1], int(parts[2])
        if obj_type != b"blob":
            proc.stdout.read(size_raw + 1)
            continue
        if size_raw > max_bytes:
            skipped_large += 1
            proc.stdout.read(size_raw + 1)
            continue
        data = proc.stdout.read(size_raw)
        proc.stdout.read(1)
        if b"\x00" in data[:8192]:
            skipped_binary += 1
            continue
        blobs += 1
        text = data.decode("utf-8", "replace")
        for name, pattern in PATTERNS.items():
            for match in pattern.finditer(text):
                counts[name] += 1
                hits.append({
                    "pattern": name,
                    "path": paths.get(sha, "?"),
                    "line": text.count("\n", 0, match.start()) + 1,
                    "match": mask(match.group(0)),
                    "object": sha[:12],
                })
    proc.stdout.close()
    proc.wait()

    summary = {
        "repo": str(repo),
        "head": head.stdout.strip(),
        "objects_listed": len(listing),
        "blobs_scanned": blobs,
        "binary_skipped": skipped_binary,
        "large_skipped": skipped_large,
        "hits": len(hits),
        "by_pattern": dict(sorted(counts.items())),
    }

    if args.json:
        print(json.dumps({**summary, "findings": hits}, indent=2))
    else:
        print(json.dumps(summary, indent=2))
        if hits:
            print("\nFindings (masked; review each in context):")
            for hit in hits:
                print(f"  {hit['pattern']:18s} {hit['path']}:{hit['line']}  {hit['match']}  {hit['object']}")
        else:
            print("\nNo high-confidence secret patterns found.")

    return 2 if args.fail_on_hit and hits else 0


if __name__ == "__main__":
    raise SystemExit(main())
