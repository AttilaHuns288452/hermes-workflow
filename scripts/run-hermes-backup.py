#!/usr/bin/env python3
r"""Hermes Daily Google Drive Backup — Linux Edition

Backs up everything related to Hermes to Google Drive.

Backup target: sabiniano_gdrive:Hermes Backup (Google Drive)
Hermes home:   ~/.hermes (override with HERMES_HOME)
"""

import argparse, datetime, json, os, shutil, socket, sqlite3, subprocess, sys, time, zipfile
from pathlib import Path

REAL_HERMES_HOME = Path(os.environ.get("HERMES_HOME", str(Path.home() / ".hermes")))
STAGING_DIR = REAL_HERMES_HOME / "tmp"
LOG_DIR = REAL_HERMES_HOME / "tmp" / "backup-logs"

REMOTE = "sabiniano_gdrive"
DRIVE_FOLDER = "Hermes Backup"
KEEP = 1
# ponytail: effective retention = 2 total (1 previous + this run's new). The old KEEP=2 kept 3
# (retention prunes BEFORE upload) and the 15 GiB Drive quota can't hold 3x ~900 MB alongside
# user content. Bump back if quota frees up (Drive trash verified empty 2026-10-09).

BACKUP_KEY_PATH = REAL_HERMES_HOME / "backup.key"


def _load_backup_key() -> str:
    env = os.environ.get("BACKUP_ENCRYPTION_KEY", "").strip()
    if env:
        return env
    try:
        return BACKUP_KEY_PATH.read_text().strip()
    except OSError:
        return ""

BACKUP_KEY = _load_backup_key()

RCLONE_CONFIG = Path(os.environ.get(
    "RCLONE_CONFIG",
    str(Path.home() / ".config/rclone/rclone.conf")
))

BACKUP_ITEMS = [
    "config.yaml", "SOUL.md", ".env", "auth.json", "channel_directory.json",
    "user_context.md",
    "skills/", "memories/", "lightrag_index/",
    "provider_models_cache.json", "models_dev_cache.json",
    "ollama_cloud_models_cache.json", "context_length_cache.yaml",
    ".skills_prompt_snapshot.json",
    "scripts/", "plugins/", "cron/", "hooks/",
    "kanban/",
    "gateway_state.json", "gateway/", "gateway-connections.json", "platforms/",
    "mcp-tokens/",
    "shared/", "pairing/",
    "logs/", "image_cache/", "audio_cache/", "runtime/",
    "processes.json", "desktop-build-stamp.json",
]

# SQLite files are snapshotted through sqlite3.Connection.backup, never copied hot:
# a raw copy can catch a torn WAL and restore as a corrupt DB.
HOT_DBS = ["state.db", "kanban.db", "response_store.db", "verification_evidence.db"]

# If one of these fails to stage, the archive is not a recovery point — abort instead
# of uploading a backup that silently lacks credentials or history.
CRITICAL_ITEMS = {
    "config.yaml", ".env", "auth.json", "skills/", "memories/",
    "cron/", "plugins/", "scripts/", "mcp-tokens/", "profiles/",
}

def run(cmd, check=True, timeout=300):
    print(f"[RUN] {' '.join(cmd)}")
    try:
        proc = subprocess.run(cmd, text=True, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"Command timed out after {timeout}s: {' '.join(cmd)}")
    if check and proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or proc.stdout.strip())
    return proc

def log(msg: str):
    today = datetime.date.today().isoformat()
    log_path = LOG_DIR / f"hermes-drive-backup-{today}.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    line = f"[{datetime.datetime.now():%Y-%m-%d %H:%M:%S}] {msg}"
    print(line)
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def zipdir(zf, src_dir, arc_prefix=""):
    src_dir = Path(src_dir)
    if not src_dir.exists():
        return
    SKIP_ZIP = {"tmp", "backup-account", "state-snapshots", "node_modules", ".git",
                # ponytail: backups-of-backups, regenerable caches, snapshot assets — refetched/rebuilt on restore
                ".curator_backups", "last30days",
                "models_dev_cache.json", "provider_models_cache.json",
                "ollama_cloud_models_cache.json", "context_length_cache.yaml"}
    for path in sorted(src_dir.rglob("*")):
        if path.is_dir() or path.name.startswith("."):
            continue
        if any(part in SKIP_ZIP for part in path.parts):
            continue
        arcname = str(Path(arc_prefix) / path.relative_to(src_dir))
        zf.write(path, arcname)

def zipfile_entry(zf, src_path, arcname):
    src_path = Path(src_path)
    if src_path.exists() and src_path.is_file():
        try:
            zf.write(src_path, arcname)
            log(f"  + {arcname}")
        except PermissionError:
            log(f"  SKIPPED (permission denied): {src_path}")
        except Exception as e:
            log(f"  SKIPPED ({e}): {src_path}")
    else:
        log(f"  - {arcname} (not found)")

def main():
    parser = argparse.ArgumentParser(description="Hermes Google Drive backup")
    parser.add_argument("--name", default=None, help="Custom backup name")
    parser.add_argument("--hermes-home", default=str(REAL_HERMES_HOME))
    parser.add_argument("--keep", type=int, default=KEEP)
    args = parser.parse_args()

    hermes_home = Path(args.hermes_home)
    keep = args.keep
    today = datetime.date.today().isoformat()
    backup_name = args.name or f"Hermes_Backup_{today}.zip"
    backup_path = STAGING_DIR / backup_name

    STAGING_DIR.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    log("=" * 60)
    log(f"Starting Hermes backup to {REMOTE}:{DRIVE_FOLDER}")
    log(f"Hermes home: {hermes_home}")
    log(f"Backup file: {backup_name}")
    log("=" * 60)

    # Step 1: Manage remote retention
    log("--- Step 1: Managing remote backup retention ---")
    ENC_REMOTE = "sabiniano_gdrive_crypt"
    old_deleted = 0

    list_proc = run(
        ["rclone", "lsjson", f"{REMOTE}:{DRIVE_FOLDER}", "--files-only", "--include", "Hermes_Backup_*.zip"],
        check=False,
    )
    # ponytail: retention is DEFERRED until after a verified upload. Deleting first means a
    # failed upload leaves zero backups (the 2026-12-02 audit found this ordering).
    pending_deletes = []
    if list_proc.returncode == 0 and list_proc.stdout.strip():
        items = json.loads(list_proc.stdout)
        if isinstance(items, dict):
            items = [items]
        for item in items:
            old_path = item.get("Path") or item.get("Name")
            if old_path:
                pending_deletes.append((f"{REMOTE}:{DRIVE_FOLDER}/{old_path}", old_path))
                log(f"  Retention: queued legacy plaintext backup for post-upload delete: {old_path}")
    else:
        log("  Plain remote listing failed (non-fatal)")

    list_enc = run(
        ["rclone", "lsjson", f"{ENC_REMOTE}:", "--files-only", "--include", "Hermes_Backup_*.enc"],
        check=False,
    )
    if list_enc.returncode == 0 and list_enc.stdout.strip():
        enc_items = json.loads(list_enc.stdout)
        if isinstance(enc_items, dict):
            enc_items = [enc_items]
        old_enc = sorted(
            enc_items,
            key=lambda item: item.get("Path") or item.get("Name") or "",
            reverse=True,
        )[keep:]
        for item in old_enc:
            old_path = item.get("Path") or item.get("Name")
            if old_path:
                pending_deletes.append((f"{ENC_REMOTE}:{old_path}", old_path))
                log(f"  Retention: queued old encrypted backup for post-upload delete: {old_path}")
    else:
        log("  Encrypted remote listing failed (non-fatal)")

    # Step 2: Stage files
    log("--- Step 2: Staging backup files ---")
    account_dir = STAGING_DIR / "backup-account"
    if account_dir.exists():
        shutil.rmtree(account_dir, ignore_errors=True)
    account_dir.mkdir(parents=True, exist_ok=True)

    collected_count = 0
    copy_failures = []
    for rel in BACKUP_ITEMS:
        src = hermes_home / rel
        if not src.exists():
            log(f"  - {rel} (not found)")
            continue
        dst = account_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        try:
            if src.is_dir():
                shutil.copytree(src, dst, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", ".git"))
            else:
                shutil.copy2(src, dst)
            collected_count += 1
            log(f"  + {rel}")
        except PermissionError as e:
            copy_failures.append(rel)
            log(f"  ! {rel} (permission: {e})")
        except Exception as e:
            copy_failures.append(rel)
            log(f"  ! {rel} ({e})")

    # Step 2b: SQLite snapshots (WAL-safe), rclone.conf, lightrag graph, external skill refs
    log("--- Step 2b: Special items ---")
    for db_name in HOT_DBS:
        src_db = hermes_home / db_name
        if not src_db.exists():
            log(f"  - {db_name} (not found)")
            continue
        try:
            dst_db = account_dir / db_name
            dst_db.parent.mkdir(parents=True, exist_ok=True)
            src_conn = sqlite3.connect(str(src_db))
            dst_conn = sqlite3.connect(str(dst_db))
            src_conn.backup(dst_conn)  # consistent snapshot incl. WAL
            src_conn.close()
            dst_conn.close()
            collected_count += 1
            log(f"  + {db_name} (sqlite snapshot, {dst_db.stat().st_size / 1024 / 1024:.1f} MB)")
        except Exception as e:
            copy_failures.append(db_name)
            log(f"  ! {db_name} ({e})")

    rclone_conf = RCLONE_CONFIG
    if rclone_conf.exists():
        try:
            shutil.copy2(rclone_conf, account_dir / "rclone.conf")
            collected_count += 1
            log("  + rclone.conf (restore needs Drive access)")
        except Exception as e:
            log(f"  ! rclone.conf ({e})")

    # ponytail: graph + kv only. vdb_* (491 MB) rebuilds from the kv stores with the local
    # embedding model; llm_response_cache (96 MB) and server.log are disposable.
    lr_dir = hermes_home / "lightrag_db"
    if lr_dir.exists():
        try:
            lr_dst = account_dir / "lightrag_db"
            lr_dst.mkdir(parents=True, exist_ok=True)
            for item in lr_dir.iterdir():
                if item.name.startswith(("vdb_", "server.log")) or "llm_response_cache" in item.name:
                    continue
                if item.is_file():
                    shutil.copy2(item, lr_dst / item.name)
            collected_count += 1
            size = sum(f.stat().st_size for f in lr_dst.iterdir() if f.is_file()) / 1024 / 1024
            log(f"  + lightrag_db/ (graph+kv, vectors excluded, {size:.1f} MB)")
        except Exception as e:
            log(f"  ! lightrag_db ({e})")

    # ponytail: only non-git skill library (ECC/hermes-workflow are re-clonable from GitHub)
    ext_refs = Path.home() / "Documents" / "SkillReferences" / "external"
    if ext_refs.exists():
        try:
            shutil.copytree(ext_refs, account_dir / "skillrefs_external", dirs_exist_ok=True)
            collected_count += 1
            log("  + skillrefs_external/ (SkillReferences/external)")
        except Exception as e:
            log(f"  ! skillrefs_external ({e})")

    # Step 3: Profiles
    profiles_src = hermes_home / "profiles"
    if profiles_src.exists():
        log("--- Profiles ---")
        profiles_dst = account_dir / "profiles"
        profiles_dst.mkdir(parents=True, exist_ok=True)
        for profile_dir in sorted(profiles_src.iterdir()):
            if not profile_dir.is_dir():
                continue
            profile_name = profile_dir.name
            log(f"  + profiles/{profile_name}/")
            try:
                shutil.copytree(
                    profile_dir, profiles_dst / profile_name,
                    dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("__pycache__", ".git", ".codegraph"),
                )
                collected_count += 1
            except PermissionError as e:
                copy_failures.append("profiles/")
                log(f"  ! profiles/{profile_name} (permission: {e})")
            except Exception as e:
                copy_failures.append("profiles/")
                log(f"  ! profiles/{profile_name} ({e})")

    critical_failed = sorted(set(copy_failures) & CRITICAL_ITEMS)
    if critical_failed:
        raise RuntimeError(
            "Critical backup items failed to stage: " + ", ".join(critical_failed)
            + " — refusing to upload an incomplete recovery point")
    if copy_failures:
        log(f"  WARNING: non-critical items failed to stage: {', '.join(sorted(set(copy_failures)))}")

    # Step 4: Manifest
    log("--- Creating manifest ---")
    manifest = {
        "backup_date": datetime.datetime.now().isoformat(),
        "hostname": socket.gethostname(),
        "hermes_home": str(hermes_home),
        "items_collected": collected_count,
        "backup_files": BACKUP_ITEMS,
        "profiles": [p.name for p in profiles_src.iterdir()] if profiles_src.exists() else [],
        "notes": "Restore: download the ZIP, run restore-hermes-backup.py --backup <zip> --hermes-home <target>",
    }
    with open(account_dir / "backup-manifest.json", "w") as f:
        json.dump(manifest, f, indent=2)
    log("  + backup-manifest.json")

    # Step 5: ZIP
    log("--- Creating archive ---")
    if backup_path.exists():
        backup_path.unlink()
    file_count = 0
    zip_failures = []
    with zipfile.ZipFile(backup_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(account_dir.rglob("*")):
            if path.is_dir():
                continue
            rel = path.relative_to(account_dir)
            if any(part in ("tmp", "backup-account", "state-snapshots", "node_modules", ".git") for part in rel.parts):
                continue
            arcname = rel
            try:
                zf.write(path, arcname)
                file_count += 1
            except Exception as e:
                zip_failures.append(str(arcname))
                log(f"  ! {arcname} ({e})")
    if zip_failures:
        raise RuntimeError(f"{len(zip_failures)} file(s) failed to enter the archive: {zip_failures[:5]}")
    with zipfile.ZipFile(backup_path) as zf_check:
        bad_member = zf_check.testzip()
        names = set(zf_check.namelist())
    if bad_member:
        raise RuntimeError(f"Archive integrity check failed at member {bad_member}")
    # Coverage gate: the two dotfiles were silently dropped for months; never again.
    for required in (".env", "config.yaml", "state.db", "profiles", "skills", "memories", "cron"):
        if not any(n == required or n.startswith(required + "/") for n in names):
            raise RuntimeError(f"Archive is missing required member: {required}")
    log(f"  Created {backup_name} with {file_count} files ({backup_path.stat().st_size / 1024 / 1024:.1f} MB), integrity + coverage OK")

    # Step 6: Encrypt + upload
    if not BACKUP_KEY:
        raise RuntimeError("BACKUP_ENCRYPTION_KEY not set — refusing to upload credentials in plaintext")
    log("--- Encrypting backup (AES-256, rclone crypt) ---")
    ENC_REMOTE = "sabiniano_gdrive_crypt"
    enc_remote = f"{ENC_REMOTE}:{backup_name}.enc"
    # ponytail: 2 attempts / 60s backoff — 2AM runs die on transient Wi-Fi/IPv6 drops otherwise
    uploaded = False
    for attempt in range(1, 3):
        try:
            # ponytail: stall guard — a hung socket must fail the attempt, not eat the job's
            # whole budget (2026-10-10: one 3600s hang = job timeout). 2 attempts x 3300s fit
            # the 7200s script timeout (cron.script_timeout_seconds); 3x1100s died on ~270KB/s
            # 2AM uplinks (2026-10-13).
            run(["rclone", "copyto", "--bind", "0.0.0.0", "--contimeout", "30s", "--timeout", "300s",
                 "--ignore-checksum", "--size-only", str(backup_path), enc_remote], timeout=3300)
            uploaded = True
            break
        except RuntimeError as e:
            log(f"  Upload attempt {attempt}/2 failed: {e}")
            if attempt < 2:
                time.sleep(60)
    if not uploaded:
        raise RuntimeError("Upload failed after 2 attempts — keeping local zip at " + str(backup_path))
    # Read-back witness: remote size must match the encrypted local object. The provider
    # does not expose a reliable checksum here, so size is the minimum useful proof.
    remote_info = run(["rclone", "size", "--json", enc_remote], timeout=180)
    expected = backup_path.stat().st_size
    try:
        remote_size = int(json.loads(remote_info.stdout).get("bytes", -1))
    except (ValueError, TypeError, json.JSONDecodeError):
        remote_size = -1
    if remote_size != expected:
        raise RuntimeError(
            f"Remote backup size mismatch for {backup_name}.enc: "
            f"expected {expected}, got {remote_size}")
    log(f"  Uploaded encrypted and size-verified: {backup_name}.enc")

    # Step 7b: escrow the crypt credentials beside the backups. Without these the
    # encrypted archive is unreadable if this machine dies. They live in the PLAINTEXT
    # remote (outside the crypt), so anyone with Drive access can decrypt — that is the
    # tradeoff the owner chose to make recovery possible without a second device.
    log("--- Escrowing crypt credentials ---")
    escrow_remote = "sabiniano_gdrive:Hermes Backup Keys"
    escrow_failures = []
    for local_path, escrow_name in ((BACKUP_KEY_PATH, "backup.key"), (RCLONE_CONFIG, "rclone.conf")):
        if not local_path.exists():
            escrow_failures.append(escrow_name + " (missing)")
            continue
        proc = run(["rclone", "copyto", "--ignore-checksum", str(local_path),
                    f"{escrow_remote}/{escrow_name}"], check=False, timeout=300)
        if proc.returncode == 0:
            log(f"  + escrowed {escrow_name}")
        else:
            escrow_failures.append(escrow_name)
            log(f"  ! escrow failed for {escrow_name}: {proc.stderr.strip()[:200]}")
    if escrow_failures:
        raise RuntimeError("Key escrow failed (recovery incomplete): " + ", ".join(escrow_failures))

    # Step 7: Cleanup (retention runs only now that the new archive is verified)
    log("--- Cleanup ---")
    for remote_path, old_name in pending_deletes:
        log(f"  Retention: deleting old backup {old_name}")
        # --drive-use-trash=false: trashed files still count against the 15 GiB quota
        proc = run(["rclone", "deletefile", "--drive-use-trash=false", remote_path], check=False)
        if proc.returncode == 0:
            old_deleted += 1
        else:
            log(f"  ! retention delete failed for {old_name}")
    shutil.rmtree(account_dir, ignore_errors=True)
    try:
        backup_path.unlink()
        log("  Removed local staging zip")
    except Exception:
        pass

    log("=" * 60)
    log(f"BACKUP COMPLETE — {collected_count} items, {file_count} files")
    log(f"Retention: keep {keep} previous + new; deleted {old_deleted} old")
    log(f"Remote (encrypted): {ENC_REMOTE}:{backup_name}.enc")
    log("=" * 60)

if __name__ == "__main__":
    main()
