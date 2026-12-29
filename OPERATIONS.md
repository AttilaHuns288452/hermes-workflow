# Operating measurement: does the install actually do the work?

A Hermes install can look healthy and still be unable to act. Every check passes, the gateway is up, the MCP servers connect, and the model still never sees a tool. This document covers the measurement layer that catches that class of failure, plus the one configuration trap that caused it.

Everything here is three stdlib scripts. No service, no dashboard, no dependency.

| Script | Question it answers | Output |
|---|---|---|
| `scripts/bench_ops.py` | can the install complete each class of task | `~/.hermes/bench/ops_<ts>.jsonl` |
| `scripts/check_ops_health.py` | what is failing right now, and was it already recorded | `~/.hermes/ops-failures.jsonl` |
| `scripts/ops_rollup.py` | where did tokens, sessions and cron runs go | stdout + `~/.hermes/ops-report.md` |

## 1. The trap: healthy servers the model cannot call

If you set `platform_toolsets.<platform>` in `config.yaml`, **the MCP server names in that list become an allowlist.** A server that is configured, enabled and connecting will still be absent from the model's tool registry when its name is not in the list.

A real install hit this: 12 MCP servers configured, 12 connecting, **1 exposed**. Supabase, Vercel, Firecrawl, Blender, Packet Tracer, REA, Earshot, OpenSandbox, Pagecast and TinyFish were dead weight in every conversation, and no health check reported it, because transport health and tool availability are different layers.

Fix: name every server you want in that platform's list (or drop the list to fall back to defaults, if your version does that).

Verify from a cold session, never from your current one. The running agent's tool schema was built at session start, so an in-session probe can be stale:

```bash
hermes -z "List every mcp__ tool name you have available. Reply with only the names."
python3 ~/.hermes/scripts/bench_ops.py run --only codebase_exploration   # touches a real tool
```

Rule to keep: **transport health is not tool availability.** If you only ever check `hermes mcp list`, you are checking the wrong layer.

## 2. The benchmark

12 task classes, one run each, through the real one-shot path with tools enabled. Each task builds its own fixture, and the check is computed by the script: exact match, required substrings, or a program the harness executes. Nothing is graded by a model.

Categories: simple reasoning, file inspection, documentation research, multi-source research, codebase exploration, routine coding, complex debugging, multi-agent delegation, financial analysis, knowledge retrieval, multi-step automation, error recovery.

```bash
python3 scripts/bench_ops.py selfcheck        # verify the graders first
python3 scripts/bench_ops.py run              # all 12
python3 scripts/bench_ops.py run --only routine_coding,complex_debugging
python3 scripts/bench_ops.py run --model glm-5.3-flash   # pin a model for comparison
```

Recorded per task: wall time, fresh input tokens, cache-read tokens, output tokens, message count, tool calls, the model that actually served it, and the verdict with its reason.

Reference run on one workstation (12/12 pass, 210 s total, median 15.9 s, 23 tool calls) is a **baseline**, not a score. Re-run yours; the numbers depend on model, hardware and profile.

### Compare models with it, and do not trust the catalog

Same harness, same 12 classes, one model pinned per run:

| Model | Pass | Total wall | Fresh input | Cache read | Output |
|---|---|---|---|---|---|
| `deepseek-v4.1-flash` | 12/12 | 210 s | 161,240 | 1,296,768 | 4,493 |
| `glm-5.3-flash` | 12/12 | 228 s | 384,372 | 919,360 | 2,312 |
| `glm-5.4` | 12/12 | 436 s | 498,118 | 755,456 | 11,641 |
| a listed-but-dead model | 1/5 | 25 s | 0 | 0 | 0 |

Two lessons that generalize:

- **Cache ratio is the cost story.** The fixed system prompt is tens of thousands of tokens on every turn. The model that had it served from cache spent 161k fresh input where a peer spent 498k, for identical completion.
- **Never route to a model because `/models` lists it.** One listed model returned 0 input and 0 output tokens on every call, dead in about 4 seconds. Send one real completion before trusting a catalog entry.

## 2b. Are all agents callable, and can they act?

A profile can answer and still be unable to use a tool. `check_agent_readiness.py` proves both: it reads every profile's config, then runs one real one-shot under each profile's own `HERMES_HOME` and reports the model that answered and how many `mcp__` tools the agent can actually see.

```bash
python3 scripts/check_agent_readiness.py            # all agents, live probes
python3 scripts/check_agent_readiness.py --config   # config only, no model calls
python3 scripts/check_agent_readiness.py --only qa,engineering
```

It exits 1 on an uncallable agent or a role missing a capability its job needs, and prints the gap by name. Grants are ordinary config changes, so the orchestrator can fix a gap instead of reassigning work:

```bash
HERMES_HOME=~/.hermes/profiles/trading hermes config set mcp_servers.codegraph \
  '{"command":"codegraph","args":["serve","--mcp"],"enabled":true,"connect_timeout":60,"timeout":120}'
HERMES_HOME=~/.hermes/profiles/trading hermes mcp list | grep codegraph
```

Callable is still not the same as capable. For role-critical tools, make the agent *use* one and check the artifact: a written file, a returned symbol, a saved image.

## 3. The failure ledger

`check_ops_health.py` derives failures from records the system already writes: cron executions and open incidents, delegation states, `ERROR`/`CRITICAL` log lines, disk, and `state.db` size. It does not ask an agent to self-report.

Each finding gets a fingerprint (component + normalized detail) so re-runs do not duplicate the same incident, and a keyword class (`model`, `mcp`, `plugin`, `skill`, `routing`, `infra`, `external`, `unknown`) that is explicitly a heuristic.

```bash
python3 scripts/check_ops_health.py            # report + append new findings
python3 scripts/check_ops_health.py --dry-run  # report only
python3 scripts/check_ops_health.py --json     # for machines
```

Exit code is 1 only on a hard threshold (disk under 10 percent free, `state.db` over 4 GB), so it can gate a cron job without crying wolf.

Warnings are excluded on purpose. A config warning that repeats on every session is noise, and a ledger full of noise gets ignored exactly when it matters.

## 4. The rollup

```bash
python3 scripts/ops_rollup.py --hours 24
```

Load by session source, models in use, delegation outcomes, cron status counts, failures by class, disk free, database size. Billed cost is reported as recorded: on a flat-rate plan it reads zero, and the honest currency is tokens.

## 5. The rule that matters most

**A check is a claim until the check itself has been verified.**

While building this, three of the first five benchmark "failures" were bugs in the grading code, not in the install: the harness looked in the wrong directory, bound a loop variable late so it pointed at another task's folder, and demanded a word the prompt never asked for. The work had been done correctly every time.

That is the same failure shape as the MCP trap: a green light that measures the wrong layer. Hence `bench_ops.py selfcheck`, and hence this rule:

- grade what the prompt asked for, not what you expect the answer to be
- if a criterion needs a model to judge it, it is an opinion, not a benchmark
- compare runs by task id, never by total; one class regressing while another improves is normal
- read the failing answer before believing the verdict

## 6. What this does not measure

Long-horizon coherence, taste, correctness on ambiguous briefs, and per-tool latency inside a turn. The suite separates cost, latency and verbosity between models; it saturates at 12/12 for every usable one, so it cannot rank reasoning quality. Instrumenting per-tool success and latency means changing the tool executor (or using an optional plugin/tracing layer such as the Gen-3 control plane documented in [`NEXUS.md`](NEXUS.md) for per-tool latency hooks, OpenTelemetry/Arize Phoenix spans, and DuckDB full-corpus analytics).
