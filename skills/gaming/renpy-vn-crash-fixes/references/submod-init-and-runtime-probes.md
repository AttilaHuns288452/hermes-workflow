# Submod init order and runtime probes (MAS-era Ren'Py)

Silent defects: the screen draws, the control does nothing, `traceback.txt` stays
clean. Two mechanisms explain most of them, and `lint` plus a throwaway probe
file proves both without a visible window.

## Mechanism 1: engine objects built before their modules exist

Ren'Py runs every `init <priority>` block in numeric order, then by file order
within a priority. MAS and big submods split their engine (sprites, clickzones,
characters) across several priorities, so a submod that constructs those objects
at a low priority sees a half-built store.

Observed on MAS 0.12.20:

| Priority | What exists |
|---|---|
| `-100` | `MASClickZone` (store), core classes |
| `-10` | `mas_interactions` still has no `MASClickZoneManager` |
| `-5` | clickzone classes exist; `mas_sprites.zoom_level` appears within this wave (file-order dependent); `mas_sprites.default_zoom_level` may still be missing |
| `0+` | sprite modules complete |

`MASClickZoneManager.add()` reads `mas_sprites.default_zoom_level`, so building
zones at `-5` raises `AttributeError: 'StoreModule' object has no attribute
'default_zoom_level'`. A vendor compatibility shim such as

```python
try:
    ...
except AttributeError:
    self._zones_enabled = False
```

swallows it: init continues, the screen still renders its static list of zones,
and every click is a no-op for the rest of the session. Nothing reaches
`traceback.txt`.

Fix shape: build lazily on first use and keep the fallback for genuinely old
versions.

```python
def _ensure_zones(self):
    if self._zones_attempted:
        return self._zones_enabled
    self._zones_attempted = True
    try:
        self.cz_manager = mas_interactions.MASClickZoneManager()
        ...
    except AttributeError:
        self._zones_enabled = False
    return self._zones_enabled

def get_hovered_zone(self):
    if not self._ensure_zones() or self.interactable is None:
        return None
    return self.interactable.check_over(*renpy.get_mouse_pos())
```

Moving the construction to `init 100` also works; lazy build survives any later
re-ordering. Call the same `_ensure_zones()` from every other entry point that
reads `cz_manager` / `interactable` (debug toggles, overlay screens).

## Mechanism 2: the store is one shared namespace

Every submod's `python:` block writes into the same store. A submod that keeps a
local named after a stdlib module breaks every other mod that uses it:

```python
python:
    time = range(10)      # Python 2: range() -> list -> RevertableList in the store
...
    now = time.time()     # AttributeError: 'RevertableList' object has no attribute 'time'
```

Symptom: a working feature dies mid-session, exactly when the other submod runs;
the traceback names the victim (`header.rpy ... time.time()`), not the submod
that wrote the value.

- Rename the offending local (`mc_times`) and its uses.
- Repair already-poisoned sessions and saves with a startup + after-load guard:

```python
init 999 python:
    import time as _time_module
    def _restore_time_module():
        if not hasattr(store.time, "time"):
            store.time = _time_module
    _restore_time_module()
    config.after_load_callbacks.append(_restore_time_module)
```

Audit the stack for the general shape before blaming the victim: grep the submod
tree for bare assignments to stdlib names (`time`, `random`, `math`, `os`,
`json`, `copy`).

## Probe a silent defect through lint (no window)

`./<Game>.sh . lint` executes the game's init code (log shows "Running init code
took N s"), so an init-order bug reproduces and re-tests in seconds.
`renpy.log()` output does not reach lint's stdout or log.txt — write from the
probe with plain `open()`.

```python
# game/zz_probe.rpy  (delete the .rpy AND the orphan .rpyc afterwards)
init 999 python:
    def _probe():
        import store, traceback
        f = open("/tmp/probe.txt", "a")
        try:
            mgr = store.EP_interaction_manager
            f.write("enabled=%r ensure=%r\n" % (
                getattr(mgr, "_zones_enabled", None),
                mgr._ensure_zones() if mgr else None))
            f.write("zones=%r\n" % ([z[0] for z in mgr.interactable.zone_iter()],))
        except Exception:
            f.write(traceback.format_exc())
        finally:
            f.close()
    _probe()
```

```bash
rm -f /tmp/probe.txt
(cd <game> && ./DDLC.sh . lint) >/tmp/lint.out 2>&1; echo $?
cat /tmp/probe.txt
rm -f game/zz_probe.rpy game/zz_probe.rpyc
```

To prove *ordering* rather than just state, run the same dump inside `init -5`
as well and record `hasattr(store.mas_sprites, "default_zoom_level")` at each
priority. The probe file must be removed with its `.rpyc`, or the orphan
bytecode keeps running.

## Prove intent before fixing

A silent reaction can be vanilla. Fetch the mod's own source at its tag and read
the label before touching it:

```bash
curl -sL "https://api.github.com/repos/Monika-After-Story/MonikaModDev/tags?per_page=5"
curl -sL "https://raw.githubusercontent.com/Monika-After-Story/MonikaModDev/v0.12.20/Monika%20After%20Story/game/script-topics.rpy" -o /tmp/topics.rpy
grep -n "label monika_love_too" -A 25 /tmp/topics.rpy
```

Note the space in the repo's `Monika After Story/` top directory (URL-encode as
`%20`) and that `game/` is not at the repo root.

Compiled-only installs (no `.rpy`): a `.rpyc` is a `RENPY RPC2` header followed
by a zlib stream; locate `b"\x78\xda"` and `zlib.decompress` it to read labels and
say-line strings. The payload is pickled bytecode, so grep strings rather than
expecting clean source.

## Drive a real boot headlessly

For behaviour that only exists at runtime (clickzones, screens, timers), run the
game on a virtual X server:

```bash
Xvfb :99 -screen 0 1280x720x24 -nolisten tcp &        # background
cd <game> && DISPLAY=:99 SDL_AUDIODRIVER=dummy RENPY_RENDERER=sw ./DDLC.sh &
export DISPLAY=:99
xdotool search --name "Monika After Story"
xdotool getwindowgeometry <win>                        # virtual 1280x720 maps 1:1 to window pixels
ffmpeg -loglevel error -f x11grab -video_size 1280x720 -i :99+<x>,<y> -frames:v 1 -y shot.png
xdotool mousemove <wx> <wy> click 1
```

- `RENPY_RENDERER=sw` avoids needing GL on Xvfb.
- `renpy.get_mouse_pos()` returns virtual coordinates (`swdraw` divides by
  `scale_factor`), so window-relative coordinates are directly comparable in a
  1280x720 window.
- Clickzones are zoom-transformed at runtime (`vx_list_zoom` around the sprite
  focal point). Never click authored coordinates; dump live zone corners from a
  probe and hover-scan until `check_over()` names the target zone.
- Isolate a screen from story flow with a temporary overlay:
  `config.overlay_screens.append("zz_probe_screen")` plus
  `timer 25.0 action Jump("<target label>")`. A timer-driven `Jump` works from
  an overlay screen. `config.start_callbacks` and
  `config.after_load_callbacks` exist in Ren'Py 6.99
  (`renpy/common/00start.rpy`).
- Kill the game only after normalizing the quit marker (next section).
- `pkill -f "<game-name>"` matches your own shell command line and kills the
  tool call; bracket one character (`pkill -f "[M]AS-MAICA"`) or kill the PID
  from `pgrep`.

## Do not leave a crash marker behind

MAS sets `persistent.closed_self = False` and
`persistent._mas_game_crashed = True` at the start of every session
(`ch30_preloop`); only the farewell path sets `closed_self = True` again. A
killed test boot therefore makes the player's next real launch show the CRASHED
greeting once.

Normalize before handing the install back: boot with a temporary screen whose
timer sets the flag and quits through Ren'Py:

```python
init 999 python:
    def _clean_quit():
        store.persistent.closed_self = True
        renpy.save_persistent()
        renpy.quit()

screen zz_clean_quit_probe():
    timer 30.0 action Function(_clean_quit)

init 999 python:
    config.overlay_screens.append("zz_clean_quit_probe")
```

Confirm from a lint probe that `closed_self=True crash=True greeting=None`.
`closed_self=False` means the next boot apologizes for a crash.
