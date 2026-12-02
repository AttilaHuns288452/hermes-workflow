#!/usr/bin/env python3
"""Restore a Hermes backup from the encrypted rclone remote.

The remote is an rclone *crypt* remote: rclone decrypts on read, so the
download is a normal ZIP. This machine needs the same crypt password in
~/.config/rclone/rclone.conf (or an rclone config that defines the remote),
otherwise the objects are unreadable.

  restore-hermes-backup.py --list
  restore-hermes-backup.py                                  # newest -> ~/.hermes
  restore-hermes-backup.py --backup Hermes_Backup_2026-12-02.zip.enc
  restore-hermes-backup.py --hermes-home /mnt/new-home --force
"""

import argparse
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

REMOTE = "sabiniano_gdrive_crypt"
PATTERN = "Hermes_Backup_*.enc"
REQUIRED = ("config.yaml", "state.db", "profiles", "skills", "memories", "cron", "backup-manifest.json")


def extract_safely(zf: zipfile.ZipFile, target: Path) -> None:
    """Reject archive members that would escape the requested restore root."""
    root = target.resolve()
    for info in zf.infolist():
        destination = (root / info.filename).resolve()
        if destination != root and root not in destination.parents:
            raise SystemExit(f"Archive member escapes restore root: {info.filename}")
    zf.extractall(root)


def rclone(*args, timeout=1800):
    proc = subprocess.run(["rclone", *args], text=True, capture_output=True, timeout=timeout)
    if proc.returncode != 0:
        raise SystemExit(proc.stderr.strip() or proc.stdout.strip())
    return proc.stdout


def list_backups():
    out = rclone("lsf", f"{REMOTE}:", "--files-only", "--include", PATTERN)
    return sorted(line.strip() for line in out.splitlines() if line.strip())


def main():
    ap = argparse.ArgumentParser(description="Restore a Hermes backup")
    ap.add_argument("--list", action="store_true", help="list remote backups and exit")
    ap.add_argument("--backup", help="backup object name (default: newest)")
    ap.add_argument("--hermes-home", default=str(Path.home() / ".hermes"))
    ap.add_argument("--force", action="store_true", help="extract into a non-empty directory")
    args = ap.parse_args()

    names = list_backups()
    if args.list:
        print("\n".join(names) if names else "No backups found")
        return
    if not names:
        raise SystemExit(f"No backups found on {REMOTE}:")
    name = args.backup or names[-1]
    if name not in names:
        raise SystemExit(f"{name} is not on the remote. Available: {', '.join(names)}")

    target = Path(args.hermes_home).expanduser()
    if target.exists() and any(target.iterdir()) and not args.force:
        raise SystemExit(f"{target} is not empty. Re-run with --force to merge into it.")

    with tempfile.TemporaryDirectory(prefix="hermes-restore-") as tmp:
        local = Path(tmp) / "backup.zip"
        print(f"Downloading {name} (rclone decrypts on read) ...")
        rclone("copyto", f"{REMOTE}:{name}", str(local), timeout=3600)
        print(f"Downloaded {local.stat().st_size / 1024 / 1024:.1f} MB")

        with zipfile.ZipFile(local) as zf:
            bad = zf.testzip()
            if bad:
                raise SystemExit(f"Corrupt archive at member {bad}")
            members = set(zf.namelist())
            missing = [
                r for r in REQUIRED
                if not any(m == r or m.startswith(r + "/") for m in members)
            ]
            if missing:
                raise SystemExit(f"Archive is missing required members: {missing}")
            if ".env" not in members:
                print("WARNING: archive has no root .env — this backup predates the dotfile fix")
            target.mkdir(parents=True, exist_ok=True)
            extract_safely(zf, target)

    print(f"Restored {len(members)} members into {target}")
    print("Next: `hermes config check`, then restart the gateway/desktop.")


if __name__ == "__main__":
    main()
