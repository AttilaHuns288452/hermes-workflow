---
name: hermes-backup-workflow
description: "Hermes backup, restore, credential sync, Google Drive/rclone, migrate to a new machine, plug-and-play recovery."
---

# Hermes Backup & Restore Workflow

## Overview

The legacy Windows examples below are retained only as historical compatibility notes. The live
install is Linux: home `~/.hermes`, script `~/.hermes/scripts/run-hermes-backup.py`, and encrypted
rclone remote `sabiniano_gdrive_crypt:`. A daily 2AM cron job backs everything up to Google Drive.

Three scripts handle the full lifecycle:

| Script | Purpose | Location |
|--------|---------|----------|
| `run-hermes-backup.py` | Daily backup ZIP → Google Drive | `<HERMES_HOME>/scripts/` |
| `restore-hermes-backup.py` | Download + restore from backup | `<HERMES_HOME>/scripts/` |
| `sync-hermes-credentials.py` | Sync route-scoped .env variables into profile homes | `<HERMES_HOME>/scripts/` |

**Canonical scripts** are also in the `hermes-workflow` GitHub repo:
`https://github.com/AttilaHuns288452/hermes-workflow/scripts/*.py`

---

## Architecture

```
~/.hermes/          ← live Hermes home on Linux
├── config.yaml                ← Root routing and MCP registry
├── .env                       ← root credentials; profiles have route-scoped env files
├── auth.json                  ← OAuth tokens
├── state.db                   ← Session DB
├── scripts/                   ← Backup/restore/sync scripts
│   ├── run-hermes-backup.py
│   ├── restore-hermes-backup.py
│   └── sync-hermes-credentials.py
├── profiles/                  ← all active profile homes with role-scoped MCP/skills
└── skills/, plugins/, tools/...
```

### MCP Server Sharing (profile HOMEs)

Profiles do **not** inherit the root MCP roster. A profile with no `mcp_servers:` block has
ZERO MCP tools: `HERMES_HOME=~/.hermes/profiles/<p> hermes mcp list` prints `No MCP servers
configured` while the root looks fully wired. The earlier Windows note that removing
`mcp_servers:` made profiles inherit was wrong for the profile-HOME layout. Give each profile
its own role subset in its own `config.yaml`, and copy every `${KEY}` its server URLs or env
blocks reference into that profile's `.env` (firecrawl's URL expands `${FIRECRAWL_API_KEY}`
from the profile env). Verify from a profile session: call `tool_search` first, then a real
MCP tool, because deferred MCP tools otherwise read as `MCP_MISSING`.

### Credential Sync (route-scoped, not a full copy)

Root `.env` is the canonical source, but a profile is a separate HERMES_HOME and must NOT receive
it wholesale. `sync-hermes-credentials.py` derives the variables each profile's model/MCP config
references, preserves profile-local settings, writes `.env` as `0600`, and never copies `auth.json`.
Run `--dry-run` first after provider changes and back up profile `.env` files before rewriting them.

---

## Legacy Windows Compatibility Notes

The script uses `os.uname()` which is **Unix-only** and will crash on Windows with:
```
AttributeError: module 'os' has no attribute 'uname'
```

**Fix**: Replace with `socket.gethostname()` — works cross-platform. Add `import socket` at the top.

### rclone Upload Timeout

On Windows, rclone uploads of large backups (400+ MB) can exceed the default 120s timeout.
**Fix**: The `run()` function's default timeout was increased from 120s → 300s, and the upload step uses 900s.
Keep an eye on the rclone transfer rate — expect ~5-6 MB/s for Google Drive uploads.

#### Verification Hang (July 16, 2026)

After upload completes, rclone enters a post-upload verification phase that **can hang indefinitely**
on Google Drive — checksum retrieval stalls and `copyto` never exits. The file is fully uploaded
and visible on Drive, but rclone keeps retrying verification until the Python timeout kills it.

**Symptoms in backup log:**
- Upload reaches 100% (e.g. 504.685 MiB / 504.685 MiB) in ~60s
- Then cycles through growing totals (1009 MiB, 1.479 GiB, ...) at 0 B/s
- Script eventually dies with `Command timed out after 600s`

**Fix:** `--ignore-checksum --size-only` skips the hung verification phase entirely.
Upload drops to 28.8s @ 17.8 MiB/s for a 505 MB file. The script now uses these flags
(patched 2026-07-16).

## Linux reality check (2026-10-08, Linux Mint / rclone crypt)

The Windows paths above describe the legacy machine. On Linux: home = `~/.hermes`,
script = `~/.hermes/scripts/run-hermes-backup.py`, remote = `sabiniano_gdrive_crypt:`
(files named `Hermes_Backup_<date>.zip.enc`), retention KEEP=1 (effective 2: one previous
plus the new archive). Pruning runs AFTER the new upload size-verifies, so a failed upload
never leaves zero backups.

**2026-12-02 fixes:** the ZIP step skipped every top-level dotfile, so `.env` and
`.skills_prompt_snapshot.json` were staged but never archived (archives carried no
credentials). The filter is gone and a coverage gate now fails the run if `.env`,
config.yaml, state.db, profiles, skills, memories or cron are missing from the archive.
`mcp-tokens/`, `gateway/`, `gateway-connections.json` and the LightRAG graph + KV stores
(vectors excluded) are in BACKUP_ITEMS; the hot SQLite DBs use `sqlite3.Connection.backup`.
`restore-hermes-backup.py` now lives in `<HERMES_HOME>/scripts/` and works against the crypt
remote (rclone decrypts on read). The crypt key is not inside the archive (circular); it is
escrowed to `sabiniano_gdrive:Hermes Backup Keys` together with `rclone.conf` after every
verified upload. That folder is outside the crypt, so Drive access implies decrypt access:
2FA on the Google account is the control, as the folder's own README says.

**Manual verification can exceed a code-execution cell.** A full archive is >1.2 GB; on a slow
uplink an upload takes 10+ minutes, longer than a 300s `execute_code` cell. Run the script or
an `rclone copyto` as a background terminal job with notify, then verify the remote object
size against the local archive. Never judge success from a partial `lsjson` during upload.

**Drive trash trap (root cause of `storageQuotaExceeded` loops):** `rclone deletefile`
on Google Drive moves the file to TRASH and trashed files still count against quota.
Retention "deletes" therefore never freed space. Fixes:
- always pass `--drive-use-trash=false` on retention deletes (patched in the script)
- selectively purge trashed backups: list with `rclone lsf "<remote>:Hermes Backup" --drive-trashed-only --format p`,
  then `rclone deletefile --drive-trashed-only --drive-use-trash=false "<remote>:Hermes Backup/<name>"`
- `rclone cleanup <remote>:` purges ALL trash (only when evidence shows it is backup churn)

**Verify the invariant** (`created -> uploaded offsite -> remotely verified -> restorable`),
not exit 0: `rclone lsjson <crypt-remote>: --files-only` for size, download through the
crypt remote (transparent decrypt) then `unzip -t` + md5 + check `state.db`, `config.yaml`,
`backup-manifest.json`, `profiles/*/state.db` members exist.

**Local snapshot retention gap:** `hermes backup -q` quick snapshots land in
`~/.hermes/state-snapshots/` at roughly full-db size each and NOTHING prunes them — `-k` and
`updates.backup_keep` cover only full zips, and the pre-update snapshot keeps exactly 1. A daily
snapshot job must prune its own keep-newest-N (7 = one week of rollback points) or the directory
grows ~1.4 GB/day. Pre-update `*.incomplete.zip` salvage archives in `backups/` are kept by
design but are redundant with state-snapshots plus the remote backup, so prune them once a good
remote copy is confirmed.

## Potential Failure Modes

### ZIP Timeout on Large Directories

The Hermes home directory frequently grows to 160K+ files due to:
- `hermes-agent/` — ~123K files (git clone with dependencies, re-cloneable)
- `lsp/` — ~9K files (LSP servers, re-downloadable)
- `profiles/` — ~12K files (critical — backed up)
- Rest — ~14K files (config, state, skills, sessions)

The script's local-ZIP-then-upload approach can **timeout** because Python's `zipfile` + `shutil.copytree` iterates every file sequentially. Results in **971-byte empty ZIPs** left on Google Drive (ZIP header only, no content).

**Detection:** List remote backups and flag any < 1 KB as failed:
```bash
rclone ls "YOUR_RCLONE_REMOTE:Hermes Backup" | awk '$1 < 1000 {print "FAILED: " $2 " (" $1 " bytes)"}'
```

**Workaround / faster alternative — use `rclone sync` directly:**
```bash
# Instead of the script, sync directly to Google Drive (skips ZIP bottleneck)
rclone sync /c/Users/YOUR_USERNAME/AppData/Local/hermes "YOUR_RCLONE_REMOTE:Hermes Backup/$(date +%F)/" \
  --exclude "hermes-agent/**" \
  --exclude "lsp/**" \
  --exclude "**/__pycache__/**" \
  --exclude "**/.git/**" \
  --exclude "**/node_modules/**" \
  --exclude "**/.codegraph/**"
```

### Failed Backup Cleanup

971-byte empty ZIPs accumulate when the script times out mid-ZIP. Clean them up:
```bash
rclone ls "YOUR_RCLONE_REMOTE:Hermes Backup" | \
  awk '$1 < 1000 {print $2}' | \
  while read f; do rclone deletefile "YOUR_RCLONE_REMOTE:Hermes Backup/$f"; done
```

---

## Backup Coverage

The backup ZIP includes:

| Item | Included? | Critical for plug-and-play? |
|------|-----------|---------------------------|
| config.yaml | ✅ | YES — MCP servers, providers, model config |
| .env | ✅ | YES — all API keys |
| auth.json | ✅ | YES — OAuth tokens for Gmail, rclone, etc. |
| profiles/ (all) | ✅ | YES — every active profile home |
| skills/ | ✅ | YES — all skills, decide, references |
| memories/ | ✅ | YES — MEMORY.md, USER.md |
| scripts/ | ✅ | YES — backup/restore/sync scripts |
| plugins/ | ✅ | YES |
| state.db | ✅ | YES — all session history |
| rclone.conf | ✅ | YES — Google Drive access for restore |
| external-skills repo | ✅ | YES — superpowers skills |
| hooks/, cron/ | ✅ | |
| sessions/ | ❌ | 711 MB raw files; state.db already carries the conversation history |
| pairing/, shared/, tools/ | ✅ | |
| kanban.db, channel_directory.json | ✅ | |
| gateway_state.json, SOUL.md | ✅ | |

---

## Workflows

### A. Daily Backup (Cron, 2AM every day)

```bash
# Cron job runs from workdir:
#   <HERMES_HOME>
# It executes:
python scripts/run-hermes-backup.py
```

**Caveat:** The script routinely times out when the Hermes home exceeds ~160K files (state.db alone is 426+ MB). The ZIP-then-upload approach is the bottleneck. See "Potential Failure Modes" below for workarounds and faster alternatives.

The script:
1. Lists existing backups on Google Drive (`YOUR_RCLONE_REMOTE:Hermes Backup`)
2. Stages selected files under `tmp/backup-account`
3. Creates a compressed ZIP from the staging copy
4. Uploads to Google Drive
5. Only after the upload size-verifies, deletes older backups with `--drive-use-trash=false` (keeps one previous + the new archive). Before uploading, the archive must pass `testzip` and a required-member coverage gate.

### B. Manual Backup

```bash
python /path/to/run-hermes-backup.py --name "Custom_Name.zip"
```

### C. Plug-and-Play Restore on a New Machine

```bash
# 1. Install Hermes on the new machine
# 2. Install rclone, configure YOUR_RCLONE_REMOTE remote
# 3. Run restore:
python /path/to/restore-hermes-backup.py

# 4. Sync credentials to profiles:
python /path/to/sync-hermes-credentials.py
```

The restore script:
1. Lists backups from Google Drive
2. Downloads the latest (or specified) ZIP
3. Extracts everything to the requested `--hermes-home` (default `~/.hermes/`); use `--force` when
   merging into an existing Hermes home
4. Validates the archive before extraction; use `--force` when merging into an existing home
5. Rebuilds the install-wide BM25/LightRAG skill indexes after the restored files are available

### D. Cross-Profile Credential Sync

```bash
python /path/to/sync-hermes-credentials.py
```

Run after adding/changing API keys or auth tokens.
Copies only route-referenced root `.env` variables into the profile homes; `auth.json` remains
profile-local.

---

## Real Hermes Home vs Old ~/.hermes

IMPORTANT: There are TWO Hermes directories:

| Directory | Status | Size | Role |
|-----------|--------|------|------|
| `C:\Users\<user>\AppData\Local\hermes` | **ACTIVE** | 400+ MB | Real Hermes installation |
| `C:\Users\<user>\.hermes` | **STALE** | ~24 MB | Old/legacy, NOT used |

The live Linux backup targets `~/.hermes`; Windows `AppData/Local/hermes` references above are
legacy compatibility notes only.

---

## Token Savings with CodeGraph + Graphify

When modifying any of the backup scripts, use CodeGraph MCP + Graphify
probes BEFORE reading files (see `token-saver` skill for full 4-step chain).

**Mini test project:** `~/Documents/Projects/hermes-token-test/` demonstrates
the savings with live benchmarks:

```
Method                  Tokens      Savings vs naive read
─────────────────────────────────────────────────────────
Naive full-corpus read  ~3,733      — (baseline)
Graphify query (BFS)    ~935        4.0×
CodeGraph explore       ~300        ~12×
```

The hermes-workflow repo is now fully indexed:
- CodeGraph: 1,602 files, 109 nodes, 400 edges
- Graphify: 11,501 nodes, 13,727 edges
