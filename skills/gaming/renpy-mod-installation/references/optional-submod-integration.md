# Optional submod integration: guards and honest lint triage

## Label-guard every optional hop

An integration submod (music providers, backup packs, tool submods) often ships a
static `call <label>` for a label that exists only when the *other* pack is
installed. That resolves to a missing-label warning now and a crash for a user
who has the file but not the pack.

Convert each optional hop to a guarded dynamic call and guard nested labels by
their **dotted** name:

```renpy
if not renpy.has_label("ytm_search_loop") or not renpy.has_label("ytm_monika_find_music.ytm_process_audio_info"):
    m 1eka "That isn't installed, [player]."
    return

$ renpy.call("ytm_search_loop")
$ menu_list = _return          # 6.99: the value arrives in _return, not as an expression
```

A label declared `label x.worker:` is addressable only as `"x.worker"`.
`renpy.has_label("worker")` is False forever and the feature silently disables.

## Match the pack's registry name exactly

`isSubmodInstalled("YouTube Music")` — not `"Youtube Music"`. The lookup is a
case-sensitive dict hit against the name the pack registers in its `Submod`
class, so a near-miss reports "not installed" with no error anywhere. Confirm the
name in the submod's own source (`name="..."`), not from memory or a folder name.

## Audit the whole file before editing one guard

```text
grep -n 'isSubmodInstalled(\|call \|renpy.call(' <integration>.rpy
```

For each hit, confirm the target folder actually exists under
`game/Submods/`. A guard added to the path a bug report names leaves every
sibling call site still unguarded — fix them in one pass.

Also delete dead local names the optional branch introduces: a `del a, b` for
variables the label never defines raises `NameError` only once the pack *is*
installed, which is the worst time to find out.

## Lint triage: three buckets, not one list

After a bulk layer, sort lint output before changing anything:

| Bucket | Action |
|---|---|
| `Could not find label` | Real. Fix the jump or guard the optional hop. |
| `uses file ... which is not loadable` for a script/asset that exists | Check the path/case; usually real on a case-sensitive filesystem. |
| Same message for a **runtime-decoded** asset | False positive — verify, do not re-encode. |

MAS ships some CGs as block-base64 packages that `zz_dockingstation` decodes into
PNG names which exist on disk only during the event. Lint reports them on every
run; `removeImages()` deletes them by design. Verify integrity by decoding
block-wise and comparing the SHA-256 against the map the mod itself declares.
Recipe: `renpy-vn-crash-fixes` → `references/renpy-6.99-render-semantics.md`.

A related honest signal: `unable to evaluate filename u'<variable>'` on a
dynamically built music/image path is not a missing asset — it resolves at
runtime once a track is chosen. Do not "fix" it by hardcoding a filename.
