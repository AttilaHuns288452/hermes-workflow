# Deep audit and applying an approved plan

Depth for the person-driven audit. The weekly cron audit does not need this file.

## Parallel deep audit

For a full-ecosystem audit with a person waiting, fan out one read-only investigator per subsystem: core/model routing, instructions, MCP, skills, memory, delegation, cron, security, host, backup. Ten is a workable batch on a cheap delegation model.

- Each brief must be self-contained: exact paths, what to measure, the output path under a shared scratch dir, and a cap on the returned summary (<=400 words). Children know nothing of the conversation.
- Require a full report file per investigator plus a short summary, and read the files yourself. A child's summary can be stale, and two children can contradict each other on the same fact.
- Re-verify every load-bearing number in the parent: `dbstat` sizes, row counts, config values, process identity via `/proc/<pid>/environ`, journal lines. The parent owns the conclusion; a child's "verified" is a claim.
- The orchestrator does the synthesis and the architectural calls; investigators do the reading. That keeps the context clean and the cost down.

## Applying an approved plan

When the person says "do it all", execute the whole plan in one pass, in dependency order, with a rollback point first.

1. **Snapshot before touching anything.** Copy `config.yaml`, `SOUL.md`, `MEMORY.md`/`USER.md`, every script you will edit, and every profile `config.yaml` into `~/.hermes/archive/apply-<stamp>/`. Record `hermes prompt-size --json` and `df -h /` so the report can quote before/after.
2. **Deletions run before gates.** Disk cleanup and provider/server removals go FIRST. Raising the approval gate earlier makes your own cleanup commands prompt or stall mid-plan.
3. **Structural YAML edits need a round-trip, not `config set`.** `patch`/`write_file` refuse `config.yaml`; `hermes config set` is fine for one key but impractical for removing provider blocks, adding a 150-item `tools.exclude`, or pinning 14 aux slots. Load and dump with `ruamel.yaml` (`preserve_quotes=True`, wide `yaml.width`) from the system `python3` or the execute_code kernel (the generation venv lacks ruamel). Back up, dump, reload with `yaml.safe_load`, assert every changed key.
4. **Valid approval modes are `manual | smart | off`.** There is no `ask` or `auto`. `smart` auto-approves low-risk commands and prompts on risky ones. `approvals.deny` globs run before the mode, so they still apply at `off`; use that list to block container escapes, host-namespace entry, raw-device writes and filesystem creation rather than re-enabling global prompts.
5. **`agent.reasoning_effort` is real even when the CLI denies it.** `hermes config get agent.reasoning_effort` prints "not a recognized config key", but `hermes_constants.resolve_reasoning_config` reads it at runtime. The ladder clamps (`ultra` becomes `max` on models that publish only none/low/high/max). Set `high` and note the CLI warning as a schema gap, not a no-op.
6. **Instruction files under the write guard stay untouched when approval is unavailable.** A write prompt that times out is a refusal; do not retry it or route around it. Keep the proposed text in the audit report and under `~/.hermes/archive/`, and list the file as blocked for the owner to apply. The same goes for a `clarify` approval question that times out: a silent user is not consent. Leave the gated wave unapplied, list every pending item with its exact change, and re-ask at the end of the report.
7. **Bulk memory rewrite: move, do not overwrite.** `write_file` refuses `MEMORY.md` without a full read in that task. Move the old file to `MEMORY.md.pre-trim-<stamp>`, copy the staged file into place, `chmod 600`, then verify with `hermes prompt-size --json` (`memory.chars`) and an identifier diff: extract `[A-Za-z0-9_][A-Za-z0-9_.:/-]{5,}` from old and new; every live path, service, port, cron id and function name must survive in memory, a runbook skill, or the archive.
8. **Duplicate MCP processes are per-profile, not a singleton bug.** Each profile is its own `HERMES_HOME` and pre-warms its own servers even with zero sessions (measured: 5x pagecast, 4x codegraph, 3x llmquant on one gateway, about 2.1 GB RSS). Settle identity with `tr '\0' '\n' < /proc/<pid>/environ | grep HERMES_HOME`, then remove the server from the profiles that do not need it. Do not hunt for a missing lock.
9. **One verification per change.** `prompt-size`, `config get`, `mcp list`, a real service probe, `PRAGMA quick_check`, `git status`, `df -h`. Report the measured before/after; "applied" is not evidence.

## After the apply: proving a restart-gated change is live

Config, approval-mode, MCP-trust, provider and profile edits are staged on disk; the running gateway keeps its old memory until it relaunches. A drain-and-relaunch is asynchronous, so the apply turn usually ends with the change staged and the old PID still serving. Say that plainly in the report (`staged, awaiting relaunch`) instead of calling the mission done.

- Acceptance requires a fresh process: MainPID changed and started AFTER the newest edited config mtime, unit `active/running`, `restart_requested=false`, plus the verifier re-run to exit 0. Only then flip the verdict.
- Keep acceptance in one script that prints a `key=value` line per assertion and a final `verdict=` line, and tee its output to scratch. Re-running that same script is how a resumed session proves the live state without re-deriving every check. Check `/proc/<pid>/environ` only for keys the change touched; the gateway snapshots env at start.
- Do not treat a reload command's exit 0, or a config file that reads correctly, as the change being live (see `ecosystem-runbook` → recovery for the drain semantics).

## After the apply: re-sweep what drifted back

Restarts, migrations and desktop toggles re-write values the mission just fixed, so the acceptance pass re-checks them instead of trusting the earlier apply's write.

- `hermes config get approvals.mode` — a restart or a YOLO-style toggle can persist it back to `off` after a mission restored it. Diff against the backups: `for f in ~/.hermes/config.yaml.bak*; do printf '%s ' "$(basename "$f")"; grep -A2 '^approvals:' "$f" | grep -m1 'mode:'; done`.
- Identity and prompt files must not be world-writable: `find ~/.hermes -maxdepth 3 \( -name SOUL.md -o -name config.yaml -o -name MEMORY.md -o -name USER.md \) -printf '%m %U:%G %p\n'`. Profile `SOUL.md` files have been found at 0777 while every `config.yaml` was 0600; chmod 600 the identity files.
- Coding-CLI configs under `~/.config/<tool>/` are outside the Hermes 0600 net: check `stat -c '%a %n'` and scan for a literal key (an `apiKey` whose value does not start with `{env:`). A 0664 file holding a hardcoded key needs chmod 600 and the owner told to rotate the key; print only lengths during the audit, never the value.

## Root fixes are not profile fixes

Each profile is its own HERMES_HOME with its own `config.yaml`, `SOUL.md`, `skills/` and `mcp_servers`. A pass that only repairs the root leaves every specialist profile behind, and the mission is not complete until the parity gap is closed or explicitly waived by the owner. Sweep all profiles and quote the counts (`scripts/profile_parity_sweep.sh` does this read-only):

- `HERMES_HOME=~/.hermes/profiles/<p> hermes config get approvals.deny --json` returning `[]` means no hard deny list; confirm with `HERMES_HOME=... hermes approvals test "docker exec ls"` (allow = blocker).
- `grep -c 'trust:' ~/.hermes/profiles/*/config.yaml` at zero means profile-scoped MCP servers default to `full` trust.
- `grep -rl 'requires_toolsets: \[terminal, files\]' ~/.hermes/profiles/*/skills --include=SKILL.md`: `files` is not a valid toolset, so those copies are hidden from that profile's catalog while root shows the skill fine; the canonical value is `[terminal, file]`.
- For a skill present in root, list the profiles that have no directory for it.
- `find ~/.hermes -maxdepth 3 -name SOUL.md -printf '%m %p\n'`: any `777` identity file is a local persistence risk.

Report the remaining blockers as a count table in the consolidated status, and never label a root-only repair as completed remediation.

### Applying and proving a parity wave

Order: back up every file the wave will touch into one directory (`~/.hermes/backups/<wave>-<stamp>/`, dir 0700, files 0600) with a `wave-manifest.json` recording path, before/after sha256 and before/after mode per file, then edit, then prove. The manifest is what the Before -> After rows are generated from, so no number is retyped from memory.

Prove the wave with independent reads, not with the edit script's own log:

- **Per-profile config validity:** loop `for p in ~/.hermes/profiles/*/config.yaml; do HERMES_HOME="$(dirname "$p")" hermes config check >/dev/null || echo FAIL:$p; done`, plus `env -u HERMES_HOME hermes config check` for root.
- **The deny rule actually fires:** `HERMES_HOME=... hermes approvals test --json -- docker exec placeholder true` prints `"verdict": "user-deny"`, `"rule": "docker exec*"`. A pattern present in YAML proves storage only; the dry-run verdict proves enforcement. Pair it with a benign command (`hermes approvals test --json -- ls`) that still reads allow, so a deny-everything regression cannot pass as success.
- **Counts as key=value assertions:** parse each profile `config.yaml` with `yaml.safe_load` and print `deny_empty`, `mcp_trust_missing`, `soul_777`, `soul_group_write`, stale `[terminal, files]` copies, and skill-coverage counts. Every gap count must be 0 (or the code count must equal the profile total). Then re-run the gateway acceptance verifier for the live side.

## Resuming or closing out a staged mission

"Was that session completed, and what were the before/after changes?" is answered from live evidence, not from the earlier report.

1. Recover the earlier plan and its acceptance list from the session record (session_search by the session id) and any snapshot/backup it took.
2. Run the acceptance verifier against the live system NOW. A verdict written mid-drain reads BLOCKED and can be hours stale; the process may have relaunched since.
3. Fix stale reports in place, never with an appended "UPDATE:" line. Put a short `Current verdict` block at the top of each affected report, and mark the old verdict lines as superseded inside their own sentence (`Historical verdict (superseded): ...`) so a grep for `BLOCKED` or `PENDING` lands on the label. Sweep trailing conditional sentences too: "no claim of full completion is valid until the relaunch passes" is false once it passed, so replace it with an acceptance note.
4. Sweep residual tables row by row: a RESOLVED row carries the new PID, timestamp and exit code as evidence and its next-action column reads None. Keep a `snapshot values stale` note only for reports whose conclusions still hold and whose stale parts are time-bound metrics. After editing any verdict paragraph, grep the whole file for the old PID, old score and old open-blocker count: the same stale fact usually sits in a later bullet list and table row the first patch did not touch, and a half-updated report reads as two contradictory verdicts.
5. **Reconcile against the independent QA verdict; do not average it.** Quote the reviewer's own verdict line and blocker counts. If the QA report publishes per-category scores but no total, do not invent a rolled-up percentage in the status doc. When the consolidated status and the reviewer disagree, re-probe and let live evidence decide, then delete the stale claim from the status file.
6. Answer with the verdict first (completed or not, verifier exit code, new PID), then a Before → After table with one row per changed area (activation, approvals, trust, routing/fallback, permissions, services, backup reliability, limits, catalog fixes, schedule decisions), then a short list of what was deliberately NOT changed and why. State that "complete" means the approved remediation scope, not every item an audit could raise.

## Deep audit report shape

When the person asks for an enterprise-grade audit rather than the weekly check, deliver these ten sections:

1. Executive summary: architecture assessment, strengths, critical weaknesses, biggest inefficiencies
2. Complete system inventory: paths, versions, counts, status
3. Component-by-component findings: core, instructions, MCP, skills, memory, delegation, model routing, cron, security, host, backup. Each with current state, evidence, severity, recommendation
4. Subagent delegation audit
5. Model and cost optimisation, measured, with no invented savings
6. Security and reliability: confirmed problems vs potential risks, by severity
7. Recommended architecture
8. Prioritised action plan: P0-P3, each with complexity, impact, dependency, rollback
9. Proposed config and instruction changes: exact paths and patches, not applied
10. Final assessment: direct answers to the owner's questions

Label every finding VERIFIED / LIKELY / POTENTIAL / RECOMMENDATION / NOT VERIFIED, cite file paths and command output, and never invent a metric.
