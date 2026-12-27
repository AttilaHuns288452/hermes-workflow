---
name: startup-operations
description: Track startup projects, department KPIs, financial ledger entries, ADRs, 7-day LLM token telemetry, weekly executive digests, and Startup OS health/skill checks.
---

# Startup Operations & Telemetry

## Purpose
Keep company operations organized, financially measurable, and auditable inside `~/.hermes/startup-os/ops/ops.db` instead of scattered chat messages.

## Activation Criteria
Use for project status updates, KPI logging, revenue/expense tracking, decision records (ADRs), LLM cost/usage audits, weekly digests, or Startup OS health checks.

## Required Inputs
- Metric, financial entry, project update, or decision context.
- Exact verified numbers (never invent revenue, cost, or conversion actuals).

## Execution Workflow
1. Track projects: `python3 ~/.hermes/startup-os/tools/startup_ops.py upsert-project --slug <slug> --name <name> --stage <stage> --owner <profile> --status <status> --next-milestone <text>`.
2. Log department KPIs: `startup_ops.py log-kpi --department <dept> --metric <name> --target <n> --actual <n> --unit <unit> --period <period>`.
3. Log verified revenue/expenses: `startup_ops.py log-finance --kind revenue|expense --category <cat> --php <amt> --usd <amt> --description <desc>`.
4. Record major architectural/business decisions: `startup_ops.py log-decision --title <t> --context <c> --decision <d> --alternatives <a> --owner <profile>`.
5. Inspect real 7-day token/cache telemetry (read-only against `state.db`): `startup_ops.py llm-usage --days 7`.
6. Generate consolidated executive digest (`WEEKLY_DIGEST.md`, `KPIS.md`, `DECISIONS.md`): `startup_ops.py weekly-digest`.
7. Verify overall Startup OS health and secret hygiene: `python3 ~/.hermes/startup-os/tools/check_startup_os.py`.

## Maintenance & Skill Staleness Check
Weekly or monthly, run:
- `skills_health.py` (Hermes venv)
- `check_agent_readiness.py --config` (Hermes venv)
- `drift_check.py`
- `check_soul_policy.py`
- `check_startup_os.py`

## Quality Checks
- `ops.db` passes `PRAGMA integrity_check == ok`.
- Every `actual_value` in `kpis` and every `ledger` row reflects measured reality.
- Zero secrets printed in reports or digests.
