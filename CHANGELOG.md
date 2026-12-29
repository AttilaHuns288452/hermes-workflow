# Changelog

Dated entries, newest first. Convention: `date — headline`, then bullets grouped by what changed and why.

## 2026-12-30 — Document Gen-3 Hermes Nexus + IDE interop, sync live skills, and ignore pycache in drift checks

- **Gen-3 control plane docs (`NEXUS.md`):** documented the optional loopback-only (`127.0.0.1`) Gen-3 architecture (Qdrant hybrid HNSW+BM25, FastEmbed ONNX CPU reranker/intent router/injection firewall, NATS JetStream event bus, OpenTelemetry + Arize Phoenix 14-day tracing, DuckDB OLAP, Gitleaks + Ruff SAST, MarkItDown ingestion, Promptfoo evals, `bwrap`/OpenSandbox isolation, and provider-agnostic `nexus.yaml` routing) plus lightweight shared-MCP and hook interop for companion IDE agents.
- **Template, docs, CI, and showcase site:** added disabled optional `hermes-nexus` MCP entry in `config.yaml.template`, referenced `NEXUS.md` across `README.md`, `INTEGRATION.md`, `OPERATIONS.md`, `AGENTS.md`, and `.github/workflows/public-quality.yml`, added the 15th optional integration card (`Hermes Nexus`) in `src/data-integrations.json`, and rebuilt `docs/`.
- **Drift checker & skill sync:** updated `scripts/repo_drift.py` to ignore `__pycache__/` and `*.pyc` (with regression test in `tests/test_public_validation.py`) and synced clean live changes for `decide/SKILL.md`, `decide/references/routing-tables.md`, and `software-development/software-engineering/SKILL.md`.

## 2026-12-27: Security hardening and private-project skill removal

- **Removed out-of-repo symlink and 4 private single-project skills:** deleted the `skills/figma`
  symlink and 4 private/client/project-specific skills (`577 -> 573` skills across `44` categories)
  so no private repo URLs, live deployment hosts, or backend project identifiers stay in `HEAD`.
- **Expanded secret and artifact guards:** added 13 modern credential/webhook patterns (Supabase,
  Groq, Stripe webhook/restricted keys, SendGrid, Discord/Slack webhooks, Slack app tokens, Telegram
  bots, Tavily, PyPI, and credentialed `mysql`/`redis`/`amqp` URIs) to `scripts/audit_skills.py`
  (shared with `scripts/audit_public_secrets.py`). Added tracked-symlink and sensitive-filename checks
  to `scripts/validate_repo.py` with regression tests in `tests/test_public_validation.py`.
- **Hardened `.gitignore` and CI triggers:** added explicit deny rules for `.env.*`, key/cert
  files, SQLite databases, credential files, and SSH keys, and expanded
  `.github/workflows/public-quality.yml` path triggers to cover `startup-os/**`, `team/**`,
  `AGENTS.md`, and `CHANGELOG.md`.

## 2026-12-27: Mirror remaining 254 clean live skills

- **Skills: 325 -> 577 across 44 categories:** mirrored 254 additional clean, lightweight live skills
  (1,195 files, 12.24 MB, zero files >1 MB, zero secret hits, zero frontmatter errors, zero oxlint
  errors) under their exact categorized paths, including the new `web/` category.
- **Removed 2 orphaned root skill artifacts:** deleted non-live root files in `skills/dogfood/`
  (`SKILL.md`, `_meta.json`, `skill-card.md`) and `skills/github/` (`SKILL.md`,
  `gh-address-comments.SKILL.md`, `gh-fix-ci.SKILL.md`, `yeet.SKILL.md`) while keeping
  `skills/github/DESCRIPTION.md` and all nested child skill directories.
- **Kept private and oversized live skills local-only:** excluded 2 heavy media asset packs
  (823.33 MB combined) and 15 private/client/project-specific skills (including the 4 removed in the
  security hardening pass above).
- **Updated index and docs:** regenerated `SKILLS_CATALOG.md` and updated counts in `README.md`
  and `AGENTS.md`.

## 2026-12-27 — De-bloat to clean live-matched copy

- **Removed dead root & legacy clutter:** deleted `assets/` (10 stale Vite bundles), `legacy/`
  (12 archived reports, prototypes, and retired Windows/lending scripts), duplicate root
  `favicon.svg`/`icons.svg`, redirect stubs (`dashboard.html`, `index-tailwind.html`), and
  `.nojekyll`.
- **Pruned `skills/` to live-matched copy:** `1,620` skills (`733` top-level dirs, `10,794` files,
  `217.40 MB`) -> **`325` active skills (`43` categories, `2,942` files, `52.79 MB`)**, removing
  unused third-party bloat (`video-shotcraft`, `last30days`, `music-to-video`, `embedded-captions`,
  `opendesign`, repo-only `external/`, and orphaned flat directories).
- **Updated validators & docs:** `scripts/repo_drift.py` and `scripts/validate_repo.py` now handle
  3-digit skill counts cleanly; regenerated `SKILLS_CATALOG.md` directly from the remaining tree;
  updated `README.md`, `AGENTS.md`, and `tests/test_public_validation.py`.

## 2026-12-27 — Hermes 1.1.x update, Startup OS layer, privacy cleanup, and gate fixes

- **Skills: 1,616 -> 1,620.** Refreshed 27 stale shared skills and genuine supporting files from the
  live tree, published 6 new Startup OS skills (`startup-orchestrator`, `product-validation-prd`,
  `campaign-execution`, `customer-acquisition-crm`, `video-ad-production`, `startup-operations`),
  and removed 2 private personal coaching skills (`conflict-coaching`, `evidence-based-coaching`)
  from the public repository. Anonymized a personal reference in `ui-walkthrough-video`.
- **Portable Startup OS (`startup-os/`):** published credential-free tools (`startup_crm.py` with
  hard propose-don't-send gate, `startup_ops.py`, `produce_video_ad.py`), SQL schemas, Workflows A
  to D, and 13 project starter templates. Runtime SQLite databases stay excluded.
- **Visual QA:** added portable `scripts/qa_screenshot.py` resolving Playwright from `hermes-agent`,
  `motion-runtime`, or `_npx` cache.
- **Org & docs:** updated `team/CHARTER.md`, `README.md`, `SKILLS_CATALOG.md`, `AGENTS.md`, and
  `config.yaml.template` for Hermes 1.1.x, removing retired `codingprofile` and mapping all 12 active
  specialist profiles (including `trading`) to the 7 Startup OS departments.
- **Cleanup:** removed stale untracked `graphify-out/`, removed `team/profiles/codingprofile`, and
  archived 4 obsolete Windows/lending scripts under `legacy/scripts/`.
- **Gate fixes:** `scripts/pre-push.sh` now resolves `~/.hermes/hermes-agent/venv/bin/python3` for
  pytest automatically. `scripts/repo_drift.py` adds `--all` and excludes nested child skill
  directories from parent supporting-file checks (with a new regression test in
  `tests/test_public_validation.py`).

## 2026-12-10 — Operational measurement, and the reachability trap

- **Measurement layer (new):** `scripts/bench_ops.py` runs 12 task classes through the real one-shot
  path and grades them with computed checks; `scripts/check_ops_health.py` derives a deduplicated
  failure ledger from cron, delegations, error logs, disk and `state.db`; `scripts/ops_rollup.py`
  reports load, models, delegation and infra in one page. Stdlib only, no service, no poller.
- **MCP reachability trap documented:** `platform_toolsets.<platform>` acts as an allowlist. A real
  install had 12 servers connecting and 1 exposed to the model, with every health check green. README
  and `OPERATIONS.md` now carry the failure mode, the cold-session verification, and the rule
  that transport health is not tool availability.
- **Model comparison method:** the same 12 classes run with `--model` pinned, so cost and latency are
  compared at equal completion. Finding worth keeping: cache-read ratio, not headline price, separated
  the candidates, and one catalog-listed model served zero tokens on every call.
- **Honesty rule added:** a check is a claim until the check itself is verified. Three of the first
  five benchmark failures were bugs in the grading code, which is why `bench_ops.py selfcheck` exists.
- **Verified on Hermes 1.0.0.** No skill tree changes in this entry; existing catalog untouched.

## 2026-12-03 — Profile isolation, plugin health, and recovery hardening

- **Profile MCPs:** documented the real isolated-`HERMES_HOME` layout. Profiles now remain
  role-scoped instead of being described as inheriting a root MCP roster.
- **Credential sync:** route-scoped `.env` sync preserves profile-local settings, writes `0600`,
  and leaves `auth.json` profile-local instead of fanning out the full root secret set.
- **Restore:** backup extraction rejects archive members that escape the requested restore root.
- **Plugins:** verified Hermes Security registration and disabled the broken unused `agentmemory`
  plugin, whose manifest declared unsupported hooks and registered no tools or hooks.
- **Validation:** repository validation and public-secret scanning passed; live LightRAG reports
  574 processed documents and 0 failures.

## 2026-12-03 — Discovery stack recovery guidance

- **LightRAG:** the knowledge-graph and token-saver guidance now distinguishes duplicate
  `file_source` conflicts from pipeline backpressure, requires successful acceptance before
  advancing incremental state, and documents the existing `reprocess_failed` recovery path.
- **BM25 lookup:** profile sessions resolve the install-wide exact-name index instead of needing
  a duplicate copy, and index rebuilds use an atomic temporary-file swap so readers never parse
  half-written JSON.

## 2026-11-09 — Documentation scope fixed, drift detection added

An external review claimed the docs still describe a 139-skill architecture. It was right,
and the fix is not to delete that table: it is to say what it covers.

- **`META_PROMPT.md`:** scope note at the top: the routing table covers the **curated core**
  (139 skills, 19 categories), while the repo carries **1,484** `SKILL.md` files and the live
  profile injects ~587. A missing route is not a missing skill.
- **`INTEGRATION.md`:** every bare "139 skills" claim qualified as the curated core of 1,484.
- **`scripts/repo_drift.py` — new.** Compares the repo tree against `~/.hermes/skills` by
  frontmatter name and checks the counts advertised in README / SKILLS_CATALOG / INTEGRATION
  against the actual file count. Exit 1 on stale copies or a wrong advertised number; pending
  unpublished work is reported but does not fail. The weekly ecosystem audit now runs it.
- **Counts:** 1,482 → 1,484 after publishing `virtual-desktop` and `skill-library-publication`;
  12 locally-edited skills refreshed.
- **Site:** rebuilt.

Still open and named honestly: catalog regeneration is not automatic, and the 108 held
third-party pack skills remain unpublished pending LICENSE/NOTICE.

## 2026-11-09 — Live-tree sync: skills refreshed, docs made honest

The repo was five days behind the live install and still claimed 1,367 skills.
This entry records what moved and, more importantly, what the numbers actually mean.

- **Skills: 1,367 → 1,482** (715 top-level directories). 195 published skills were older
  than their live copies and were refreshed; 115 skills that existed only in the live tree
  were published (including `ux-psychology` and `opensandbox`).
- **Held back, deliberately:** the `security-reverse` (46), `roblox` (43), `remotion` (12)
  and `aris` (7) packs remain unpublished until their upstream LICENSE/NOTICE is carried
  into this repo. They are third-party work; publishing them without attribution would be
  the wrong kind of convenient.
- **`SKILLS_CATALOG.md`:** the old sentence "Every skill below is installed and available
  in this Hermes Agent profile" was false for roughly 900 entries. It now states the true
  relationship: the catalog is the library; the maintainer's live profile injects a subset
  (~585) and the rest is adoptable breadth.
- **`README.md`, `SETUP.md`, site:** counts refreshed, duplicate-name claim corrected to
  "no duplicates inside a category, vendored copies excepted".
- **`team/SOUL.md`:** synced to the current operating contract (adds the "never stop with
  work still doable" rule and the tier-gated routing paragraph).
- **`docs/`:** rebuilt from `src/` after the copy changes.

Rationale: peers use this repo as the reference for the workflow. A stale count is a small
lie that compounds into wrong expectations; a public repo should say exactly what it holds.

## 2026-11-04 — Multi-agent specialist team published

The coordinated PM + 7-specialist organization, its shared governance, and the two skills that build and govern it are now first-class repo content.

- **`team/` — new.** `CHARTER.md` (operating model, role table, handoff contract, idea→launch lifecycle), `SOUL.md` (PM / Team Lead contract), and 7 specialist role contracts under `team/profiles/<role>/SOUL.md` (designer, engineering, research, marketing, sales, documents, qa). Collaboration runs through direct profile delegation + Kanban; the Desktop group chat is optional and never a blocker.
- **`skills/autonomous-ai-agents/hermes-multiagent-team/` — new.** How to build and verify the org: profile creation, role SOULs, the shared charter, structural + per-profile + behavioral test gates.
- **`skills/autonomous-ai-agents/team-alignment-traceability/` — new.** The cross-functional owner / dependency / acceptance-criteria contract, plus the provenance and security gate for future external-skill intake.
- **`skills/decide`:** tier-gated routing fixes (scope discipline, demand-driven skill composition).
- **README:** new "Multi-Agent Team" section (role table + `team/` layout); skill count 1365 → 1367.
- **SKILLS_CATALOG.md:** the two new skills listed under `autonomous-ai-agents`.
- **Site:** both skills added to the workflow catalog, counts refreshed, `docs/` rebuilt.

Rationale: the team org existed only in the live install. This publishes it as reusable, auditable repo content with the alignment contract that keeps cross-functional handoffs traceable.

## 2026-10-16 — Workflow docs aligned with verified behavior

Gap audit of the documented workflow against live Hermes behavior (verified 2026-10-16). Small additive diffs only — no rewrites.

- **INTEGRATION.md → new "Workflow Operations" section.** Fills five documented gaps:
  - *Delegation & concurrency:* when to delegate (parallel independent workstreams, review separation, long mechanical batches) vs. the anti-pattern of spawning agents for show; disjoint file ownership; evidence-required-from-children read-back; concurrency limits referenced from `config.yaml` keys.
  - *Model selection & escalation:* `config.yaml` declared the single source of truth; escalation on concrete failure evidence only, never preemptively. No model IDs in the new text — config keys and provider names only.
  - *Independent verification & review:* per-output-type gates with real tool output, author ≠ verifier, findings-with-evidence over verdict words, guard tests as the regression contract.
  - *Failure handling:* bounded retry (`kanban.failure_limit`), per-integration timeouts, checkpoints, rollback (git + timestamped config `.bak` + Drive/state backups with restore script), and the self-healing local-patch mechanism (`ensure_patches.py` health markers → `git apply --3way`, `ensure_agent_patches.py`, guard tests).
  - *Skill & integration maintenance:* how a skill becomes usable (land → audit → reload → probe), the daily 06:00 profile drift check (`drift_check.py`; `local` Ollama profile exempt from MCP comparison **by design**), and skill name-collision pitfalls (rename on import, never delete).
- **INTEGRATION.md → Step 8 caveat:** model-chain tables marked as dated snapshots; `config.yaml` is authoritative, docs must not be copied model IDs from.
- **README.md:** `CHANGELOG.md` added to the project-structure tree.

Rationale: the previous docs described the pipeline shape but not its operating rules — delegation was one line, verification was a slogan, and failure handling was unrecorded. All added behavior was re-verified against the live install (cron jobs, guard tests, patch scripts, config keys) before documenting; nothing here is aspirational.
