# Evidence bundle and QA report sealing

Use after the last device interaction, before any commit.

## Layout

- `docs/qa/evidence/<run-id>/` holds screenshots, server log, `cleanup.txt`, `README.md`, `manifest.json`.
- Keep raw agent-device JSON, snapshots and scratch scripts outside the repo; reference their run path in the report.
- The evidence README records build/device provenance, the exercised and untested matrix, frame inventory, findings, and cleanup. The frame inventory must name every removed or renamed scratch capture (old and new names) so the folder reconciles with driver scripts.

## Manifest

Write one `manifest.json` with:

- run_id, generated_at, branch, base commit, device details, tool versions, app package/version, QA-only deviations
- pre-fix and fixed APK SHA-256/bytes (plus JS bundle hashes when a rebuild was part of the run)
- report path, bytes, SHA-256
- cleanup record and assertions (screenshots count, duplicate-hash count, indexed file count, cleanup facts)
- `files[]`: name, relative path, kind, bytes, SHA-256; add width/height for PNGs
- Exclude `manifest.json` itself from `files[]`. The report can say the manifest indexes N files, not N+1.

## Sealing checks

Run these as assertions, not eyeballing:

1. Every screenshot opens and has a unique SHA-256. If two names share a hash, delete the duplicate and relabel; a transition frame or a no-op scroll is not a second state.
2. Every screenshot filename cited in the report exists. If a deleted duplicate is mentioned, mention it in the cleanup note or frame inventory, not as a row's evidence. A pre-classification filename is a hypothesis: rename any frame whose name claims a different state once live labels/source settle it, and refresh its manifest hash and prose notes.
3. Cleanup text records device list empty, service/emulator scopes inactive, no listeners on fixture ports and no containers remaining.
4. Scan report, task board and text evidence for local DB passwords, seeded passwords, bearer tokens, and `*_SECRET=` values. Replace any found value with generic copy before sealing.
5. After sealing, re-read the manifest, recompute the report hash, confirm the working tree is clean after commit, and verify the report hash and manifest pins from `git show HEAD:...` rather than only from the working tree.
6. Before hashing, run a case-insensitive stale-claim grep over the report, task board, and evidence READMEs for phrases the current run superseded (`not rebuilt`, `not recaptured`, `off/pending`, `off or pending`, `review pending`, old report hashes). A lowercase-only sweep can miss a capitalised leftover. Expect older negated summary rows (`- Open, not fixed: ...`) to trip a global grep: update every superseded status line, not only the current finding row, and scope assertions to the sections the run owns so a historical line cannot be mistaken for a current claim.
7. Run `git check-ignore -v` over every evidence file you intend to commit and require exit status 1 with no output. Repos often ignore `*.log`; store captured raw logs as `.txt`, and assert the staged path set equals the intended set. Never `git add -A`.
8. Keep the whitespace gate scoped to authored text/JSON (`git diff --cached --check -- <docs> <manifests>`); the verbatim captured logs belong in the evidence but will fail that check by design.
9. When the report hash is pinned in several manifests, treat re-sealing as a multi-file update: compute the report hash only after all docs are frozen; a report edit rewrites every manifest's report pin, while a README-only correction refreshes only that run manifest's README bytes/SHA-256 entry and leaves report pins untouched. Assert all pins agree with the committed report and grep that no previous report hash remains.
10. Screen text evidence with text/secret regexes; do not apply a text regex to PNG bytes. For binary screenshots, check only exact credential-literal bytes, then hash per file and reject duplicate hashes.
11. Treat a seal script as non-idempotent until proven otherwise: back up the target docs and evidence directory to scratch, then assert every line prefix and old string the script replaces occurs exactly once before its first write. One typo or one missing manifest key otherwise aborts only after earlier writes have landed. Preflight every edit anchor, including table prefixes, headings, stale hashes, env-literal checks and the payload file count; a half-applied batch must not be re-run blindly, so re-inspect the script anchors and apply only the remaining edits. If a preflight fails before any write, the backup stays intact; if it fails after writes, restore before retrying.
12. Secret screening must enumerate every env source the app and server use, not only the first file. If the first sweep finds zero secret-like values, record that and sweep the remaining env files; print only key names, value lengths and a secret-like tag, never values. Screen those literals across text and PNG bytes.
13. Manifest schemas drift across runs: accept the canonical key and any run-specific alias explicitly (for example `apk_sha256` or `device_verified_apk_sha256`), assert the expected build hash per manifest type, and never assume all manifests share identical keys.

## Report outline

1. Verdict and scope limit (hands-on vs release sign-off)
2. Device/environment and build provenance
3. QA-only deviations (local API URL, cleartext generated manifest, debug signing, ABI/minify)
4. Verification levels: source, automated/scripted, hands-on visual
5. Exercised matrix: screen, what was driven, result, evidence filenames
6. Findings ledger: P1/P2/P3, fixed/open, before/after evidence, root cause and fix path
7. Non-defects investigated and closed, with evidence
8. Untested areas and limitations
9. Before/after report: separate the measured baseline commit from the branch base and from the session start; if no pre-session frame set exists, say so and label the earliest pre-fix APK frames as the visual baseline. Do not present earlier branch work or pre-session changes as measured delta.
10. Evidence/cleanup and acceptance checklist

## Git hygiene

- Commit the source fix separately from the QA report/evidence. Stage explicit paths (`git add <source files>`, then `git add docs/...`), never `git add -A`.
- Do not push or merge QA branches unless the user explicitly authorizes it. Do not include generated QA-only build directories.
- When the user authorizes publishing, push explicit refspecs without force and update every branch the PR depends on (QA branch and PR head) to the same commit. Verify with `git ls-remote`, then require the PR head to match, mergeability to settle, and the paginated PR file list to contain every path from the new commit range.
- When adding to an existing PR, expected PR file growth is the previous PR file count plus newly added files only; modified files already in the PR are not new entries. Assert the new-file count and that every path in the new commit range is in the paginated PR file list rather than a guessed total.
- If hosted checks are blocked or the workflow exists only on a fork branch the base PR cannot see, report that as a CI gap; do not call the workflow green or imply the PR has checks.