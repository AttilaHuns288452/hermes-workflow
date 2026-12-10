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
6. **Instruction files under the write guard stay untouched when approval is unavailable.** A write prompt that times out is a refusal; do not retry it or route around it. Keep the proposed text in the audit report and under `~/.hermes/archive/`, and list the file as blocked for the owner to apply.
7. **Bulk memory rewrite: move, do not overwrite.** `write_file` refuses `MEMORY.md` without a full read in that task. Move the old file to `MEMORY.md.pre-trim-<stamp>`, copy the staged file into place, `chmod 600`, then verify with `hermes prompt-size --json` (`memory.chars`) and an identifier diff: extract `[A-Za-z0-9_][A-Za-z0-9_.:/-]{5,}` from old and new; every live path, service, port, cron id and function name must survive in memory, a runbook skill, or the archive.
8. **Duplicate MCP processes are per-profile, not a singleton bug.** Each profile is its own `HERMES_HOME` and pre-warms its own servers even with zero sessions (measured: 5x pagecast, 4x codegraph, 3x llmquant on one gateway, about 2.1 GB RSS). Settle identity with `tr '\0' '\n' < /proc/<pid>/environ | grep HERMES_HOME`, then remove the server from the profiles that do not need it. Do not hunt for a missing lock.
9. **One verification per change.** `prompt-size`, `config get`, `mcp list`, a real service probe, `PRAGMA quick_check`, `git status`, `df -h`. Report the measured before/after; "applied" is not evidence.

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
