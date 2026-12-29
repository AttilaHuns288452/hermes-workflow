<div align="center">

# 🧞 Hermes Workflow

**A clean, portable copy of my [Hermes Agent](https://hermes-agent.nousresearch.com) workflow: 573 active skills across 44 categories, `/decide` routing, Startup OS layer, and config-driven model routing.**

This repository is licensed under **CC BY-NC 4.0**. It is a public reference and skill collection, not a bundled model provider or a guaranteed runtime environment.

> **Live-state rule:** this public repository is a template and documentation surface. Your installed Hermes profile is authoritative for enabled skills, MCP servers, models, credentials, and subagent availability. Inspect it with `hermes config check`, `hermes config path`, `hermes config env-path`, `hermes mcp list`, and `hermes skills list`.

[![License](https://img.shields.io/badge/license-CC%20BY--NC%204.0-0b0f1c?style=flat&labelColor=0b0f1c&color=7aa9f7)](LICENSE)
[![Skills](https://img.shields.io/badge/skills-573-4a8cf4?style=flat&labelColor=0b0f1c)](#-skill-catalog)
[![Routing](https://img.shields.io/badge/router-%2Fdecide-3ddc84?style=flat&labelColor=0b0f1c)](META_PROMPT.md)
[![Site](https://img.shields.io/badge/docs-live-9b7cf7?style=flat&labelColor=0b0f1c)](https://attilahuns288452.github.io/hermes-workflow/)
[![Built with](https://img.shields.io/badge/built%20with-Hermes%20Agent-6bc5e8?style=flat&labelColor=0b0f1c)](https://hermes-agent.nousresearch.com)

**What is this?** A clean, portable copy of my live Hermes Agent workflow: point Hermes at `skills/` to discover 573 active skills routed through `/decide`. Actual availability depends on your active profile and installed tools.

**Why?** Skills without routing rot. This repo pairs skills with guidance for deciding *when* they fit. Indexed discovery can reduce unnecessary file reads when the relevant index and MCP are available.

</div>

---

## ✨ What's Inside

| Layer | What it does |
|-------|--------------|
| **🧠 `/decide`** | The routing brain: intent → capability class → skill shortlist → availability probe → execution → verification → recovery. See [`META_PROMPT.md`](META_PROMPT.md). |
| **📚 Skills** | 573 repository `SKILL.md` files across 44 categories (engineering, design, finance, media, research, DevOps, security). Cleanly mirrors the active workflow without unused bloat. |
| **⚡ Discovery** | Use CodeGraph for indexed project-code discovery and LightRAG for skill/reference lookup when those services are available; neither is assumed to be enabled everywhere. |
| **🛡️ Guardrail** | 6 immutable rules — file protection, secrets safety, injection immunity, system integrity, re-anchoring, safe fallback. |
| **🤝 Delegation** | Subagent orchestration patterns with mandatory read-back verification. |
| **🔍 Verification** | Per-output-type gates: code → tests/build, research → citations, visual → render check. Nothing is "done" unverified. |
| **📈 Measurement** | A 12-class operational benchmark, a failure ledger and a token rollup, all stdlib scripts. Records what the install *completes*, not what it claims. See [`OPERATIONS.md`](OPERATIONS.md). |

## 🚀 Quick Start

> **Prereq:** [Hermes Agent](https://hermes-agent.nousresearch.com) installed (`hermes --version` works).

```bash
git clone https://github.com/AttilaHuns288452/hermes-workflow.git
cd hermes-workflow

# 1. Inspect the active profile, then merge the repo skills path into its external_dirs
hermes config path
hermes config edit
#   skills:
#     external_dirs:
#       - /path/to/hermes-workflow/skills

# 2. Reload and verify
hermes -z "List three skills you can use from the hermes-workflow catalog"

# 3. Try the routing brain
hermes -z "What does the decide skill do?"
```

For profile setup and optional integrations, see [`SETUP.md`](SETUP.md).

## 🏗️ How It Works

```text
User request
     │
     ▼
┌─────────────────────────────────────────────────────┐
│ /decide — routing brain                              │
│  intent → capability class → skill shortlist         │
│  → availability probe (before trusting any name)     │
└─────────────┬───────────────────────┬───────────────┘
              │                       │
      ┌───────▼───────┐      ┌────────▼────────┐
      │ Skills        │      │ MCPs / Tools    │
      │ 573 files      │      │ optional tools  │
      │ cataloged in  │      │ configured per  │
      │ this repo     │      │ active profile  │
      └───────┬───────┘      └────────┬────────┘
              │                       │
              └───────────┬───────────┘
                          ▼
              Execution / Delegation
           (subagents for parallel work)
                          │
                          ▼
              Verification ──fail──▶ Recovery ladder
                          │           (retry → diagnose →
                          ▼            alternative → degrade)
                    Memory / State
                          │
                          ▼
                      Result
```

**The rule that makes it work:** verify a binary, path, model, skill, or MCP before relying on it. A skill or integration that is not available in the active environment should not be presented as enabled.

## 🤝 Multi-Agent Team

Beyond single-agent skills, this repo documents a **coordinated specialist team**: a Project Manager role plus twelve specialist role contracts, a shared charter, and cross-functional handoff rules. These documents do not install Hermes profiles or configure delegation; direct profile delegation and Kanban require those capabilities to be set up in the active environment.

| Specialist | Profile | Owns |
|---|---|---|
| **AI Chief of Staff** | `default` | Scope, department delegation, QA review, KPIs, founder approvals |
| **Engineering** | `engineering` | Architecture, implementation, tests, deploy |
| **Design** | `designer` | UX flows, design systems, accessibility, creative |
| **Marketing** | `marketing` | Positioning, SEO, content, campaigns, acquisition strategy |
| **Sales / Business** | `sales` | ICP, pricing, funnels, outreach drafts, CRM pipeline |
| **Research** | `research` | Product validation, PRDs, evidence-first research |
| **Documents** | `documents` | Reports, proposals, DOCX/XLSX/PPTX/PDF |
| **QA** | `qa` | Test plans, regression, visual QA, defect reproduction |
| **Finance / Quant** | `finance` | Financial analysis, unit economics, portfolio and risk review |
| **Paper Trading** | `trading` | Paper-only strategy research, backtests, and market data |
| **Learning** | `learning` | Teaching, coursework, source-supported study help |
| **Offline Execution** | `local` | Local Ollama and offline-safe support |
| **Video & Ads / Creator** | `channel` | Short-form scripts, storyboards, multi-aspect ad production |

Everything lives under [`team/`](team/):

- [`team/CHARTER.md`](team/CHARTER.md) — shared operating model, role table, handoff contract, lifecycle.
- [`team/SOUL.md`](team/SOUL.md) — the PM / Team Lead contract.
- `team/profiles/<role>/SOUL.md` — each specialist's role contract (Owns · Rules · Handoff · Stay in lane · Alignment).
- `skills/autonomous-ai-agents/hermes-multiagent-team/` — how to build and verify the org.
- `skills/autonomous-ai-agents/team-alignment-traceability/` — the cross-functional owner / dependency / acceptance-criteria contract.

## 📦 Skill Catalog

The repository contains 573 skills across 44 categories, matching the active local workflow (heavy media packs and private/client/project-specific skills excluded). Use [`SKILLS_CATALOG.md`](SKILLS_CATALOG.md) for the generated index and the [live site](https://attilahuns288452.github.io/hermes-workflow/) for the visual showcase.

| Area | Examples |
|------|----------|
| `software-development/`, `development/` | Engineering, testing, debugging, and setup workflows |
| `creative/`, `media/`, `remotion/` | Design, creative coding, video, and motion workflows |
| `workflow/`, `orchestration/`, `ops/` | Routing, task orchestration, startup ops, and maintenance |
| `research/`, `marketing/`, `sales/` | Validation, PRDs, campaigns, and CRM workflows |
| `finance/`, `trading/`, `data-science/` | Markets, valuation, and quantitative analysis |
| `security-reverse/`, `devops/` | Security audits, deployment, and backups |

<details>
<summary><strong>How skills are organized</strong></summary>

```text
skills/
├── workflow/            # routing, orchestration, startup-orchestrator
├── software-development/# code review, TDD, debugging, security-review
├── research/            # product-validation-prd, deep research
├── marketing/, sales/   # campaign-execution, customer-acquisition-crm
├── media/, creative/    # video-ad-production, design, motion
├── ops/                 # startup-operations, runbooks
└── ...                  # 44 categories total (see SKILLS_CATALOG.md)
```

The catalog is a repository inventory, not an installed-profile inventory. Run the repository validators after skill-tree changes.

Each skill is a directory with a `SKILL.md` (YAML frontmatter: `name`, `description`, triggers) plus optional `references/` and `scripts/`. Hermes loads skills by frontmatter description — write it like a trigger, not a title.

</details>

## 🔌 MCP / Tool Ecosystem

Configured in `config.yaml.template` (placeholders only). The template provides a small set of portable MCP examples, including an explicitly disabled OpenDesign example. Your installed profile may enable a different set. Always treat `hermes mcp list` as the live source of truth:

```bash
hermes mcp list          # inspect enabled/disabled state now
hermes mcp add NAME      # add a server (--url or --command)
hermes mcp test NAME     # verify connectivity
```

A server being present in this repository does not mean it is installed, authenticated, or enabled in your profile.

> **The trap that cost a real install 11 of 12 servers:** if you set `platform_toolsets.<platform>`, the MCP names in that list become an **allowlist**. Servers that are configured, enabled and connecting are still invisible to the model when their name is missing. Transport health is not tool availability. Verify from a cold session (`hermes -z "List every mcp__ tool you have"`), never from the session you are already in. Details and the fix: [`OPERATIONS.md`](OPERATIONS.md#1-the-trap-healthy-servers-the-model-cannot-call).

### Isolated profile homes

Named Hermes profiles are separate `HERMES_HOME` directories. They do not inherit the root
MCP roster, skills, environment file, or `auth.json`. Give each profile the smallest role-scoped
MCP roster it needs, and verify it from that profile:

```bash
HERMES_HOME="$HOME/.hermes/profiles/qa" hermes mcp list
HERMES_HOME="$HOME/.hermes/profiles/qa" hermes mcp test codegraph
HERMES_HOME="$HOME/.hermes/profiles/local" hermes mcp list  # intentionally empty
```

The live profile layout and credential-sync rules are documented in
[`mcp-sharing-across-profiles.md`](skills/workflow/hermes-backup-workflow/references/mcp-sharing-across-profiles.md).
MCP schemas are deferred in profile sessions: search for the tool first, then make a safe
read-only call. A root registry row alone is not proof that a specialist can use the server.

## 🔑 Configuration

Do not replace your active profile with a repository template. Inspect its paths and merge only the settings and credentials needed for integrations you choose to enable:

```bash
hermes config path
hermes config env-path
hermes config check
```

[`config.yaml.template`](config.yaml.template) is merge guidance, not a drop-in replacement. [`.env.example`](.env.example) is a placeholder-only reference; add only the credential variables needed by integrations you explicitly configure. Keep secrets in the active profile's environment file or Hermes auth store, never in this repository.

## 🧬 Model Routing (profile-configured)

```text
Configured primary route ─ `model.provider` + `model.default`
         │
         ├── Fallback routes ──────── ordered `fallback_providers` (if configured)
         │
         ├── Auxiliary routes ─────── only when configured
         │
         └── Local/offline routes ─── only when configured

Model IDs, provider availability, and billing are runtime facts. Probe the exact pair before relying on it.
```

Provider/model routes are profile-specific. Store credentials in the active profile's environment file or Hermes auth store; never commit them to the repository.

## 🛠️ Creating a Skill

```bash
mkdir -p skills/my-category/my-skill
cat > skills/my-category/my-skill/SKILL.md <<'EOF'
---
name: my-skill
description: "Use when <trigger condition>. <What it does, one line>."
---

# My Skill

Instructions, commands, and pitfalls. Write the description
like a trigger — Hermes routes on it.
EOF
```

Conventions:
- `description:` = routing key. "Use when…" beats "This skill…".
- Pitfalls and lessons go in the skill itself — skills are the memory of the workflow.
- Verify it loads: `hermes -z "Load the my-skill skill and summarize it"`.

## 💾 Backup and Recovery

The live install backs itself up daily at 02:00 to an encrypted rclone remote.

- **Writer:** `scripts/run-hermes-backup.py`. Stages Hermes state, snapshots SQLite through
  `sqlite3.Connection.backup`, zips, runs an integrity + required-member coverage gate,
  encrypts via the `hermes_gdrive_crypt` rclone remote, verifies the remote size, then prunes.
- **Coverage:** config, `.env`, auth, SOUL, skills, memories, plugins, scripts, cron, hooks,
  kanban, gateway config, MCP OAuth tokens, all profiles (with their own state), the LightRAG
  graph + KV stores, and a consistent `state.db` snapshot. Vector stores and `state-snapshots/`
  are excluded: they are regenerable and previously blew the 15 GiB Drive quota.
- **Retention:** one previous archive plus the new one. Deletion runs only after the new upload
  verifies, and uses `--drive-use-trash=false` so Drive trash cannot hold quota hostage.
- **Restore:** `python3 scripts/restore-hermes-backup.py --list`, then run it with no arguments
  for the newest backup, or `--backup <name>`. It downloads through the crypt remote (rclone
  decrypts on read), verifies the ZIP and required members, and extracts into `~/.hermes`.
- **Profile credentials:** `scripts/sync-hermes-credentials.py --dry-run` lists the route-scoped
  variable names first. The real run copies only variables referenced by each profile's model/MCP
  config, preserves profile-local lines, writes `.env` as `0600`, and leaves `auth.json` profile-local.
- **Key escrow:** the crypt credentials (`backup.key` + `rclone.conf`) are copied to the
  plaintext `Hermes Backup Keys` folder on the same Drive after every verified upload, so a dead
  machine can still restore. That folder sits outside the crypt: anyone with Drive access can
  decrypt every backup, so the account must have 2FA. Recovery steps are in its `README.txt`.

Both scripts are stdlib-only and safe to run by hand.

## 📈 Operational Measurement

Three stdlib scripts answer "does this install actually do the work", without a monitoring stack:

```bash
python3 scripts/bench_ops.py selfcheck      # verify the graders, then
python3 scripts/bench_ops.py run            # 12 task classes, computed checks, token/latency telemetry
python3 scripts/check_ops_health.py         # 24h failure ledger from cron, delegations, logs, disk, db
python3 scripts/ops_rollup.py --hours 24    # load, models, delegation, cron, failures, infra
python3 scripts/check_agent_readiness.py    # every agent callable + tool count + role gaps
```

`bench_ops.py run --model <id>` pins a model so two candidates can be compared on the same tasks.
Each task writes its own fixture and is graded by an executed check, never by a model's opinion.
Baseline on one workstation: 12/12, 210 s total, 23 tool calls.

Read [`OPERATIONS.md`](OPERATIONS.md) before trusting a green result. The short version:
a check is a claim until the check itself is verified, and the same install that passed every health
check had 11 of 12 MCP servers unreachable by the model.

## Startup Operating System (`startup-os/`)

A portable, credential-free layer for operating a one-founder startup team on Hermes Agent (no runtime `.db` files or private data are committed):

- **CRM CLI (`startup-os/tools/startup_crm.py`):** local SQLite pipeline tracker with a hard propose-don't-send gate (`--send` is blocked with exit code `2`).
- **Ops & Telemetry CLI (`startup-os/tools/startup_ops.py`):** projects, department KPIs, financial ledger, ADRs, read-only 7-day LLM token telemetry, and weekly digests.
- **Video Ad Engine (`startup-os/tools/produce_video_ad.py`):** deterministic `16:9`, `9:16`, and `1:1` video ad renderer using Edge TTS, Pillow, and FFmpeg (`libx264`/`aac`), synced SRT/ASS subtitles, `ffprobe` validation, and a 2x3 contact sheet.
- **Workflows A to D (`startup-os/workflows/`):** end-to-end playbooks for startup build, advertising campaigns, customer acquisition, and video ad production.
- **Templates (`startup-os/templates/`):** 13 reusable project folder starter files.

See [`startup-os/README.md`](startup-os/README.md) to deploy it locally.

## Optional Gen-3 Control Plane (`NEXUS.md`)

For workstations that want external vector search, durable DAG execution, tracing, and deterministic security guardrails beyond standalone skills, [`NEXUS.md`](NEXUS.md) documents an optional loopback-only (`127.0.0.1`) Gen-3 architecture built with:

- **Qdrant** hybrid HNSW+BM25 search + **FastEmbed ONNX CPU** reranking and semantic intent routing (0 GPU VRAM)
- **NATS JetStream** durable event bus + **OpenTelemetry / Arize Phoenix** tracing (14-day native retention)
- **DuckDB** read-only OLAP analytics, **MarkItDown** document ingestion, **Gitleaks + Ruff** SAST guardrails, and **Promptfoo** evals
- Provider-agnostic OpenAI-compatible router (`nexus.yaml`) and shared `hermes-nexus-mcp` bridge for companion IDE agents (such as Antigravity)

## 🗂️ Project Structure

```text
hermes-workflow/
├── skills/                  # 573 active SKILL.md files across 44 categories
├── startup-os/              # portable Startup OS tools, schemas, workflows, templates
├── src/                     # website source (React + Vite)
├── docs/                    # built site for GitHub Pages (generated; do not hand-edit)
├── scripts/                 # audit, sync, backup, benchmark, ops, qa_screenshot.py
├── team/                    # team charter, SOUL and 12 active specialist role contracts
├── tests/                   # repo validation tests
├── public/                  # site static assets
├── config.yaml.template     # sanitized 1.1.x config (placeholders only)
├── .env.example             # placeholder-only environment reference
├── OPERATIONS.md            # measurement: benchmark, failure ledger, MCP trap
├── NEXUS.md                 # optional Gen-3 control plane & IDE interop architecture
├── META_PROMPT.md           # portable, profile-aware session context
├── SKILLS_CATALOG.md        # generated skill catalog
├── SETUP.md                 # full pipeline setup
├── INTEGRATION.md           # how the layers connect + workflow operations
├── CHANGELOG.md             # dated change history
├── SECURITY.md              # audit history + secret-scrub policy
└── ATTRIBUTION.md           # imported packs, upstream URLs, licenses
```

Config format is Hermes Agent **1.1.x**. The template carries the current key
names; `OPERATIONS.md` explains what changed and why.

## 🗺️ Roadmap

- [x] `/decide` routing brain with probe-before-use enforcement
- [x] Indexed code and skill/reference discovery guidance, conditional on available integrations
- [x] 573-skill catalog cleanly mirrored from the live workflow (44 categories)
- [x] Live docs site (React + Vite → GitHub Pages)
- [x] Skill drift detection (`scripts/repo_drift.py`; weekly audit runs it)
- [ ] Catalog regeneration in CI on skill-tree changes (counts are checked by `repo_drift.py`; the 174-card site showcase is still hand-curated)
- [ ] Per-category skill browser with search on the docs site

## 🤝 Contributing

1. Fork, branch, add your skill under the right `skills/<category>/`.
2. Frontmatter must have unique `name:` + trigger-style `description:`.
3. Run the pre-commit scan: no secrets, no machine-specific paths (see [`SECURITY.md`](SECURITY.md)).
4. PR with a one-line "when to use" for the catalog.

## 🔒 Security

This is a **public mirror** — all config is templated with placeholders (`YOUR_API_KEY`, `<your-path>`). Secrets, tokens, and personal paths are scrubbed on every sync; the full audit history and scanning policy live in [`SECURITY.md`](SECURITY.md). If you find a leaked credential: **rotate it immediately**, then open an issue.

**Responsible disclosure:** open a [security advisory](https://github.com/AttilaHuns288452/hermes-workflow/security/advisories/new) rather than a public issue for anything sensitive.

## 🔗 Related

- [Hermes Agent](https://hermes-agent.nousresearch.com) — the agent framework this ecosystem runs on
- [SkillClaw](https://github.com/AMAP-ML/SkillClaw) — auto-evolving skills daemon
- [oh-my-opencode-slim](https://github.com/alvinunreal/oh-my-opencode-slim) — Pantheon agent swarm

---

<div align="center">

**Built with [Hermes Agent](https://hermes-agent.nousresearch.com) by Nous Research**
Licensed under [CC BY-NC 4.0](LICENSE)

</div>

## Hermes team architecture

The portable team contract lives in [`team/CHARTER.md`](team/CHARTER.md) and [`team/SOUL.md`](team/SOUL.md). It defines the PM, specialist roles, capability-gap provisioning, traceability, and handoff rules. Historical audit notes are retained separately and are not live configuration.
