---
name: renpy-mod-installation
description: Use when installing or layering Ren'Py mods and submods.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [renpy, ddlc, mods, submods, installation, linux]
    related_skills: [renpy-vn-crash-fixes, wine-game-modding]
---

# Ren'Py Mod Installation and Layering

## When to Use
- The user hands you mod/submod archives and says "set this up" (DDLC, Monika After Story, and any Ren'Py-based mod family).
- Layering a bulk submod pack (dozens to hundreds of zips) onto an existing mod install.
- A merge "succeeded" but the game ignores the mod, or refuses to boot after layering.

Not for: diagnosing a crash in an already-working install — that is `renpy-vn-crash-fixes` (it also carries the boot-quarantine loop used at step 7 here).

## Core Principle

**A mod zip is usually an OVERLAY, not a game.** Most release archives contain only `game/` plus assets, because they expect a matching stock base to already be installed. Layering an overlay onto nothing produces a directory with no engine and no base assets, and it will not launch. Establish what you actually have before writing anything.

```bash
unzip -Z1 archive.zip | awk -F/ '{print $1}' | sort -u
unzip -Z1 archive.zip | grep -cE '^(lib/|renpy/)'    # 0 => overlay, needs a base
```

A base install has `lib/<platform>/`, `renpy/`, and a launcher (`<Name>.sh` / `.exe`). An overlay has none of those.

## Procedure

### 1. Inventory every archive before touching the disk
Classify each zip: full game, mod overlay, submod frontend, bulk submod pack, or pure asset pack. Read the pack's own `README` for its intended merge target — it frequently contradicts intuition (a "submod" whose README says *merge into the game root, not into `Submods/`* is common and getting it wrong means it silently never loads).

```bash
for z in *.zip; do echo "== $z"; unzip -Z1 "$z" | head -5; done
```

### 2. Obtain the stock base at the exact version the mod targets
Do not build a base by stripping another mod install. Fetch the official free release.

itch.io flow (official Team Salvato distribution, no account needed):

```bash
# 1. grab the page + its CSRF token and session cookie
curl -s -c cj.txt -A 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36' \
  https://teamsalvato.itch.io/ddlc -o page.html
CSRF=$(grep -oP 'csrf_token" value="\K[^"]+' page.html | head -1)

# 2. POST for a short-lived download page (the URL is signed and expires)
curl -s -c cj.txt -b cj.txt -A 'Mozilla/5.0' -X POST \
  https://teamsalvato.itch.io/ddlc/download_url

# 3. the page lists uploads as data-upload_id="<n>" with their platform names;
#    exchange the right id for a signed CDN url
curl -s -c cj.txt -b cj.txt -A 'Mozilla/5.0' -H 'X-Requested-With: XMLHttpRequest' \
  --data-urlencode "csrf_token=$CSRF" \
  'https://teamsalvato.itch.io/ddlc/file/<UPLOAD_ID>?source=game_download'
```

The response is JSON `{"url": ...}`; follow it immediately, the signature is short-lived. Match the upload id to the platform label (`DDLC (Windows)` contains the `linux-x86_64` libs too; there is no separate Linux build).

### 3. Layer in dependency order, merging at the layer's own root
Base game first, then the full mod overlay, then submod frontends, then bulk packs. Never re-extract a lower layer over a higher one.

```bash
rsync -a <base>/ <install>/            # 1 base
unzip -q -o <mod-overlay>.zip -d <install>/   # 2 mod (overlay paths are already game-relative)
rsync -a <frontend-extract>/ <install>/       # 3 submod frontend, merged at game root
```

Use `rsync -a` (additive) rather than `cp -r` or a second `unzip -o` of the whole tree when merging packs whose paths overlap.

### 4. Classify bulk-pack layouts programmatically, never by hand
A compilation of 200+ mod zips uses every layout convention at once. Write one classifier that inspects each archive's entry names and routes it:

| Shape | Route to |
|---|---|
| `game/...` at top | merge *contents* into `<install>/game/` |
| `Submods/...` | `<install>/game/Submods/` |
| `characters/...` | `<install>/characters/` |
| `mod_assets/...` | `<install>/game/mod_assets/` |
| one dir holding `*.rpy` | `<install>/game/Submods/<dirname>/` |
| loose `*.rpy` at root | `<install>/game/Submods/<zip-stem>/` |
| nested `game.zip` / `characters.zip` | unpack one level, then re-classify |
| bare `*.png` asset pack | route by filename prefix (see step 5) |

Descend recursively — packs nest archives two levels deep and also wrap a whole tree in a redundant outer folder. A dir that contains any `.zip` or any `.rpy` anywhere below it is worth entering.

### 5. Asset packs are ADDITIVE ONLY
Sprite/clothing/room packs drop files named like stock assets (`spaceroom.png`, `table-def.png`, `body-def-0.png`) straight into `mod_assets`. **An unconditional copy silently repaints the base mod** and the user sees a different game than they installed, with no error to explain it.

Copy only when the destination does not exist; stash the colliding file under `OPTIONAL-RESKINS/<pack>/<relative path>` so the pack stays available as an opt-in. Report how many files were stashed.

Asset packs also route by **filename prefix**, not by their folder name — a pack called "Stars Blanket" is really `blanket_sleeping_day.png` etc. Inspect the base install's `mod_assets/` subdirs (`monika/a` accessories, `monika/b` body, `monika/f` face, `monika/h` hair, `monika/t` table, `location/spaceroom` rooms, `thumbs`) and map prefix to dir from what is already there.

### 5b. Backend-backed submods: check the release's supported platforms first
Some submods are a thin frontend for a separate backend, and the vendor ships that backend as Windows `.exe` files (`*_starter.exe`, `create_account.exe`) driven by `os.startfile` + `taskkill /f /im`. Those cannot run on Linux, and no amount of Wine tuning changes that.

Before installing, check whether the same engine exists as a package and run it natively instead — then the submod just needs its server pointed at your own instance (most frontends expose a built-in "local server" provider entry, often id 0). Confirm version parity between the native engine and the wrapper's env template. Wiring, keys and verification belong to `llm-provider-wiring` (its "Multi-tier apps" and "Verifying an auth-gated app" sections).

### 6. Remove path duplication the pack itself introduces
Ren'Py registers labels by absolute source path, so two paths holding one script breaks the boot (`Name ... is defined twice`). Three sources, all seen in real packs:

- **Case-duplicate dirs** (`game/submods/` beside `game/Submods/`) — distinct on Linux, same file loaded twice. Merge unique files upward, delete the lowercase copy.
- **Symlinks inside the game tree** — `ln -s target link` next to `target` loads both. Never link to satisfy a hardcoded folder path; **rename or copy instead**. Renaming is correct when the directory name *is* the path the script requests.
- **A pack re-extracted over an already-merged tree** doubles every file it owns.

Check for orphans too: a `.rpyc` with no sibling `.rpy` still loads and can reference removed assets.

```bash
cd game/Submods && for f in *.rpyc; do [ -f "${f%.rpyc}.rpy" ] || echo "ORPHAN: $f"; done
```

### 6b. `characters/*.gift` is an unopened-inventory queue, not an asset folder

A gift file dropped in `characters/` (the DDLC convention for "given to Monika") becomes a **pending delivery**. MAS plays each one as its own dialogue with reaction lines, at startup, one per launch — so a bulk compilation that ships 80+ clothing/accessory `.gift` files leaves the user clicking through a gift queue every single time they open the game.

Symptom as the user describes it: *"it keeps listing gifts and I need to click a lot"* — and the dialogue is a connector line (`mas_reaction_gift_connector1`-style, "something else you wanted to give me?") rather than a greeting.

Diagnose by counting one directory, not by reading a log line:

```bash
ls characters/*.gift | wc -l       # the real click count
```

A single `mas_reaction_gift_*` line in a log is **not** evidence there is only one item — that names the last reaction played, not the size of the queue. Fix by moving the whole set out of the inventory into a parked dir the user can copy back selectively:

```bash
mkdir -p GIFTS-PARKED && mv characters/*.gift GIFTS-PARKED/
```

Tell the user to copy back a few at a time, and why: each restored file is another unopened gift she will want to show them.

### 6c. Windows-only helper modules inside a Linux install

Bundled Python helper modules are often written against `ctypes.windll` only (a file-picker using `comdlg32.GetOpenFileNameW` is the common one). On Linux the call raises `AttributeError: module 'ctypes' has no attribute 'windll'` and the feature dies with no useful message to the player.

Grep the pack for Windows-only APIs before blaming the backend:

```bash
grep -rn 'windll\|comdlg32\|win32api\|msvcrt' game/python-packages/ | head
```

Fix by adding a POSIX branch at the top of the entry function, returning the same "nothing selected" sentinel (`""`) when no dialog tool exists, so the caller degrades instead of crashing:

```python
if sys.platform != "win32":
    return _select_file_posix(title, file_types)   # zenity, then kdialog
```

`zenity` and `kdialog` are the drop-in dialog providers; prefer `zenity`, fall back to `kdialog`, return `""` if neither is installed. Check that the module already imports `sys` — a bundled file may not, and the new branch will `NameError` at the exact moment the feature is used. Exercise the patched function with the dialog call stubbed (`subprocess.check_output = lambda *a, **k: b"/tmp/x.png"`) so the test proves your branch, not a blocking GUI.

Keep a `.bak` of the original: a submod update overwrites these helpers.

### 6d. Python 2 compatibility in bundled runtime shims

Ren'Py 6.99 executes game Python as Python 2. A module name that looks like an ordinary string literal can still be compiled as `unicode` by the game's source encoding, and Python 2's `types.ModuleType` rejects it. When creating a synthetic compatibility module, pass an explicit byte string (`str("module_name")`) and compile before boot-testing; do not infer compatibility from a Python 3 host check.

Use a temporary `config.start_callbacks` probe for process-backed helpers: launch the helper, record its running state after a short delay, stop it, assert it is gone, log one structured result, then call `renpy.quit()`. Delete both the probe `.rpy` and generated `.rpyc` after the test so the diagnostic cannot become a permanent startup action.

### 6e. Label collisions and case-sensitive asset references

Before calling a large stack clean, scan every added `.rpy` for labels matching MAS-core or another installed pack. On Linux, both label redefinition and case-only asset mismatches are common because the filesystem is case-sensitive. Treat the shipped filename and the exact `label` declaration as authoritative: rename a colliding third-party label with a pack-specific prefix only when its callers are updated, and correct path casing rather than adding duplicate files.

### 6f. False-failure loops in a backend-backed submod

A submod reporting "sometimes it errors" while its own log shows a completed
reply is a client state bug, not a backend bug. Grep one failure in context:

```bash
ln=$(grep -n 'returned operation_failed' log/submod_log.log | tail -1 | cut -d: -f1)
sed -n "$((ln-25)),$((ln+2))p" log/submod_log.log
```

If `..._complete` / `..._loop_finished` / a quality-pass line all precede the
failure code, the model answered and the frontend decided otherwise. The usual
cause is an aggregate health check over a task list that is never pruned, so one
bad turn permanently poisons the rest. Fix it at the single dispatch entry point
all request paths funnel through, not at each caller. Full mechanism and the
verified MAICA call sites: `references/mas-state-unlocking.md`.

### 7. Verify by the mod framework's own registry, then boot-test
Do not call it installed because the files are present. The mod framework (MAS and similar) writes its registry on every boot:

```bash
grep -A60 'INSTALLED SUBMODS:' <install>/log/submod_log.log | head -60   # authoritative list
```

A named entry there per pack (with version) is proof of registration. Then boot once for compile errors, and run the quarantine loop for stacks: `renpy-vn-crash-fixes` step 7 / `scripts/quarantine_renpy_submods.py`.

Second proof the stack is live: `~/.renpy/<GameName>/persistent` **grows across runs** as submods write their state. A static size means nothing is running.

### 9. Unlocking a gated feature the user cannot reach

A submod can be perfectly installed and still expose nothing, because its entry
topic is gated. Before telling the user it is "working", trace the gate chain in
the submod's own source and check the live value.

Read the gate from the event registration, not from the README:

```bash
grep -n 'aff_range\|conditional=\|unlocked=' game/Submods/<Mod>/*.rpy | head
```

`aff_range=(mas_aff.NORMAL, None)` means a numeric affection floor (`NORMAL` =
30; the common ladder is `NORMAL=30`, `HAPPY=100`, `AFFECTIONATE=400`). A fresh
or neglected save commonly sits **below** it — even negative — and no amount of
reinstalling moves it.

Force the state with a **setup shim**, not by editing the save and not by
driving the GUI: one `init 999 python:` file in `game/Submods/` that appends an
idempotent function to `config.start_callbacks`. Guard every mutation on the
current value so it no-ops once satisfied, and log each change through the
framework's own logger so verification is a grep.

Pitfalls specific to this step:
- When the framework validates derived state on startup, unlocking the event is
  not enough — set the **evidence** key it derives from (for MAS:
  `persistent._seen_ever[label]`) as well, or the next boot reverts your unlock.
  `corrected=0` in the framework's state-check line is the success signal.
- `_set_aff`-style setters are often developer-gated no-ops in shipped builds;
  prefer the additive mutator (`_grant_aff(amount, bypass, reason)`).
- **But a mutator alone is still reverted when a numeric value is checksummed
  against a backup.** MAS keeps a rolling backup list beside affection and
  `_has_mismatch()` calls `_restore_backup()` on load, so a write that disagrees
  with the last backup is discarded and the *old* value wins — visible as
  `MISMATCHES | 16` then `RESTORED | <old value>` in `log/aff_log.log`. Set the
  value, then `_remove_backups()`, then `_make_backup(force=True)` in the same
  pass, and require `LOAD COMPLETE | <new value>` with no `RESTORED` line.
  Silence on the write path is never proof it stuck: confirm it survives a
  **second** launch.
- Verify by reading the framework log, not by screenshots of the game window.
- **If the gate is in code, read the compiled script — do not set
  plausible-sounding flags.** `game/*.rpyc` is `zlib` after a short header, so
  `python3 -c "import zlib,sys; d=open(f,'rb').read(); print(zlib.decompressobj()
  .decompress(d[d.find(b'\x78\xda'):]))"` yields readable source.
  Then grep the *conditions*, not just the assignments. An unlock can hinge on a
  value you would never guess (MAS/Purist's route skip keys off
  `persistent.playername == "<konami code>" AND persistent.monika_unlock is
  False` — writing `skipped = True`, or setting the unlock flag true, both do
  nothing).
- **Distinguish a teaser from the real route by bytecode size.** After an unlock
  fires, if the payoff is one short scene that dumps you back to the menu, the
  label was an interlude: compare file sizes before promising a route
  (`MonikaInterludes.rpyc` 42 KB vs `monikaRoute-fixed.rpyc` 925 KB / 2540
  dialogue lines). Tell the user which one they got.
- **Config callbacks run before the chapter router reads its flags**, and
  redeclaring `label start` collides with the game's own — it does not redirect,
  it just leaves you at the main menu (`label start` only runs on New Game
  anyway). Use `config.start_callbacks` to mutate state, then let the game's own
  branch decide.
- Concrete MAS API names, the affection encode format, and the verification
  greps: `references/mas-state-unlocking.md`.

### 10. Leave a launcher and a README where they are findable
Ship a `play.sh` in the install root (set the discrete-GPU vars when the box has a hybrid GPU) plus a desktop entry, and a README that states every layer and its source, what was quarantined and why, and how to reach the backend/config. This user wants the artifact in the install root **and** copied to `~/Downloads`, with the README pointing at it.

## Pitfalls
- **Never verify game state from a screenshot.** A grabbed frame from an
  overlapping, minimised, or **1x1** game window, passed to a vision model, will
  report menu entries and dialogue that do not exist. Two checks before trusting
  any capture: `xdotool getwindowgeometry` (a `1x1` geometry means the window
  never really opened this launch — relaunch, do not keep clicking), and
  `xdotool getactivewindow getwindowname` (a browser or the agent's own window
  is happy to be the "focused" window and will swallow every click and keystroke
  sent at the wrong id). Click coordinates need the window origin added. The
  framework's own log (`log/submod_log.log`) states registration, state checks
  and the endpoint in use. Read that; use the GUI only for what only the GUI can
  show.
- **A killed game leaves a single-instance lock behind.** Relaunching then dies
  instantly with `singleton.SingleInstanceException: Another instance is already
  running` and the message names the lock path (under the scratch/TMPDIR dir).
  Delete that file after a `kill -9`, before the next launch — it is a stale
  lock, not a second process.
- **Read the content, not the styling, before claiming a state change worked.**
  A modded UI reuses its character-specific chrome everywhere: Monika's pink
  dialogue box can render over the ordinary chapter-0 narration, so "pink box
  plus Monika's name" is not evidence of her route. Read the dialogue text and
  the player name, and cross-check a framework log line, before saying a route
  or unlock is active. Same failure shape with counts: one `mas_reaction_gift_*`
  log entry described *one played reaction*, not the size of a pending queue —
  the queue lived in `characters/*.gift`, one directory listing away. When the
  user reports a symptom you already dismissed, distrust the surface signal you
  used and go count the actual source of truth.
- **Never report "boots clean" from the absence of `traceback.txt` alone.** Background-thread exceptions (mod updaters, network pollers) go to stdout only and leave the game running. Capture stdout and grep it: `./play.sh > /tmp/run.log 2>&1` then `grep -cE 'Exception in thread|Traceback' /tmp/run.log`. Reporting clean on a file check that cannot see the failure erodes the user's trust in every later claim.
- **A mod's folder name is often a hardcoded path.** When a pack hardcodes `Submods/<Name>/...` and you installed it under a longer zip-derived name, symlinking looks right and breaks the boot (dual path). Rename the directory to what the script asks for.
- **Stale `.rpyc` beats a deleted `.rpy`.** Ren'Py prefers compiled bytecode when the source is gone, so removing a broken mod's `.rpy` alone keeps resurrecting it. Move the `.rpyc` too, or delete it after editing a `.rpy` so the change actually compiles.
- **Merging over an existing tree needs a baseline.** Running the same merge script twice makes every asset look like a collision, so "N reskins stashed" becomes meaningless. Rebuild the tree from a clean base before a final authoritative run, and quote the numbers from that run only.
- **Submods built for a different mod version fail as a wave, not a single bug.** Hardcoded statements the engine no longer parses, duplicate ids, missing assets — expect to quarantine a meaningful percentage of any large compilation and say so up front rather than promising the whole pack works.
- **Drop-in game zips are launchable only from the correct cwd.** Launch with an absolute `cd` into the install dir (a wrapper script), never from an inherited shell cwd.

## Related files
- `references/mas-state-unlocking.md` — MAS state API (`_grant_aff`,
  `mas_unlockEVL`, `_seen_ever`), the setup-shim pattern, encoded affection, and
  the log greps that prove a gated feature unlocked.
- `renpy-vn-crash-fixes` — runtime/compile crash triage, `errors.txt` vs `traceback.txt`, and `scripts/quarantine_renpy_submods.py`.
- `llm-provider-wiring` — wiring a backend-backed submod to your own model tiers, keys, and auth.
