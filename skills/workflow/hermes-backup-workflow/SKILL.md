---
name: hermes-backup-workflow
description: "Hermes backup, restore, credential sync, Google Drive/rclone, migrate to a new machine, plug-and-play recovery."
---

# Hermes Backup & Restore Workflow

## Overview

The live Linux install uses `~/.hermes`, `~/.hermes/scripts/run-hermes-backup.py`, and the
encrypted `sabiniano_gdrive_crypt:` rclone remote. A daily 02:00 job backs up selected Hermes
state to Google Drive. The scheduler runs inside the gateway, so on a laptop that is off overnight
the job fires on the first boot after 02:00 (measured 30-90 s after boot). Check `last -x` before
diagnosing lateness as a scheduler bug. Windows examples below are compatibility notes only.

| Script | Purpose | Location |
|---|---|---|
| `run-hermes-backup.py` | Stage selected state, create a compressed ZIP, upload and verify | `<HERMES_HOME>/scripts/` |
| `restore-hermes-backup.py` | Download, validate and safely extract a backup | `<HERMES_HOME>/scripts/` |
| `sync-hermes-credentials.py` | Copy only route-required `.env` variables | `<HERMES_HOME>/scripts/` |

## Profile isolation

Each profile is its own `HERMES_HOME`. Profile configs do not inherit the root MCP roster. A
profile without `mcp_servers:` has no MCP tools. Give each profile a role-scoped roster and verify
it from that profile:

```bash
HERMES_HOME="$HOME/.hermes/profiles/qa" hermes mcp list
HERMES_HOME="$HOME/.hermes/profiles/qa" hermes mcp test codegraph
HERMES_HOME="$HOME/.hermes/profiles/local" hermes mcp list  # intentionally empty
```

MCP tools are deferred in profile sessions: search with `tool_search`, call a safe read-only tool,
and verify the returned payload. A registry row alone proves configuration, not capability.

## Route-scoped credentials

The root `.env` is a source of variables, not a file to copy wholesale. The sync script:

1. Reads `${VAR}`, `env_var:` and `key_env:` references from each profile's config.
2. Preserves profile-local lines and overrides.
3. Appends only missing root variables required by that profile.
4. Handles `export VAR=...` and quoted multiline values.
5. Creates or tightens profile `.env` to mode `0600` before writing.
6. Never copies `auth.json`; profile auth remains profile-local.
7. Returns nonzero if any profile write fails.

Preview first and back up every profile `.env` before the first rewrite:

```bash
python3 scripts/sync-hermes-credentials.py --dry-run
python3 scripts/sync-hermes-credentials.py
```

The offline `local` profile should have an empty `.env` unless its own config explicitly needs a
variable. A profile-specific runtime variable that is never referenced in config cannot be inferred;
keep the backup for recovery.

## Backup coverage and integrity

The writer stages selected files under its temporary backup directory, creates a compressed ZIP,
checks `ZipFile.testzip()` and required members, uploads through the crypt remote, verifies remote
size, and only then prunes old archives. Coverage gates include `.env`, `config.yaml`, `state.db`,
`profiles/`, `skills/`, `memories/`, `cron/`, and `backup-manifest.json`, plus the configured profile,
plugin, gateway, MCP-token, and LightRAG state listed in `BACKUP_ITEMS`.

The crypt key is not inside the archive. The escrow is a single GPG-encrypted bundle
(`escrow.tar.gz.gpg`, AES-256) in the plaintext `Hermes Backup Keys` folder, containing
`backup.key` and `rclone.conf`. The passphrase lives at `~/.hermes/backup-escrow.passphrase`
(mode 600) and is deliberately NOT uploaded, so a Drive-account compromise yields ciphertext plus a
locked bundle rather than the key. The tradeoff moves to the passphrase: losing it makes the archive
unrecoverable, so it must be printed or stored offline before the first encrypted escrow run. The
script generates it on first run and deletes the old plaintext `backup.key`/`rclone.conf` from Drive.

Verify the invariant `created → uploaded offsite → remotely verified → restorable`, not merely exit
0. Check remote size, ZIP integrity, required members, and a scratch restore. Never print credential
values.

## Restore

```bash
python3 scripts/restore-hermes-backup.py --list
python3 scripts/restore-hermes-backup.py --backup <name> --hermes-home <new-home>
# add --force when merging into a non-empty existing home
```

The restore re-locks `.env`, `auth.json`, `backup.key` and every `mcp-tokens/*` to 0600, restores
exec bits on `scripts/*`, and installs the archive's `rclone.conf` into `~/.config/rclone/` when
that path is empty. Without the last step the first scheduled backup after a restore cannot reach
Drive. `REQUIRED` includes `.env`, `auth.json` and `mcp-tokens/`, so a credential-free archive fails
instead of restoring "successfully".

The restore validates CRC, required members, and archive-member containment before extraction. It
does not rebuild indexes. After a restore, rebuild the install-wide discovery indexes:

```bash
python3 ~/.hermes/scripts/lightrag_build_index.py
python3 ~/.hermes/scripts/lightrag_hermes.py index-skills
```

## Legacy Windows notes

The older Windows workflow uses `AppData/Local/hermes`, larger upload timeouts and direct rclone
sync as a fallback. Do not treat those examples as the live Linux path.

## Recovery warning

The escrow bundle removes the key from Drive, but its passphrase is stored on the same host as the
live key. That protects against a Drive-only compromise, not a full-host compromise. For true
separation, keep the printed passphrase off the machine and rotate it if the host is suspected.

## Coverage additions

`projects.db` and `shared-state.db` are snapshotted through `sqlite3.Connection.backup` (HOT_DBS);
`composio_token.json`, `desktop-plugins/` and `plugin-data/` are in `BACKUP_ITEMS`. The coverage gate
derives from `CRITICAL_ITEMS` and only checks items that exist on this host, so a missing optional
directory cannot fail an otherwise-complete archive.
