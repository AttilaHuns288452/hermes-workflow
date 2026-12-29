# /decide Full Routing Tables (On-Demand Reference)

> Moved verbatim from `decide/SKILL.md` on 2026-12-27 so the auto-loaded
> `decide/SKILL.md` stays lean (~2.5 KB) via `skills.auto_load`.
> Load this file for Tier 3 orchestration, full MCP/plugin tables, and ECC routes.

# /decide — Capability Router

> **Structure (2026-09-16 rewrite):** this skill is a *policy*, not a database. It contains no model names, no MCP counts, no paths that the live system doesn't confirm. Environmental truth lives in: `config.yaml` (models/providers), `hermes mcp list` (MCPs), `skills_list` (skills), live probing (binaries/files/keys). If this file and live state disagree, live state wins — and patch this file to match.

> **Full pipeline:** the 12-step routing procedure — tier classification, scope discipline, enforced rules, verification table, anti-stall — lives in `references/pipeline.md`. Load it for Tier 2/3 or ambiguous routing; Tier 1 never needs it.

## The Routing Chain

**TIER GATE (hard):** orchestration must scale with task complexity (tier from SOUL Step 0 / `task_tier`). Complexity budget — Tier 1: <=1 skill, no composition, no preloading, no research, no delegation, verify only the specific change; Tier 2: few directly relevant skills, limited composition, targeted verification; Tier 3: full orchestration subject to relevance. The user's explicit scope outranks everything below; "only fix X" is authoritative.

```
USER REQUEST
  → TIER (hard gate: orchestration scales with task complexity; tier from task_tier / SOUL Step 0)
  → INTENT (the user's stated request IS the intended scope — broaden only with concrete evidence it cannot be completed as stated)
  → CAPABILITY CLASS (one of seven, below)
  → SKILL SHORTLIST (primary → secondary → fallback; ≤3, verified names)
  → AVAILABILITY CHECK (probe before use)
  → EXECUTION (direct tool | MCP | skill | delegate_task)
  → VERIFICATION (per output type — table below)
  → RECOVERY (ladder below, on failure)
  → MEMORY (durable facts only → memory tool; everything else → session state)
```

## The Seven Capability Classes

| Class | Signals | Primary skills (verify resolve before first use) |
|---|---|---|
| **code** | build/fix/refactor/debug/implement, PRs, tests, architecture, database/API work, auth/payments/security, production deploy, reliability, performance, incident debugging | `software-engineering` (universal production-grade method — load for ANY substantial or high-risk engineering work, composes with the project skill), then `code-review`, `software-development/security-review`, `simplify`, `red-green-refactor`, `four-phase-debugging` |
| **design** | UI/UX/visual/brand/style, landing pages, components | OpenDesign (`open-design-ade`, web UI on localhost:7456 — probe; app must be running) is the standing first choice for design work, then `impeccable` (full design workflow), brand kit (`<brand>-ui-skills` or `od-<brand>`), bare style name (`glassmorphism`…) — `creative` is the generic fallback |
| **research** | search/look up/compare/cite, current events, papers | builtin `web_search` (quick) → `firecrawl` leaves (`firecrawl-search/scrape/deep-research`) → `scrapling` (fallback) |
| **ops/system** | system state, disk, installs, cron, services, backups | `devops` leaves (`docker-management`, `devops/backup-verification`…), `workflow/hermes-backup-workflow`, `hermes-kanban-setup` |
| **media** | images, video, audio, TTS, documents | `video-ad-production` (Workflow D, `produce_video_ad.py`), `hyperframes`/`media/openmontage-production`/`ad-creative-video` (video), `sensenova-image-gen` (images), `media` leaves (audio), `productivity` leaves (docx/pdf/pptx) |
| **data** | analysis, market data, notebooks, finance | `data-science` leaves, `llmquant-*` (finance routes here + `llmquant-data` MCP), `note-taking` leaves |
| **hermes-internal** | config, skills, MCPs, gateway, profiles, cron | `hermes-agent` skill (always first), `subagent-delegation`, `workflow` leaves |
| **startup-os** | multi-department startup launch, PRD, campaigns, CRM, KPIs | `startup-orchestrator` (Workflow A), `product-validation-prd`, `campaign-execution` (Workflow B), `customer-acquisition-crm` (Workflow C), `startup-operations` |

**Routing discipline:**
- **Engineering work composes two layers:** `software-engineering` (generic production method: correctness, state, concurrency, security, reliability, ops) + the project-specific skill (schema, routes, business rules). Both load together; the universal skill never overrides project rules. Trivial edits (copy, styling, one-liners) skip the universal skill — its risk tiers govern how much rigor to apply.
- Verify before `skill_view`: confirm the name resolves BY NAME in `skills_list` (or `~/.hermes/scripts/reference_find.py "<name>"`). Do NOT probe directories — skills nest up to two levels (`devops/docker-management`), so path checks (`ls ~/.hermes/skills/<name>`) false-MISSING skills that resolve fine by name. Same name on two SKILL.md files = collision: use the path-qualified form `<dir>/<name>/SKILL.md`.
- Two skills overlap → activate both ONLY if the task genuinely needs both; otherwise load the more specific one. No skill matches → `python3 ~/.hermes/scripts/reference_find.py "<query>"` (TF-IDF over the reference library, sub-second) → closest class, flag the gap.
- Ambiguous intent → assume, state in one line, proceed. Genuinely ambiguous AND consequential → one batched clarifying question.
- Pre-load a second-step skill ONLY for Tier 2+ when the next step is highly predictable and directly required (feature work → code-review will follow). Tier 1 never preloads.
- **Re-route at every phase boundary; a long session is not one task.** Fixing a bug, then redesigning the page, then auditing it are three capability classes, and the skill that governed turn 1 does not cover turn 30. When the work shifts (code → design → QA → content), run the shortlist again before the next edit. Long sessions fail this way: the opening request is routed correctly, then thirty turns later the design work has happened with no design skill loaded and the user has to ask for it. If you cannot name the skill currently governing the task, you have drifted — re-route before acting.
- **A class of work has a standing skill even when the request looks like a one-off edit.** "Make it look better", "audit the UI", "review the design" are the design and QA classes, not ad-hoc tweaks: load the class skill FIRST (design → `impeccable` and its mandated two-agent critique + detector; visual/UI QA → `webapp-release-qa`), because those skills carry the procedure and the verification gates that stop the work from being a pile of guessed CSS changes. Reading the skill after the user complains about missing skills is a routing failure, not diligence.

**Composition (multi-skill chains):** `decide` composes workflows, not single picks. Composition is demand-driven and tier-gated: Tier 1 never composes (0-1 skills, no chain); Tier 2 composes only what the implementation actually requires; Tier 3 may chain full workflows. Derive the chain from the actual request; never force steps the task doesn't need. Pre-load the next step only when the chain is active (Tier 2+, highly predictable, directly required); verify each step at the depth its tier demands (Tier 1/2: the affected behavior only), iterate per the Recovery ladder when verification fails. Standard chains:
- Research: `web_search` → `firecrawl` leaves → verify + cite → summarize
- Code: inspect (CodeGraph) → `software-engineering` + project skill → implement → test → `code-review`
- Repo change: inspect architecture → pick relevant skills → modify → test → review
- Long-running: plan → execute → checkpoint (kanban card / CHECKPOINT.md) → verify → continue
- External tool: select MCP → `hermes mcp list` probe → execute → inspect result → validate
Derive the chain from the actual request; never force steps the task doesn't need.

## MCP Routing (enabled servers only — probe `hermes mcp list` first)

Installed ≠ utilized. Match the request to a server before falling back to shell/web:

| Need | Server | Notes |
|---|---|---|
| Repo/code location, call graphs | `codegraph` | probe before broad grep in `~/Documents/Projects/` |
| Postgres/Supabase data, migrations, edge functions | `supabase` | live SQL, deploy_edge_function |
| Deploys, env vars, deployment status | `vercel` | prefer over manual dashboard work |
| Web search/scrape/crawl/deep research | `firecrawl` | rich crawl/scrape; `tinyfish` is the configured `web.search_backend` / `web.extract_backend` |
| 3D modeling, renders, scene scripting | `blender` | headless renders: NVIDIA offload, never via MCP for long renders |
| Cisco labs, IOS config, topology | `packet-tracer` | GUI names + CLI abbrevs |
| Binary/APK/firmware reverse engineering | `rea` | open_binary first |
| Audio analysis, SFX generation, mix critique | `earshot` | |
| Browser-recorded UI flows, demo video | `pagecast` | |
| Market/ETF/macro/SEC/prediction data | `llmquant-data` | 0-credit research only |
| Isolated Docker execution, sandboxed agent code | `opensandbox` | the 4GB worker cgroup still applies outside the sandbox |
| Binary/APK/firmware toolchain (Ghidra, jadx, apktool) | `craft-anything` | deep_mode must be on; always close `web-site-open` sessions |
| Hosted browser automation, authenticated web agents | `tinyfish` plugin | `web_search`/`web_extract` use native TinyFish; `tinyfish_agent` + saved profiles handle interactive sites (root duplicate `tinyfish` MCP disabled) |
| Semantic Python/TS navigation, rename & diagnostics | `omh-lsp` + native LSP | `lsp_definition`, `lsp_references`, `lsp_rename`, `lsp_diagnostics` (uses installed `pyright`, `typescript-language-server`, `yaml-language-server`) |
| Security scan, diff review & threat modeling | `hermes-security` | `security_scan_start` / `security_scan_get` |
| User's live logged-in browser tabs | `hermes-browser-extension` | reuse authenticated sessions instead of anonymous Chromium |
| GPU jobs >4 GB VRAM | `hermes-colab` | `colab_doctor` / `colab_run` offload |
| Standing teammate roster & Kanban chains | `hermes-teammates` | `teammates_roster`, `kanban_*` |
| Dependency/call graph, PR impact | `codegraph` | replaces the retired graphify route |
| Video library search, clips, subtitles, live streams (`research`) | `videodb` | profile-scoped OAuth MCP (117 tools) |
| Google Flow video ads (`default`) | `flow` | local stdio MCP (`flow-mcp`, exposed in `platform_toolsets.cli`) |
| Tripo 3D asset generation (`default`) | `tripo` | plugin MCP (26 tools, uses `TRIPO_API_KEY`, exposed in `platform_toolsets.cli`) |

Group chat room operations use the `workflow/hermes-group-chat-rooms` skill (storage layer, auth-gated), not an MCP.

Disabled servers (`21st`, `agentmemory`, `clawlink`, `demosmith`, `figma`, `figma-dev`, `flowbite`, `graphify`, `opendesign`, `roblox_studio`, `sculta`, `stripe`, `tinyfish` duplicate MCP, `twelve-data`, `vscode`, `artemis`) are NOT routes — do not plan around them.

## Availability Check (Rule 3 — universal)

A name in documentation is a hypothesis. Before relying on any dependency:
- binary: `command -v <tool>` · file/key: `test -f <path>` · MCP: `hermes mcp list` (never route to a disabled/degraded server) · tool: `tool_search` before declaring a capability missing · model/provider: `config.yaml`.
- Missing dependency = fallback trigger, not a violation. Record the gap once, take the sanctioned fallback, move on.
- Profile-gated tools (kanban orchestrator tools, vision, desktop panes) may not exist in the current session — probe or degrade instead of hunting.

## Delegation

Config (`config.yaml`: `delegation.model`) defines the delegate model — never name it here. Full patterns: `subagent-delegation` skill.

- **Delegate:** substantial implementation (features, refactors, multi-file edits, builds), parallelizable independent work (batch `delegate_task(tasks=[...])`), anything touching `~/Documents/Projects/` product code.
- **Pass `profile:` on specialist tasks:** route via `profile:` (`engineering`, `qa`, `designer`, `research`, `documents`, `finance`, `trading`, `marketing`, `sales`, `channel`, `learning`) instead of leaving `profile` unset; omit it only for tiny generic helpers.
- **Direct is fine:** ≤3-line diffs, bounded one-off ops, Hermes-internal maintenance, when delegation overhead exceeds the work.
- **Children need decision-complete briefs:** goal, success criteria, interfaces, edge cases, test criteria — and sectioned-write instructions for large single files (children can time out writing one huge file).
- **Read-only subagents** (exploration/planning) get read-only instructions verbatim; a planning subagent that edits has escaped its contract.
- **Mandatory read-back on completion:** never relay a child's "done" as success. Verify actual output (files exist, tests/build pass, state changed), then report. For substantial Tier-3 work, `hermes verify <project>` records evidence.
- **Negative claims get the same read-back:** a child's "X is unset / missing / not installed" is one probe of one layer. Confirm the other layers before acting on the absence — shell env vs `.env` vs `hermes auth list` for credentials, `command -v` vs absolute install paths for binaries. Most subagent "capability is missing" reports are layer mistakes, not facts.

## ECC Specialist Library

64 specialist agents (reviewers, resolvers, architects per language/stack) exist at `~/Documents/SkillReferences/ECC/agents/*.md` — a library, NOT active routing. When a request clearly needs a specialist (e.g. django/rust/kotlin review, build-error resolution):
1. `ls ~/Documents/SkillReferences/ECC/agents/ | grep -i <domain>` → pick the matching specialist
2. Read its `.md`, fold its instructions into a `delegate_task` brief
3. Verify the result per the Verification table

## ECC skill routes (261-skill external library, ~12% loaded)

Measured top path-confirmed ECC loads: browser-qa 55, production-audit 19, accessibility 17, frontend-patterns 12, codebase-onboarding 9, ui-demo 7, e2e-testing 7, agent-architecture-audit 6. When the request fits a class below, `skill_view` the exact ECC name instead of improvising:

| Request class | Load these ECC skills (exact names) |
|---|---|
| UI / accessibility review | `accessibility`, `frontend-a11y`, `frontend-design-direction`, `design-system`, `frontend-patterns`, `make-interfaces-feel-better` |
| Web / mobile QA, browser verification | `browser-qa`, `e2e-testing`, `ui-demo` |
| Production-readiness / repo / architecture audit | `production-audit`, `codebase-onboarding`, `workspace-surface-audit`, `agent-architecture-audit` |
| Quality loops, evals, self-check | `verification-loop`, `agent-eval` |

Avoid the 3 shadowed names (`database-migrations`, `security-review`, `react-performance`): local copies win over the ECC versions. ECC agents (64 `.md` prompts) route through `ecc-bridge`; the full list lives in its SKILL.md. For ECC-wide structure/questions, `ecc-guide`. Do not bulk-import ECC.

## Verification (per output type — no "done" without it)

| Output | Verify |
|---|---|
| Code | run test/build/check + inspect resulting state |
| Delegated work | read back actual output; `hermes verify` for Tier 3 |
| Visual | render + vision check |
| Research | sources cross-checked; every external claim cited at the claim site; conflicts stated, never averaged |
| Deploy | production behavior check |
| File op | reopen/inspect |
| MCP-dependent task | server healthy in `hermes mcp list` before starting |

## Recovery Ladder (on any failure)

```
RETRY (once, if plausibly transient)
→ DIAGNOSE (read the actual error; fix root cause over symptom — e.g. "not initialized" → run init)
→ ALTERNATIVE TOOL (same capability, different mechanism)
→ ALTERNATIVE SKILL (next name on the shortlist)
→ ALTERNATIVE MODEL (config fallback_providers; for delegation, split into smaller briefs)
→ DEGRADE (deliver partial result, state what's missing)
→ REPORT (honest blocker + what was tried)
```

**No-progress gate:** Never repeat an identical tool call after it returns the same result. Change the arguments, change the tool, or proceed with the evidence already returned. A loop warning is a diagnosis signal, not a reason to retry; after one warning, switch strategy immediately. For session recovery, use a targeted `session_search(query=...)`, then `session_search(session_id=..., around_message_id=...)` to read the relevant window instead of browsing recent sessions repeatedly.

Framework guardrails (tool-loop warnings, watchdogs, fallback providers) handle the mechanical layer — connect to them, never build parallel recovery infrastructure.

## Memory Policy

Durable user/context facts → `memory` tool (declarative, compact). Everything else → session state / kanban / session_search. Reference-material discovery → `python3 ~/.hermes/scripts/lightrag_find.py "<query>"` (BM25 name lookup) or `python3 ~/.hermes/scripts/lightrag_hermes.py ask "<question>"` (LightRAG knowledge graph, semantic/cross-skill). Never treat in-RAM state as persistent.

## Token Discipline (Rule 1)

Reading code under `~/Documents/Projects/` → probe CodeGraph first (`mcp__codegraph__codegraph_explore` with `projectPath`, or CLI `codegraph query`). `read_file` is last resort for project code. Exception: `~/.hermes/` and `~/.config/` system/config files — no probe needed. CodeGraph MCP for structural graph questions. Discovery is indexed across the board: skills/references → `python3 ~/.hermes/scripts/lightrag_find.py "<query>"` or `reference_find.py`; past context → `session_search`. Prefer one targeted index query over broad grep/find sweeps — wandering search sessions cost more than the reads they avoid and make small tasks feel big.

**RAG before skill_view (measurable, do this every session):** `lightrag_find.py` returns the top-5 skill *paths* in 0.3s for ~100 tokens; one full SKILL.md body costs 2K-6K tokens. Query the index first, then open only the one or two paths it names. Use `lightrag_hermes.py ask` for a semantic cross-skill question the path list cannot answer. This ordering is the single largest per-turn saving available, and the indexes are kept current automatically (cron `d41d3840aec4`, 03:00: CodeGraph sync/init → `index-skills` → orphan purge → state reconcile).

## Self-Correction

Wrong routing outcome → record what should have been selected → patch this file → tell the user. Update this file when: a new integration lands, a routing pattern proves wrong, a route target dies. Never add content that live state can answer.
