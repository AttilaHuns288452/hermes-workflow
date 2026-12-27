---
name: self-healing-automation
description: "Use when writing repair scripts, watchdogs, or health jobs."
triggers:
  - repair script
  - re-apply patches
  - self-healing
  - watchdog
  - health check job
  - silent failure
  - incident not delivered
---

# Self-Healing Automation

Author and audit self-healing automation (repair scripts, watchdogs,
health-check jobs) for the Hermes install.

Reliability chain every automated mechanism must complete:

```
DETECT -> RECORD -> NOTIFY -> DIAGNOSE -> REPAIR -> VERIFY -> ESCALATE
```

A chain that stops at RECORD is monitoring without notification: the detector
stays perfectly healthy while the failure runs for weeks. Never "fix" a
detector that is correctly reporting a real outage — classify first:
detector / application / infrastructure / dependency / configuration /
operational / observability / recovery / verification failure.

## Repair / re-apply scripts

A repair script is not successful because it changed files. Contract:

1. **Each patch's guard tests its OWN definer** (`def _load_x`, `async def _y`,
   the marker it inserts) — never text another patch inserts. A call site
   added by patch 1 disables the guard of patch 2 that must install the method:
   the file ends up half-patched and dies at the first call.
2. **The health check demands exactly what the repair can install.** A check
   for an artifact no patch creates is a permanent failure loop
   ("repairing... failed" on every run, forever).
3. **Success = end state verified.** Re-run the check after applying.
   "Something changed" is not "repaired" — a half-patched file changed too.
4. **Idempotent.** Re-running on a healthy file changes nothing and reports healthy.
5. **Script and docs stay in sync.** If the owning doc lists N patches, the
   script installs and checks N patches; extend both in the same change.
6. Substring guards are acceptable only on the patch's own inserted text;
   prefer structural checks (definition exists, dependent call sites consistent)
   where cheap.
7. Fail loudly and specifically ("end state incomplete: missing X") so the
   incident is actionable.
8. Prefer upstream over obsolete patches: if upstream implemented the fix (often
   better), delete the patch from the docs and mark its backup file
   do-not-apply instead of preserving it.

## Notification semantics

- Scheduled-job failure notices are suppressed when delivery is `local`. Set a
  real `--failure-deliver` target on every job whose failure matters, and
  verify via the jobs store (`~/.hermes/cron/jobs.json` — the list output does
  not show the field).
- A watchdog's schedule is its worst-case detection latency. Failures that
  matter within the hour cannot live behind a daily check.
- A watchdog that prints only when sick is safe to point at a live chat; one
  that prints status every run is noise and gets ignored.

## Threshold sizing

- A tolerance must separate the noise floor from the bug class it targets. Bookkeeping skew of
  cents on a dollar-valued sum is normal; a unit bug is orders of magnitude. Use
  `max(abs_floor, pct * value)`, not a fixed epsilon.
- Size absolute thresholds to the host, not to generic percentages: a "disk < 15%" rule on a
  large disk is a permanent alarm, i.e. a disabled check. Pair absolute caps (db size, cost)
  with the known post-maintenance baseline so drift is measurable.
- A check that fires on every run is ignored within a week. Tune until healthy runs are silent,
  and keep one `# why this number` comment beside each threshold so the next tuning pass knows
  what it was sized against.
- **Match the process class, not the vendor string.** A process-liveness check pinned to one
  vendor name (`brave-origin`) silently ignores every sibling of the same class — a Playwright
  chromium burning 950% of a core went unseen for 20 minutes because the check only knew one
  binary name. Match on the property that makes it a leak (headless flag + known driver dirs),
  and accept both flag spellings (`--headless=new` and bare `--headless`).
- **Average CPU over the process lifetime, not an instant sample.** A resident-but-idle helper
  launcher reads 0% average while a genuine runaway reads hundreds; comparing the average
  against a floor (e.g. `> 25%` of one core) is what separates the two without a per-run false
  alarm. Compute `(utime+stime)/ticks/age` from `/proc/<pid>/stat`, and require an age floor
  (e.g. `> 1h`) so a legitimate short spawn is never reported.
- **A process check reports by default; auto-kill is allowed only with a provable idle guard.**
  Killing on a timer murders an in-flight legitimate run, so the default is alert-only. A reaper
  may close the process itself when ownership, idleness AND age are all established: the process
  is classically a driver backend (headless flag), no client holds a socket to its debug port
  across two consecutive ticks, and it is older than the startup grace window. Anything less
  than all three stays a report. Design and its failure modes: `devops/process-control`,
  section "Idle-browser reaper".
- **A leak that has to be killed by hand every time is an unfinished detector.** Alerting is the
  right first version; once the incident repeats and the idle condition is measurable, promote
  the check into a reaper rather than paging the user to run the same `pkill` again.

## Sync / freshness scripts

A refresh job that keeps an index, cache, or mirror current has the same
DETECT → REPAIR contract, with one extra failure mode: **its own skip cache is a
second source of truth.**

1. **Never trust an incremental skip decision alone.** A `size:mtime` stamp file
   (or any "already did this" ledger) survives the artifact it describes. After an
delete, a reset, or a partial migration the stamp still says "unchanged", so the sync
reports `0 new/changed` forever while the index is missing entries. Every run must
reconcile stamps against the live artifact list and drop the dead ones — then re-index
in the same pass.
2. **Verify both directions.** Missing entries and ghost entries fail oppositely, so
one count never proves health. Compare `docs on server` against `items on disk` and
assert both `missing == 0` and `stale == 0`. Printing one number lets a purge that
overshot look identical to a clean run.
3. **Throttle destructive batch APIs and re-scan instead of trusting the reply.** A
batch delete that answers `busy` may have applied only part of the request. Wait for
idle between rounds, send a small batch, then re-enumerate what is left — a loop that
assumes its batch landed walks the count down slower than it thinks and ends in an
unverifiable partial state.
4. **New items need the create verb, not the update verb.** `index`/`sync` refuse to
initialize a path that has no index yet ("run init first"), so a script that only ever
calls the update verb silently never covers new projects. Branch on existence:
`init` for new, `sync` for stale, `skip` for fresh.
5. **Report only when something happened.** The script prints nothing on a clean run,
so a delivery channel stays quiet and a real line always means work was done or a step
failed.
6. **Put the self-check inside the script**, not only in a sibling test file — anything
that can disappear from the scripts directory takes its guard with it. A
`--selftest` flag running `assert`-based checks (cache reconciliation, verb choice,
purge selection) travels with the code and needs no framework.

## Verification standard

"Fixed" means the expected invariant is now true. A compile pass is not
runtime capability; a successful repair command is not a successful repair.
State explicitly what was runtime-verified and what was not. Exit code 241
from a script job = SIGTERM (scheduler restart collateral), not a script bug.
