#!/usr/bin/env python3
"""Sync route-scoped root credentials into isolated Hermes profile homes."""

import argparse
import os
import re
from pathlib import Path

HERMES_HOME = Path(os.environ.get(
    "HERMES_HOME",
    str(Path.home().parent / Path.home().name / "AppData/Local/hermes" if os.name == "nt" else Path.home() / ".hermes")
))
_ENV_ASSIGNMENT = re.compile(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)=")
_ENV_REFERENCE = re.compile(r"\$\{([A-Z][A-Z0-9_]*)\}")
_ENV_KEY_FIELD = re.compile(r"\b(?:key_env|env_var):\s*([A-Z][A-Z0-9_]*)\b")


def log(msg):
    print(f"[SYNC] {msg}")


def _env_name(line: str) -> str | None:
    match = _ENV_ASSIGNMENT.match(line)
    return match.group(1) if match else None


def _configured_env_names(config_file: Path) -> set[str]:
    text = config_file.read_text(encoding="utf-8", errors="replace")
    names = set(_ENV_REFERENCE.findall(text))
    names.update(_ENV_KEY_FIELD.findall(text))
    return names


def _env_lines(path: Path) -> list[str]:
    if not path.exists():
        return []
    return path.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)


def _env_records(lines: list[str]) -> dict[str, str]:
    records = {}
    current = None
    quote = None
    for line in lines:
        name = _env_name(line)
        if name:
            current = name
            records[name] = line
            value = line.split("=", 1)[1]
            for marker in ('"', "'"):
                if value.count(marker) % 2:
                    quote = marker
                    break
            else:
                quote = None
        elif current and quote:
            records[current] += line
            if line.count(quote) % 2:
                quote = None
        else:
            current = None
    return records


def _merge_profile_env(root_lines: list[str], profile_file: Path, needed: set[str]) -> list[str]:
    profile_lines = _env_lines(profile_file)
    root_records = _env_records(root_lines)
    profile_records = _env_records(profile_lines)
    # Profile values win. Append only missing route-required root variables.
    selected = [root_records[name] for name in needed if name in root_records and name not in profile_records]
    if selected and profile_lines and not profile_lines[-1].endswith("\n"):
        profile_lines[-1] += "\n"
    return profile_lines + selected


def sync_credentials(*, dry_run: bool = False) -> bool:
    """Copy only config-referenced root .env variables into each profile."""
    profiles_dir = HERMES_HOME / "profiles"
    root_env = HERMES_HOME / ".env"
    if not profiles_dir.exists():
        log("No profiles directory found.")
        return False
    if not root_env.exists():
        log(f"WARNING: Root .env not found at {root_env}")
        return False
    root_lines = _env_lines(root_env)
    errors = 0
    for profile_dir in sorted(profiles_dir.iterdir()):
        if not profile_dir.is_dir() or profile_dir.name.startswith("."):
            continue
        config_file = profile_dir / "config.yaml"
        needed = _configured_env_names(config_file) if config_file.exists() else set()
        target = profile_dir / ".env"
        merged = _merge_profile_env(root_lines, target, needed)
        if merged and not merged[-1].endswith("\n"):
            merged[-1] += "\n"
        names = [_env_name(line) for line in merged if _env_name(line)]
        log(f"{('would sync' if dry_run else 'syncing')} {profile_dir.name}: {names}")
        if dry_run:
            continue
        try:
            target.touch(mode=0o600, exist_ok=True)
            target.chmod(0o600)
            target.write_text("".join(merged), encoding="utf-8")
        except (PermissionError, OSError) as exc:
            log(f"  ✗ {profile_dir.name}/.env ({exc})")
            errors += 1
    log("Route-scoped .env sync complete." if errors == 0 else f"Completed with {errors} error(s).")
    return errors == 0


def check_profile_mcp_rosters():
    """Report profile-local MCP rosters; isolated profiles do not inherit root MCP."""
    profiles_dir = HERMES_HOME / "profiles"
    if not profiles_dir.exists():
        return
    for profile_dir in sorted(profiles_dir.iterdir()):
        if not profile_dir.is_dir() or profile_dir.name.startswith("."):
            continue
        config_file = profile_dir / "config.yaml"
        if config_file.exists() and "mcp_servers:" in config_file.read_text(encoding="utf-8"):
            log(f"  ✓ profiles/{profile_dir.name}/config.yaml has a profile-local MCP roster")
    log("MCP servers: profile-local rosters are intentional; verify each profile with `hermes mcp list`.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="show route-scoped variable names without writing")
    args = parser.parse_args()
    print("=" * 60)
    print("Hermes Credential Sync")
    print("=" * 60)
    log(f"Hermes home: {HERMES_HOME}")
    log("--- Route-scoped .env sync ---")
    if not sync_credentials(dry_run=args.dry_run):
        raise SystemExit(1)
    log("--- Profile MCP roster check ---")
    check_profile_mcp_rosters()
    log("auth.json is profile-local and is not copied by this script.")
    print("=" * 60)
    print("Done. Profile credentials remain route-scoped.")
    print("=" * 60)


if __name__ == "__main__":
    main()
