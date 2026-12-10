# Ren'Py 6.99 (DDLC-era) render and script semantics

Bundled engine is **6.99.12.4**. Everything here was verified against it, not
against modern Ren'Py docs. Modern answers are wrong for this engine.

## Non-BMP characters are hard render crashes

The bundled fonts carry BMP Latin/math/symbol coverage only. A literal with a
codepoint above U+FFFF in a `.rpy` string (a poem-menu bullet, an emoji in a
topic title) raises on first draw, and the traceback often lands *below* the
real fault inside a layout object, so it reads as a layout bug.

Scan the source tree, not just the file named in the traceback:

```python
import pathlib
for p in pathlib.Path('game').rglob('*.rpy'):
    for i, line in enumerate(p.read_text(encoding='utf-8', errors='replace').splitlines(), 1):
        if any(ord(c) > 0xFFFF for c in line):
            print('%s:%d %s' % (p, i, line.strip()[:120]))
```

Replace with a BMP equivalent (typographic bullet, `*`, or a word). Do not add a
fallback font: `renpy.config.developer` is False and `allow_sysfonts` is False in
shipped builds, so a system font is never consulted.

## `renpy.call` transfers control; the value comes back in `_return`

On 6.99 `renpy.call(label, *args, **kwargs)` does **not** evaluate to the callee's
return value. This silently produces `None`:

```renpy
$ menu_list = renpy.call("some_menu")     # menu_list is always None
```

Correct pair:

```renpy
$ renpy.call("some_menu")
$ menu_list = _return
```

The same applies to a static `call <label>` used for a purely computed effect —
where the label is optional, use `$ renpy.call("<label>")` inside a
`renpy.has_label` guard so the statement is not a hard script dependency.

## Nested labels must be guessed with `renpy.has_label("parent.child")`

A label declared as `label x.worker:` is only addressable as
`"x.worker"`. Guarding on `renpy.has_label("worker")` returns False forever and
the feature silently disables. Both a dotted guard and a call by dotted name work
together:

```renpy
if not renpy.has_label("ytm_search_loop") or not renpy.has_label("ytm_monika_find_music.ytm_process_audio_info"):
    m 1eka "That submod isn't installed, [player]."
    return
```

Check the submod's registry name exactly (`isSubmodInstalled("YouTube Music")`,
not `"Youtube Music"`) — the lookup is a case-sensitive dict hit, so a near-miss
name reads as "not installed" with no error.

## `Side` / layout size cascade after a child image fails

A traceback of the shape `AttributeError: 'Side' object has no attribute 'cwidth'`
(or `xsize`/`ysize`) repeating for many widgets is not a layout bug. One child
raised while being sized (a missing/stale image path is the usual cause), so the
container never recorded `self.sized = True`, and every later access to a derived
size recomputes against half-initialised state.

Fix shape in `renpy/display/layout.py`: set `self.sized = True` only **after** all
children have sized successfully, so a raising child leaves the object in a
re-sizable state instead of a poisoned one. Then fix the actual cause — the
image path — because the layout change only stops the cascade.

`.pyo` must be regenerated (`renpy/display/layout.pyo` newer than `layout.py`).

## The single-instance lock blocks `compile` and `lint`, not just play

A running game (including a QA boot in another save dir) holds
`$TMPDIR/-home-<user>-<path-with-dashes>-DDLC-.lock`. `compile` and `lint`
raise `singleton.SingleInstanceException` on it. Do not delete a lock a live
process owns; give the tooling its own TMPDIR:

```bash
TMPDIR=$PWD/.tmp-compile ./DDLC.sh . compile --keep-orphan-rpyc
TMPDIR=$PWD/.tmp-compile ./DDLC.sh . lint
```

## Block-encoded assets make lint report "not loadable" forever

MAS ships some CGs (the O31/Halloween pair) as base64 **packages** decoded at
runtime by `zz_dockingstation.decodeImages()` into PNG names that do not exist on
disk between events. Lint therefore always emits:

```
Image mas_o31_rin_cg uses file 'mod_assets/monika/cg/o31_rin_cg.png', which is not loadable.
```

That is expected. Two traps:

- `base64.b64decode()` over the whole file raises `Excess data after padding`
  because the payload is encoded in fixed blocks of `b64_blocksize` (5592408
  chars for these packages). Decode each block independently, or the file looks
  corrupt.
- Never "fix" it by pre-decoding PNGs into `mod_assets` or by pointing the image
  statement at the encoded file: `removeImages()` deletes the decoded PNGs at end
  of lifecycle by design, and re-encoding rewrites a byte-exact upstream asset.

Verify integrity without booting the event: decode block-wise, then SHA-256 the
result and compare against `mas_ics.o31_map` embedded in
`zz_dockingstation.rpyc`. A match proves the shipped package, and the lint
warning, are both fine.

## Python 2 constraints that still bite

`game/python-packages/` runs under 2.7.10. No f-strings, no annotations, no
`super()` without args. A module-level `from ctypes import wintypes` aborts the
whole module on Linux (guard the import *and* the class that uses it behind
`sys.platform == 'win32'`). Standalone `python2` may not exist on the host, so
prove 2-compatibility by running the real `compile`, which imports every module.
