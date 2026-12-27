# Contract-driven polish loop

For missions shaped like "polish this until the acceptance rows are met" or "loop until the game is
finished". The loop is not about doing more passes; it is about making every pass checkable by someone who
was not there.

## Artifacts, created at the start and appended to

| File | Contents | Rule |
|---|---|---|
| `LOOP.md` | pass number, defect IDs, what changed, before/after capture paths, gate output, status | append-only; never rewrite an earlier pass |
| `DEFECTS.json` | `{id, screen, severity P0-P3, evidence, observed, fix, status}` | status vocabulary is `fixed` / `open` / `accepted`; accepted carries a reason |
| `ART_DIRECTION.md` | 4-6 hex colours WITH roles, shape language, 3-step type scale, 4/8/12/16/24 spacing, one sentence of feel | written from the baseline captures, not from taste in the abstract |
| `FINAL_REPORT.md` | contract table (requirement -> state -> evidence), per-screen before/after table, honest limitations | the artifact the owner actually reads |
| `STATUS.md` | only when stopping early: done, open, next five IN ORDER, environment notes | a budget stop without this is a silent abandon |

Severity: P0 looks broken or unreadable, P1 blocks the acceptance rows, P2 real but survivable, P3 nitpick.

The contract table is the scoreboard: one row per acceptance clause, each with a state and a pointer to the
capture or command output that proves it. "Met" without a pointer is an opinion.

## Pass 0 (baseline, before any edit)

1. Capture every screen at every target viewport. Name the files so the pass is obvious
   (`pass0_1920/idle.png`), and note the REAL capture size when it differs from the target (a platform that
   will not render at the target width means the exact size is proven numerically instead).
2. Score each screen 1-5 with a one-line reason. The score table is what makes a later "better" checkable.
3. Build the numeric gate in this pass and record its baseline count ("34 errors, 148 warnings"). A delta
   beats an adjective.
4. Rank at least 20 defects. If fewer than 20 exist, the audit is not looking hard enough.

## Each pass

1. Pick the highest-severity open defect; tie-break by what a new player sees first.
2. Fix it at the owning layer. If two screens share it, fix the shared module once.
3. Rebuild and run the FULL gate chain, not the one test that covers the fix.
4. Capture after, at the same station as before. Compare honestly: if it is not visibly better, revert and
   mark it `needs design decision` rather than shipping motion as progress.
5. Update the ledger and the defect record, then commit ONE fix naming the defect ID. Grouped commits are
   acceptable only when a single shared change closes several IDs, and the message must say so.
6. Every fifth pass: full sweep of all screens plus a fresh-player walkthrough (spawn -> first action ->
   first menu), and open new defects from what the sweep finds before continuing.

## Honesty rules that keep the loop worth reading

- No claim without the matching capture directly above it, and no capture quoted as proof of a number the
  gate should produce. Report both.
- A gate that passes everything is decoration: mutation-check it by injecting the defect (a clipped label, a
  30x24 button) and confirming the failure message, then restore.
- Never weaken a test to get green. When a design decision changes what a test should mean, update the
  assertion to test the INTENT harder (`no real species name leaks` instead of `the string ??? exists`).
- Never edit the audit/handoff docs to look better. Progress is code and captures.
- Distinguish "the world is stylised" from "the world is unfinished": the first is a documented design
  choice, the second is an open defect with a next step.

## Stop conditions

Contract met; or the time/pass budget is spent (write `STATUS.md`, do not just stop); or a human-only action
blocks it (credential, login, publish from a session that does not exist) — log it as a blocker, skip that
defect, continue with the next. Never stall on a question: choose the option that keeps the result readable
on the smallest target viewport, record the choice and the reason in the ledger, continue.

## Cost model

Each visible change costs one inject -> play -> capture cycle (a couple of minutes). Batch the plumbing, not
the visible changes: a turn that produces no new screenshot reads as no progress no matter how much code
changed.
