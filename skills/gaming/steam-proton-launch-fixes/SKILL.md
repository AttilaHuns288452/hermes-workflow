---
name: steam-proton-launch-fixes
description: Use when a Steam Proton game won't launch or dies fast.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [steam, proton, linux, ntfs, prefix, launch]
    related_skills: [wine-app-crash-fixes, wine-game-modding, linux-anticheat-gaming, linux-gui-automation]
---

# Steam Proton Launch Fixes

## When to Use
- A game on Steam shows "Running" (Play -> Stop) for a few seconds and drops back to Play, and the game exe never appears.
- A Proton traceback appears in Steam's Linux console log at launch, before any game code runs.
- A game is installed in a Steam library on an external/secondary drive.

Not for: anti-cheat launch rejections (`linux-anticheat-gaming`); a game that now reaches its menu or cutscene and dies later (`proton-game-crash-triage`); native crashes inside a Wine builtin at a fixed action (`wine-app-crash-fixes`).

## Procedure

### 1. Read the failure from Steam's own logs first
Logs live in `~/.steam/debian-installation/logs/` (the `debian-installation` dir is Steam's root here; check `/usr/games/steam -h` output paths if the layout differs).

```bash
grep -n "<APPID>\|OSError\|Traceback\|Upgrading prefix" ~/.steam/debian-installation/logs/console-linux.txt | tail -20
```

- `Game Recording - game stopped [gameid=<APPID>]` marks the exit moment; the few lines above it are the actual fault.
- Python tracebacks from `.../common/Proton - Experimental/proton`, `in setup_prefix`, name the exact file Proton failed to create. That is the root cause, not the game.
- Map appid to library path via `~/.steam/debian-installation/steamapps/libraryfolders.vdf` and `<library>/steamapps/appmanifest_<APPID>.acf` (gives `installdir` and where the game lives).
- `gameprocess_log.txt` shows the full launch command line when you need to see which Proton/runtime was used.

### 2. Recognize the external-NTFS prefix failure

```
OSError: [Errno 22] Invalid argument: '../drive_c' -> '.../SteamLibrary/steamapps/compatdata/<APPID>/pfx//dosdevices/c:'
```

Mechanism: `proton`'s `setup_prefix()` creates the Wine drive symlinks (`dosdevices/c:`, `z:`, ...). On an NTFS volume mounted through ntfs-3g (or exFAT via fuse) with Windows name rules, names containing `:` (and `* ? | \ < > "`) are rejected with EINVAL, and `c:` is parsed as an alternate-data-stream reference. So the prefix never gets built and the launch aborts in ~1 second. Every Proton title in that library hits the same wall.

Confirm the drive and the character rule in two commands:

```bash
findmnt -T "<library>" -o FSTYPE,SOURCE,OPTIONS
cd "<library>/steamapps/compatdata/<APPID>/pfx/dosdevices"
ln -s ../drive_c plain_name && echo symlinks-ok; rm -f plain_name
ln -s ../drive_c "c:"        # EINVAL here == the failure
```

Ordinary-named symlinks DO work on that mount; only Windows-invalid names fail. That is why the fix below is a directory symlink, not a remount.

### 3. Fix: host the prefix on the internal ext4 library, symlink it back
Steam keeps passing the external path as `STEAM_COMPAT_DATA_PATH`, but the kernel resolves the symlink to ext4, where `c:` is a legal name. No root, no remount, survives reboots and replug-in.

```bash
EXT="<library>/steamapps/compatdata"
INT="$HOME/.steam/debian-installation/steamapps/compatdata/<APPID>"
mkdir -p "$INT"
mv "$EXT/<APPID>" "$EXT/<APPID>.broken-prefix"   # keep the husk; delete once the game runs
ln -s "$INT" "$EXT/<APPID>"
readlink -f "$EXT/<APPID>"                        # must print the INT path
```

Rejected alternatives, and why:
- Remounting the drive without `windows_names` / with a different streams interface needs root and udisks2 re-applies its defaults on every mount and replug; it also makes Windows-invalid names on a shared NTFS volume.
- Moving the whole game onto the internal disk usually fails on space for modern titles (check `df -h /` first); only the prefix needs to move.
- A launch option `STEAM_COMPAT_DATA_PATH=... %command%` is redundant once the symlink exists, and whether the Steam Linux Runtime entry point honours a user override depends on runtime plumbing — the symlink has no such dependency.

### 4. Verify the launch end to end
Launch through the running Steam client. The binary is `/usr/games/steam` (not in the agent shell's PATH), and the agent tool refuses `nohup`/`setsid` wrappers — start it as a tracked background process.

```bash
DISPLAY=:0 /usr/games/steam -applaunch <APPID>     # terminal background=true
```

Then after ~25-30 s:

```bash
ls "$INT/pfx/dosdevices"                   # want: c: com1..com32 d:: e:: f: f:: s: z:
pgrep -af "proton|wineserver|<GameExe>" | cut -c1-140 | head
tail -8 ~/.steam/debian-installation/logs/console-linux.txt   # 'Adding process <pid> for gameID <APPID>', no new OSError
```

The earliest conclusive proof is the `dosdevices` dir populated with real entries (`pfx/dosdevices` exists only after `setup_prefix` clears the symlink step). Then confirm the game/proton processes are alive and the console log has no fresh traceback. Close the game (`pkill -f <GameExe>`) and hand the Play button back to the user, or leave it up if they asked for it.

## Pitfalls
- `cwd` hazards: renaming the compatdata dir while a shell here is still cd'd inside it makes later `terminal` calls start in a deleted directory; cd out first, or pass paths by variable.
- `ld.so: object '.../gameoverlayrenderer.so' ... wrong ELF class` lines in console-linux.txt are benign 32-bit overlay warnings, not the crash.
- The prefix is a fresh, empty husk when this fails (a few tens of MB), not user data — safe to rename and later remove, but rename first so nothing is lost mid-diagnosis.
- A first-run failure produces "Upgrading prefix from None to 11.0-100" on every click of Play; repeated retries all fail identically — the traceback is deterministic, so read the log instead of asking the user to retry.
- Steam may be running two `steamrt64/steam` processes (client + helper); do not restart the client to apply this fix — the directory symlink is read at launch time.
- Applies per appid to every Proton title in the external NTFS library, not just the one reported.
- Reaching the menu is not the end of the fix: the prefix can build cleanly and the game still die later at a cutscene or zone load (a different failure class, see `proton-game-crash-triage`). Report exactly what was confirmed (prefix built, process alive at the menu) and leave the in-game click to the user.
- The game's own log (for PoE2 `<installdir>/logs/LatestClient.txt`) is the proof it reached the menu; the Steam console log only shows process start/stop.

## Related
- `proton-game-crash-triage` — the game now launches, then crashes, deadlocks or exits in-game.
- `linux-anticheat-gaming` — Proton game blocked by EAC/BattlEye (not this failure).
- `wine-app-crash-fixes` — crashes inside a Wine builtin at a fixed action.
- `wine-game-modding` — modded Windows games under Wine.
