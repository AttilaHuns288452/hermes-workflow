---
name: startup-orchestrator
description: Coordinate multi-department startup execution (Workflow A) across engineering, product/research, design, marketing, video ads, sales, and ops with strict 6-part handoffs and founder approval gates.
---

# Startup Orchestrator (AI Chief of Staff)

## Purpose
Turn a founder's business objective into decomposed, delegated, verified execution across Hermes departments without losing scope, quality, or safety boundaries.

## Activation Criteria
Use for multi-department startup objectives, product launches, MVP builds, GTM plans, or Workflow A execution. Do not use for trivial 1-step edits.

## Required Inputs
- Business objective and target outcome.
- Project slug (stored under `~/.hermes/team/projects/<slug>/`).
- Constraints (budget, deadline, market, approval limits).

## Execution Workflow (Workflow A)
1. Frame the objective in `~/.hermes/team/projects/<slug>/BRIEF.md` and register it via `startup_ops.py upsert-project`.
2. Check existing live state (`kanban.db`, `ops.db`, `crm.db`, repo CodeGraph).
3. Decompose into disjoint department tasks with one owner per task:
   - `research`: market, competitors, validation, `PRD.md`
   - `designer`: user flows, design system, landing/UI, `DESIGN.md`
   - `engineering`: architecture, MVP build, tests, `ARCHITECTURE.md`
   - `qa`: functional + visual QA (`qa_screenshot.py`), `TESTPLAN.md`
   - `marketing`: positioning, RMBC campaign drafts, `CAMPAIGN.md`
   - `channel`: video ad brief, storyboard, rendered MP4s via `produce_video_ad.py`
   - `sales`: ICP, public lead research, `crm.db` drafts (`PENDING_HUMAN_APPROVAL`), proposals
   - `documents`/`finance`: SOPs, unit economics, pricing sheet
4. Require every delegated worker to return the **6-Part Worker Return Contract**: Objective, Work performed, Deliverables, Evidence and verification, Remaining issues, Recommendations.
5. Independently inspect real artifacts (files, tests, diffs, screenshots, `ffprobe`, contact sheets). Never relay an unverified child claim.
6. Pause at **Human Approval Gates** before live deploys, external emails/DMs, social posting, paid ad spend, or irreversible changes.
7. Log decisions (`startup_ops.py log-decision`), update KPIs (`log-kpi`), and produce a unified executive summary.

## Decision Rules
- Reject building features without an evidence-backed problem statement.
- Delegate parallel independent tasks; keep the critical path serial.
- Escalate reasoning effort (`low` -> `max`) only when task complexity or ambiguity demands it.

## Quality Checks
- Every deliverable exists on disk and passes its department verification.
- `check_startup_os.py` passes and zero unapproved external side effects occurred.

## Failure Handling
If a profile lacks a tool or skill, prove the gap, grant the minimal missing capability to that profile, and re-run the same task unchanged.

## Example
"Launch PulseLedger MVP": `research` writes PRD -> `designer` builds landing + `qa_screenshot.py` -> `engineering` builds core + tests -> `marketing` + `channel` prepare campaign + video ad -> `sales` builds CRM pipeline -> `qa` verifies all -> Chief of Staff delivers `LAUNCH_PACKAGE.md`.
