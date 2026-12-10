# Submod event and label pitfalls (MAS-era Ren'Py)

These defects pass lint and produce no traceback in the obvious place. Prove them
by executing the label, not by reading it.

## Duplicate global labels collide silently in production

Two packs declaring the same non-dotted `label` name (a helper loop, a result
screen, a topic) do not raise when `config.developer` is False: Ren'Py skips
duplicate-name reporting in production and `renpy/script.py` keeps the **last**
definition in load order (filename sort). One pack then jumps into the other
pack's loop with its own variables — the classic symptom is `KeyError` for a
variable that clearly exists in the calling pack's file.

- Namespace every helper label with the pack prefix: `label <pack>_race_loop`,
  `label <pack>_race_result`.
- Audit before calling a stack clean: grep `^label ` across `game/Submods`,
  sort, and review duplicates. Core MAS wins by load order only by accident.
- Diagnose a `KeyError`/`NameError` on a variable defined in the same file as a
  cross-pack label collision, not a data bug: `grep -rn '^label <name>:' game/`.

## Invalid key specs are silently dead in production

`key "left"` / `key "right"` are not valid Ren'Py key specifiers.
`compile_event()` returns `False` without an error when `config.developer` is
False, so the control just does nothing; developer mode raises `Invalid key
specifier`. Use `K_LEFT`, `K_RIGHT`, `K_UP`, `K_DOWN`, `K_RETURN`, or
`"mousedown_1"` for clicks.

## `if function_name:` tests the function object, so it is always true

`if is_mobile:` and `if mas_shouldKiss:` never call the function. Both are
truthy, so desktop players get mobile instructions and every enamored player
kisses regardless of first-kiss state. Call with the required arguments:
`is_mobile()`, `mas_shouldKiss(1, datetime.timedelta(0))` (chance 1, cooldown 0
= "can kiss at all"). Lint does not flag this; audit conditions whose identifier
is a known MAS function.

## A dialogue event can be reachable but say nothing

- `unlocked=True` without `pool=True` hides a topic from the main Talk menu
  (`"Hey, Monika…"`); it only appears under Unseen first, then Repeat
  conversation.
- MAS persists event flags. Editing `pool=True` in source does **not** change an
  existing save, because the saved event row already carries `pool=False`. Add an
  idempotent `init 999 python` shim appended to `config.start_callbacks` (plus
  `after_load_callbacks` / `interact_callbacks` where the framework rebuilds
  state) that sets the flag when it is false, then logs one line so the fix is a
  grep. MAS API: `mas_setEVLPropValues(eventlabel, pool=True)`.
- Affection `if/elif` chains often cover exact tiers and then `Enamored+`,
  leaving `HAPPY` / `AFFECTIONATE` unmatched. The label falls through with zero
  dialogue and `return None`, which the user reports as "it does nothing". Every
  conversational label needs a final `else` (or a catch-all `mas_isMoniX(higher=True)`)
  that actually speaks.
- Time-of-day branches nested as `if curr_hour == 0:` inside
  `if 0 <= curr_hour < 4:` skip hours 1–3. Use `if curr_hour < 4:` or add an
  explicit else that speaks.

## Duplicate `default` declarations abort init

Declaring `default Pword` more than once in the store raises
`store.Pword is being given a default a second time`. Keep one declaration at
file top level; remove copies sitting inside labels. The error can surface only
on a new-game boot while existing saves look fine — test both paths.

## Lint will not catch any of this

Lint sees missing labels, compile errors and unevaluable who-parts. It does not
see function-object truthiness, unreachable `elif` branches, persisted `pool`
state, invalid key specs, or duplicate defaults. Execute the label through a
temporary probe or isolated save and assert it produced lines and a return
value; a clean lint is not evidence a topic works.
