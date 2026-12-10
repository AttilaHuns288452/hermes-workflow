---
name: session-history-mining
description: Recover past prompts and transcripts from Hermes' sessions.
---

# Session History Mining

Bulk-recover what was actually said across past Hermes sessions — complete
transcripts, prompt histories, development journals — from the local message
store (`~/.hermes/state.db`). Use `session_search` to find needles; use this
workflow whenever the request needs the whole haystack ("my exact messages",
"everything I asked about X", "a dev journal from our sessions").

Session management (rename/archive/prune) lives in `session-librarian`.

## Procedure

1. **Locate the store**: `~/.hermes/state.db`, table `messages`
   (`id`, `session_id`, `role`, `content`, `tool_*`, `timestamp` unixepoch — there is
   no conversation_id; session_id is the grouping key). Read-only queries only.
2. **Triage before extracting**: one query grouping `role='user'` messages by
   `session_id` with `min(timestamp)`, count, and a ~100-char first-message preview.
   Classify each session by what it actually contains — keyword hits leak unrelated
   projects into every candidate list.
3. **Extract in JSON mode**: `select json_object('id',id,'ts',datetime(timestamp,
   'unixepoch','localtime'),'sid',session_id,'c',content) from messages …` — one JSON
   object per row, `json.loads` per line. Never parse sqlite's delimited output.
4. **Filter system machinery** by content prefix: drop `[CONTEXT COMPACTION`,
   `[IMPORTANT:`, `[System:`, `[System note:`, `[ASYNC DELEGATION`. Marker-wrapped
   out-of-band user messages carry real user text — extract the inner text.
5. **Dedupe replays**: compaction handoffs replay earlier user messages verbatim
   (same timestamp + content appear multiple times) — dedupe on (timestamp, content
   prefix) before counting anything.
6. **Redact before the extract leaves the working directory**: `sb_secret_\S+`,
   `(sk|pk)_(live|test)_\S+`, provider API keys, `eyJ…` JWTs → `[REDACTED …]`.
   The final artifact passes a regex scan for these patterns or it does not ship.
7. **Preserve verbatim**: exact wording, typos included. The user wants to SEE their
   exact messages — complete coverage, visible inline, not curated to highlights and
   not hidden behind collapsed sections. Pair each message with its timestamp +
   session id; that metadata is the traceability.
8. **Verify**: extracted count vs source count, spot-check exact strings against the
   artifact, secret scan clean.

## One session, end to end (setup delta reports)

When asked "what happened in session <id>" or "before and after of our setup", reconstruct that one session instead of searching keywords.

1. **Find the row** by id prefix:
   `sqlite3 -line ~/.hermes/state.db "select id, source, model, substr(title,1,90), datetime(started_at,'unixepoch','localtime'), datetime(last_activity_at,'unixepoch','localtime'), message_count, tool_call_count from sessions where id like '<prefix>%' or session_key like '<prefix>%';"`
   Desktop ids are `local-<sha256>`, CLI ids are `<YYYYMMDD>_<time>_<hex>`. The `sessions` schema uses `started_at`, NOT `created_at`.
2. **Read the real prompts** with `role='user' and active=1`. Most `user` rows in a long agent session are gateway notices (`[ASYNC DELEGATION BATCH`, `[IMPORTANT: ... completed`); a continuation session may hold exactly one genuine message, and that one names the goal.
3. **If the session was compacted**, the newest `assistant` row containing `[CONTEXT COMPACTION` is the best record of the middle of the run (bulk extraction drops these rows; single-session reconstruction mines them). Redirect it to a file first (100k+ chars), then read `## Goal`, `## Completed Actions`, `## Active State`, `## Blocked`, `## Key Decisions`, `## Errors & Fixes`. Assistant messages after that timestamp carry the final outcome.
4. **The "after" column comes from live probes, not the transcript.** For a setup delta, re-read configs and profiles, counts, `git rev-parse HEAD` vs `origin/master`, and per-plugin doctor results; label facts transcript-vs-live. Keep unresolved findings (`NOT_RUN`, declared-but-unregistered hooks, dependency advisories) in a separate Open list. A compaction summary's "completed" lines are claims, not proof.
5. **Model truth is the session row plus the runtime banner**, not `config.yaml model.default`: the desktop composer can run a session on a different model than the configured default. Report both when the question touches routing.

## Pitfalls

- **Multi-line `content` corrupts line-based parsing** of sqlite output — the
  separator and newlines both appear inside messages. JSON mode (step 3) is the
  only safe extraction shape.
- **Keyword matching finds sessions, not relevance.** Always read previews and
  classify per session; the topic's history spans many sessions and shares words
  with unrelated ones.
- **Replay duplicates inflate "N messages recovered"** — dedupe before reporting
  counts, and re-verify the reported count against the deduped list.
- **Secrets sit in historical prompts** (people paste keys into chat). Redaction is
  a gate, not a cleanup: scan the final artifact and refuse to ship on any hit.
- **Raw `messages` counts lie without row filters.** Compaction leaves absorbed/
  inactive rows in the table (why: compaction archives but does not delete). Any
  telemetry count — tool invocations, skill loads — must filter `active=1` (add
  `compacted=0` for safety) and time-filter via the epoch `timestamp` column (there
  is no `created_at`). Unfiltered counts run 3-4× high and look plausible.
