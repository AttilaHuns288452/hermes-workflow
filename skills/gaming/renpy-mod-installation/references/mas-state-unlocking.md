# Unlocking Gated Mod State (MAS-family specifics)

Depth for SKILL.md step 9. Concrete Ren'Py/MAS API surface for forcing game
state so a gated submod feature becomes reachable, without editing saves or
driving the GUI.

## The setup-shim pattern

Drop one file in `game/Submods/` and let the engine run it every launch:

```python
init 999 python:
    def _ensure():
        try:
            # ...idempotent fixes...
        except Exception as exc:
            store.mas_submod_utils.submod_log.error(
                "setup failed: {}".format(exc))

    config.start_callbacks.append(_ensure)        # new game
    config.after_load_callbacks.append(_ensure)   # save load (the normal path)
    config.interact_callbacks.append(_ensure)     # belt: repairs a late rebuild
```

Why `init 999`: it runs after every content mod has registered its events and
APIs. Why all three hooks: `config.start_callbacks` fires only when a new game
starts; continuing a save runs `config.after_load_callbacks` instead, and the
framework rebuilds its event databases from the save during that load. A
start-only shim therefore looks verified on a test boot and is silently undone
for the user. `interact_callbacks` costs two dict lookups per interaction and
repairs anything rebuilt later.

Rules:
- Guard every mutation with the current value (`if cur < 30:`), so re-running is
  a no-op and the file is safe to leave installed.
- Log each change through the framework's own logger
  (`mas_submod_utils.submod_log`) so verification is a grep, not a screenshot.
- Name it with a `zz_` prefix so load order puts it last.
- Tell the user the file is yours and that deleting it disables the setup.

## MAS state API (verified names)

| Need | Call |
|---|---|
| read affection | `store._mas_getAffection()` |
| add affection | `store.mas_affection._grant_aff(amount, bypass, reason)` |
| set affection | `store.mas_affection._set_aff(v, reason)` — **developer-gated**, no-op in shipped builds |
| check topic unlocked | `store.mas_inEVL("<label>")` |
| unlock topic | `store.mas_unlockEVL("<label>", "EVE")` |
| mark seen (evidence) | `persistent._seen_ever["<label>"] = True` |

`mas_setAffection` exists in compiled scripts but is a **pass-through stub** —
calling it silently does nothing. Use `_grant_aff`.

Affection tiers are `BROKEN..LOVE` with `_aff_order`; the numeric floors that
gate most content are `NORMAL=30`, `HAPPY=100`, `AFFECTIONATE=400`.

## The evidence-vs-flag rule

A submod that validates its own derived state on startup ("topic contracts")
derives from **`persistent._seen_ever`**, not from the event's `unlocked` flag.
Unlocking alone is reverted at the next boot and the log line reads
`unlocked True -> False (not-seen)`. Set `_seen_ever` **and** unlock; then the
startup check reports `corrected=0`, which is the success signal.

Same shape generally: when a framework recomputes state from evidence, set the
evidence key, never the cached flag.

## Affection is checksummed against a backup list

Setting the value is only half the job. `log/aff_log.log` on the next launch
will report `MISMATCHES | <n>` and then `RESTORED | <old value>` — the write was
treated as tampering and the previous value put back. The mechanism:
`load_aff()` compares current data to `persistent._mas_affection_backups[-1]`
via `_has_mismatch()`, and on mismatch calls `_restore_backup()`.

So a durable write is three calls in one pass:

```python
aff._set_aff(target, "reason")      # or the private setter
_remove_backups()                    # drop the stale reference
_make_backup(force=True)             # take a fresh one at the new value
```

Success signal: `LOAD COMPLETE | <new value>` with **no** `RESTORED` line, and
it still holds on a second launch. Affection also decays while the game is
closed (an absence penalty), so a launch may legitimately read a few points
below target and be topped back up by the shim — that is not the revert bug.

## Two databases, two gates

| Item | Where / how it is gated |
|---|---|
| talk/topic menu | `store.evhand.event_database`, keyed by eventlabel. "Hey, Monika..." shows only `Event.filterEvents(evhand.event_database, unlocked=True, pool=pool, aff=mas_curr_affection, flag_ban=EV_FLAG_HFM)` |
| minigames | `store.mas_games.game_db` (event code `GME`). Shown only when `mas_isGameUnlocked(prompt)` passes: `unlocked` AND `checkConditional()` AND `checkAffection()` |
| reaching the games | `P` hotkey or the Play button -> `mas_pick_a_game` |

Consequences worth knowing before blaming the menu:

- A topic registered `unlocked=False` is invisible, and a pooled topic that the
  submod unlocks only *after it has been seen* can never be reached.
- Base MAS ships Chess, Piano, NOU and MonikaRPG locked; Chess normally needs XP
  level 8 or 100 games played, so a fresh or neglected save never shows it even
  though the engine binary is present and executable.

Unlock the event object itself in the shim:

```python
store.mas_games.getGameEVByPrompt("Chess")        # games, looked up by prompt
ev = store.evhand.event_database.get("<label>")    # topics, by eventlabel
if ev is not None and not ev.unlocked:
    ev.unlocked = True
```

## Verifying a menu gate without the GUI

The framework log says nothing about menu visibility and a screenshot proves
nothing. Boot the game headless with a throwaway diagnostic submod that prints
the predicate results, then delete it.

```bash
cd <install> && timeout -k 5 100 xvfb-run -a -s "-screen 0 1280x800x24" \
  env SDL_AUDIODRIVER=dummy LIBGL_ALWAYS_SOFTWARE=1 ./DDLC.sh
```

`game/Submods/zzz_games_diag.rpy` — `init 1001` so its callbacks are appended
after the `init 999` shim (config callbacks run in append order, so this one sees
the post-shim state), one-shot dump, then it removes itself:

```python
init 1001 python:
    def _diag():
        import io
        fh = io.open("/tmp/mas_diag.txt", "a", encoding="utf-8")
        try:
            fh.write(u"chess=%r shimeji=%r\n" % (
                store.mas_isGameUnlocked("Chess"),
                "monika_shimeji" in Event.filterEvents(
                    store.evhand.event_database, unlocked=True, pool=True,
                    aff=store.mas_curr_affection, flag_ban=store.EV_FLAG_HFM)))
        finally:
            fh.close()
        config.interact_callbacks.remove(_diag)

    config.interact_callbacks.append(_diag)
```

Expect `chess=True shimeji=True`. Delete both the `.rpy` and its generated
`.rpyc` afterwards.

Read live state from `store.evhand.event_database` / `store.mas_games.game_db`,
never from `persistent.event_database`: the persistent copy holds serialized
**tuples**, so `persistent.event_database[k].unlocked` raises `'tuple' object has
no attribute 'unlocked'` and reads like a broken shim. Likewise
`mas_isGameUnlocked` is a store-level function (`store.mas_isGameUnlocked`), not
a member of `store.mas_games`. Kill the test run by a **bracketed** pattern
(`pkill -f "lib/linux-x86_64/[D]DLC"`): an unbracketed pattern matches your own
shell's command line and SIGTERMs the script that is running it (exit -15, which
reads like a crash in the test).

## Read the compiled script when the gate is in code

`game/*.rpyc` is `zlib` after a short header. No decompiler needed for
grep-level truth:

```python
import zlib
d = open(f, "rb").read()
print(zlib.decompressobj().decompress(d[d.find(b"\x78\xda"):]))
```

Grep the **conditions**, not the assignments. A route/unlock can key off state
you would never guess — the verified Purist route skip is:

```python
if persistent.playername == "uuddlrlrba" and persistent.monika_unlock is False:
    call routeSkip          # sets persistent.skipped = True
    return
```

Consequences: setting `persistent.skipped` by hand does nothing, and setting
`monika_unlock = True` *disables* the unlock. The player-name string is the
trigger, and the flag must be **false**.

## Teaser vs real route: compare bytecode size

When an unlock dumps the player into one short scene that ends at credits, it
opened an interlude, not the route. Check sizes before promising otherwise —
a 42 KB interlude file and a 925 KB route file are different products, and the
user can tell.

## Affection is an encoded struct, not a number

`persistent._mas_affection_data` is `base64(hexlify(struct.pack("!7d", ...)))`
with field 0 = affection. Do **not** byte-scan `persistent` for it: the pickle
memoizes the value (`r:\x01\x00\x00`) so a scan returns garbage, and field
count varies by save generation (an older 30-byte payload is 3 doubles plus
slack, not the current 7). Read it through `_mas_getAffection()` instead.

## `operation_failed` after a good reply (false failure)

Signature in `log/submod_log.log`: `maica_core_complete` + `maica_chat_loop_finished`
+ `maica_quality_status: [True, ...]`, then `maica_talking returned operation_failed`.
The model answered; the frontend still reported failure.

Mechanism: `is_failed()` ORs `task_manager.is_task_failed()`, which scans **every**
task in `task_list` for `ERROR` status. Tasks are never pruned — `reset_all_task()`
only runs on connect, and connect is skipped when already connected — so one bad
turn poisons all later turns. `MaicaTask.reset()` sets status back to `READY`;
call the manager's `reset_all_task()` at the top of
`SessionSenderAndReceiver.start_request()` (`game/python-packages/maica_tasker_sub_sessionsender.py`),
which is the single entry point every request path funnels through.

Reproduce/verify by sending two messages back to back: the failure appears on the
second even though the first succeeded.

## Backend generation failure wears the same mask

`operation_failed` has two unrelated causes, so read the backend before editing
the frontend:

```bash
journalctl --user -u maica-backend --since "2 hours ago" \
  | grep -iE "error|exception|Traceback" | tail -20
```

- Journal clean, `maica_core_complete` present → client state bug (section
  above).
- `openai.BadRequestError` / 500 in the journal → the model call never
  succeeded; the frontend is innocent and every retry fails the same way.

Concrete instance: mi_maica assembles `responses.create` kwargs in
`maica_utils/connection_utils.py::completions_to_responses` and forwards
`frequency_penalty` / `presence_penalty` / `seed` through `extra_body`. The
opencode-go relay rejects those on `/responses` (`frequency_penalty: requires a
native Responses target`). Drop all three in that one function (the only gate
before `responses.create`) and `systemctl --user restart maica-backend`.

Prove it without the game, through the app's own client:

```python
from maica.maica_utils.gvars import G
from maica.maica_utils.connection_utils import AiConnectionManager

G.A.OPENAI_TIMEOUT = "90"          # the service loads .env; a bare import does not
conn = await AiConnectionManager.async_create(
    api_key=KEY, base_url=URL, name="probe", model=MODEL, caps=["completion"])
conn.default_params(frequency_penalty=0.44, presence_penalty=0.34,
                    extra_headers={"x-opencode-session": "probe"})
await conn.make_completion(input=[{"role": "user", "content": "Reply OK."}])
```

A reply here that matches what the user should see is the fix verified on the
product path; the same call with the penalties left in reproduces the 400
exactly. Re-apply the patch after any mi_maica reinstall.

## Registered API keys live in a flat JSON file

`~/.renpy/<GameName>/api_keys.json` — a plain dict of `feature -> string`,
written by `mas_api_keys.save_keys()`. A submod token can be generated from the
backend and written here directly, skipping the in-game paste step:

```python
json.dump({"Maica_Token": token}, open(keys_path, "w"), indent=4)
```

Then prove the staged value works by authenticating it against the backend
(one WS `auth` frame), not by assuming the file was read.

## Verification greps (authoritative)

```bash
# which backend the frontend actually talks to
G=~/Games/<Install>
grep -oE '(GET|POST) /[a-z_]+ from http[^ ]+' $G/log/submod_log.log | sort -u

# did the gated topic survive the framework's own state check?
grep 'topic state check (startup)' $G/log/submod_log.log | tail -1
#   want: main=True ... corrected=0

# did the setup shim run, and what did it change?
grep 'MAICA setup' $G/log/submod_log.log
```

## Related: provider slot ids

The fiction that a local backend is "provider 0" is worth checking twice. The
backend's own `/servers` catalog advertises id 0, but the frontend's hardcoded
local slot may be a different sentinel (9999 in MAICA Blessland), and its
availability check rejects the id that is not in its own list. Look for a
`!= <id>` special case in the error path — that constant is the real one.
