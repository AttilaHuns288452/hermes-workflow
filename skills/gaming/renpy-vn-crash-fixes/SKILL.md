---
name: renpy-vn-crash-fixes
description: Use when a Ren'Py/DDLC mod crashes mid-play or at load.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [renpy, ddlc, visual-novel, crash, fonts, linux]
    related_skills: [wine-app-crash-fixes, wine-game-modding]
---

# Ren'Py VN Crash Fixes

## When to Use
- A Ren'Py game or mod (DDLC and its mods, any `*.sh`/`renpy.sh` launcher) crashes, and the user says it died "suddenly" mid-play, at a menu, or at load.
- The install has a `traceback.txt` and a `log.txt` beside the launcher.

Not for: native C/C++ crashes with a core dump (`rea:crash-triage`), or Windows games under Wine (`wine-app-crash-fixes`, `wine-game-modding`).

## Procedure

### 1. Read the game's own traceback, not the shell
Each install writes `traceback.txt` + `log.txt` in the game root (next to the `.sh`). The traceback opens with the `While running game code:` frame chain and ends its chain in an `Exception:` line — that line is the diagnosis. `log.txt` is the longer session log: startup timings, renderer init, and the same traceback appended at the bottom.

```bash
ls -la --time-style=long-iso <game>/traceback.txt <game>/log.txt   # newest mtime = the install that crashed
grep -n "Exception:" <game>/traceback.txt                        # the actual fault
```

With several installs on the box, the newest mtime is the one the user just played. Confirm from `log.txt`'s first line before diagnosing.

**`errors.txt` is a different file from `traceback.txt` and you need both.** Ren'Py splits them by phase:

| File | Written when | Shape |
|---|---|---|
| `errors.txt` | script *compile* fails | `I'm sorry, but errors were detected in your script` + one `File "...", line N: <message>` block per broken statement, all of them at once |
| `traceback.txt` | uncaught *runtime* exception | `While running game code:` chain ending in `Exception:` |

`errors.txt` reports every offending file in one pass, so it is the efficient thing to parse when installing many mods — one boot tells you all the compile breakage at once instead of one crash per fix. See step 6 for the boot-quarantine loop built on this.

### 2. Classify before touching anything
- `Exception: Could not find font '<file>'.` → the install/pack is missing an asset. Supply the asset; do not edit scripts.
- `Exception: <mod> archive files not found in /game folder.` → wrong extracted dir depth (the zip nested one level) or a partial extraction. Re-extract into place.
- `ScriptError: Name (...file.rpy, ..., line) is defined twice, at A and B.` → the **same script is loaded from two paths**. Ren'Py registers labels by absolute source path, so two copies of one file (or one dir reachable by two names) double-register every label it holds. Not a mod bug — find and remove the duplicate path. Common causes: a case-duplicate directory (`game/submods/` beside `game/Submods/`, distinct on Linux), a symlink *and* its target both inside the scan tree, or a re-extracted pack dropped over an already-merged one.
- `Exception: duplicate background ID` → two mods registered the same `MASFilterableBackground` id, or one collides with a built-in. Grep the id across all mods and drop one copy; it is a namespace collision, not corruption.
- A Python traceback inside a mod's `.rpy` → real script/mod bug or version mismatch. Leave this skill; bisect or downgrade.

Stacked mod installs fail in **waves**: the first `errors.txt` names 20 files, fixing them reveals 3 more, each wave showing the next layer. Expect several boot-fix cycles rather than one root cause — step 6 automates it.

### 3. Missing fonts are hard crashes, and system fonts cannot save you
`renpy/text/font.py: load_face()` does `renpy.loader.load(fn)`, and only on `IOError` consults pygame's sysfonts, guarded by `if (not renpy.config.developer) or renpy.config.allow_sysfonts`. Shipping builds set `developer = False` and `allow_sysfonts = False` in `renpy/config.py`, so a font present in `/usr/share/fonts` is never consulted — a distro `fc-list` check proves nothing. The only places searched are `renpy.config.search_prefixes` (`""`, `images/`) plus `renpy/common` and `game` (from `renpy/main.py`).

So: confirm what the pack actually shipped.

```bash
unzip -l <mod>.zip | grep -iE '\.(ttf|otf)$'   # did the archive include any font at all?
```

The extracted tree is the same check: `search_files (target='files', pattern='*.ttf')` over the game dir, plus `*.otf`.

Zero hits plus a font exception means the pack relies on a bundled font it never shipped. Do not try to decode `fonts.rpa` to look inside — an RPA-3.0 index is XOR-obfuscated and not worth the fight; the zip listing and `find` answer the question.

### 4. Restore the stock font from a sibling Ren'Py tree
Ren'Py's own default styles, accessibility, director and touch keyboard all request `DejaVuSans.ttf`, and `00library.rpy` maps bold text onto `DejaVuSans-Bold.ttf`. Copy **both** from any working Ren'Py/DDLC install's `renpy/common/` into the broken install's `renpy/common/`:

```bash
cp -v <good-install>/renpy/common/DejaVuSans.ttf      <broken>/renpy/common/
cp -v <good-install>/renpy/common/DejaVuSans-Bold.ttf <broken>/renpy/common/
```

Use Ren'Py's own copy, not `/usr/share/fonts/truetype/dejavu/` — the bundled file is the version the styles were laid out against. Never substitute a decoration/mod font to silence the error.

### 5. Verify the fix actually renders
Move the stale traceback out of the way first, or a leftover file reads as a new crash. Then launch and check all of:

```bash
export DISPLAY=:0                     # agent shells do not set it; xdotool/ffmpeg fail silently without it
mv <game>/traceback.txt /tmp/old_traceback.txt 2>/dev/null
(cd <game> && ./<Game>.sh)           # terminal(background=true)
```

- process alive (`pgrep -f '<game>/lib/linux-x86_64/<Game>'`)
- **no** new `traceback.txt`
- `grep -c "Could not find font" log.txt` → `0`
- window exists: `xdotool search --onlyvisible --name '<title>'`
- it paints readable glyphs, not tofu: raise the window, grab a frame with `ffmpeg -f x11grab` using the geometry from `xdotool getwindowgeometry --shell`, then vision-check the text.

A launch that stays up is not proof; the fault is deferred to the first draw of the affected UI. `scripts/verify_renpy_fix.sh` runs these checks.

### 6. Do not disturb the saves
Saves and `persistent` live in `~/.renpy/<GameName>/`, not in the game dir. A font fix is read-only with respect to them; say so, so the user knows they resume where they were.

### 7. Boot-quarantine loop when many mods are stacked
With dozens of mods installed, do not hand-fix one crash per boot. Automate: boot, parse `errors.txt` for every `game/Submods/<x>` path it names, move those offenders out of the live tree, repeat until a boot produces no error file.

```bash
python3 <skill>/scripts/quarantine_renpy_submods.py --game <game-root> --timeout 60
```

Rules that make the loop actually converge:
- **Delete the error file before every boot.** A leftover `errors.txt` from the previous round is indistinguishable from a fresh failure and the loop runs forever reporting the same offenders.
- Treat a *directory* as one offender when any file inside it is named — pulled `.rpy` files usually need siblings.
- Also move the **orphaned `.rpyc`**. Ren'Py prefers a compiled file when its `.rpy` source is absent, so moving only `.rpy` still loads the old bytecode and the error repeats verbatim.
- Quarantine to a sibling dir inside the game root (`SUBMODS-QUARANTINE/`), never delete. It is the evidence trail and lets the user re-enable a pack after they patch it.
- Keep going after each wave; first-boot error lists are partial because Ren'Py stops walking some init phases.

A one-line boot test that only checks for a traceback file can pass while a background thread is dying — see the Pitfalls entry on thread exceptions.

## Pitfalls
- **A thread exception is invisible to `traceback.txt`.** Mods that spawn a thread at init (updaters, network pollers) log `Exception in thread Thread-N:` to **stdout** and never write `traceback.txt`; the game stays up, so a boot test that only checks for the file reports a clean pass over a live failure. When you claim "boots clean", also capture and scan the process stdout:
  ```bash
  ./<Game>.sh > /tmp/run.log 2>&1   # terminal(background=true)
  grep -cE 'Exception in thread|Traceback' /tmp/run.log
  ```
  Fixing one crash in such a thread often reveals the next, because the exception aborts the thread before later code runs — re-run and read the *new* traceback rather than assuming the fix failed.
- **Patch a mod's bug in the mod, not around it.** When a stacked mod crashes on its own input handling (e.g. catching one exception type while the actual fault raises another), widen the handler or normalise the value at the parse site and delete the now-stale `.rpyc` so Ren'Py recompiles. Editing call sites leaves the sibling paths broken, and the fix is lost when the mod updates — say so.
- **The top of the frame chain is the render path, not the cause.** Decorators (a `modified_gaussian_blur.rpy` blur behind a textbox, shaders) appear twice in the chain and look guilty; the style below them is what requested the font. Judge by the `Exception:` line only.
- The crash is deferred to the first draw of an affected widget, so it presents as a random mid-play death at an unrelated line (a phone message deep into act 2), never at launch. Do not go looking for a story-script bug at that line.
- Never "fix" this class by setting `developer = True` or `allow_sysfonts = True` in `renpy/config.py`: those are global engine flags re-derived at init and they change every font on screen. Supplying the missing asset is the scoped fix.
- The fix lives in the extracted tree; re-extracting or updating the pack wipes it. Tell the user that a reinstall needs the same copy again rather than silently re-zipping a patched build.
- A fresh `traceback.txt` with a *different* `Exception:` is a new bug, not a failed fix — re-diagnose from step 1 instead of assuming the font is still missing.
- Ren'Py errors name frames by `game/<file>.rpy:line`; those lines are compiled from `.rpyc` and often do not match the on-disk `.rpy`. Read them as call-graph hints, not exact source.

## Related files
- `scripts/verify_renpy_fix.sh` — post-launch check (traceback, font errors, window, optional screenshot).
- `scripts/quarantine_renpy_submods.py` — boot-parse-quarantine loop for stacked mods; converges on a clean boot and leaves an evidence trail.
