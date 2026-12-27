#!/usr/bin/env python3
"""Hermes Startup OS Operations, KPI, Finance & LLM Telemetry CLI."""
from __future__ import annotations

import argparse
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

HERMES = Path.home() / ".hermes"
OPS_DIR = HERMES / "startup-os" / "ops"
DEFAULT_DB = OPS_DIR / "ops.db"
SCHEMA_PATH = OPS_DIR / "schema_ops.sql"
STATE_DB = HERMES / "state.db"
KANBAN_DB = HERMES / "kanban.db"
CRM_DB = HERMES / "startup-os" / "sales" / "crm.db"


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def connect(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(str(db_path))
    con.row_factory = sqlite3.Row
    return con


def init_db(db_path: Path) -> None:
    with connect(db_path) as con:
        con.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    print(f"OK initialized Ops DB: {db_path}")


def query_llm_usage(days: int = 7) -> list[dict]:
    if not STATE_DB.exists():
        return []
    con = sqlite3.connect(f"file:{STATE_DB}?mode=ro", uri=True)
    rows = con.execute(
        """SELECT u.model, u.billing_provider, count(DISTINCT u.session_id) AS sessions,
                  COALESCE(SUM(u.api_call_count), 0) AS calls,
                  COALESCE(SUM(u.input_tokens), 0) AS inp,
                  COALESCE(SUM(u.output_tokens), 0) AS outp,
                  COALESCE(SUM(u.cache_read_tokens), 0) AS cache_read,
                  ROUND(COALESCE(SUM(u.estimated_cost_usd), 0), 2) AS est_usd
           FROM session_model_usage u
           JOIN sessions s ON s.id = u.session_id
           WHERE s.started_at >= (strftime('%s','now') - (? * 86400))
           GROUP BY u.model, u.billing_provider
           ORDER BY (COALESCE(SUM(u.input_tokens),0)+COALESCE(SUM(u.output_tokens),0)) DESC""",
        (days,),
    ).fetchall()
    con.close()
    out = []
    for m, p, sess, calls, inp, outp, cr, est in rows:
        denom = inp + cr
        cache_pct = round((cr / denom) * 100, 1) if denom > 0 else 0.0
        out.append({
            "model": m or "",
            "provider": p or "(empty)",
            "sessions": int(sess),
            "calls": int(calls),
            "input_tokens": int(inp),
            "output_tokens": int(outp),
            "cache_read_tokens": int(cr),
            "cache_hit_pct": cache_pct,
            "est_usd": float(est),
        })
    return out


def query_kanban_summary() -> dict:
    if not KANBAN_DB.exists():
        return {"total": 0, "by_status": {}}
    con = sqlite3.connect(f"file:{KANBAN_DB}?mode=ro", uri=True)
    total = con.execute("SELECT count(*) FROM tasks").fetchone()[0]
    by_status = {r[0]: r[1] for r in con.execute("SELECT status, count(*) FROM tasks GROUP BY status").fetchall()}
    con.close()
    return {"total": total, "by_status": by_status}


def query_crm_summary() -> dict:
    if not CRM_DB.exists():
        return {"leads": 0, "qualified": 0, "pending_drafts": 0, "pipeline_php": 0.0, "weighted_php": 0.0, "closed_php": 0.0}
    con = sqlite3.connect(f"file:{CRM_DB}?mode=ro", uri=True)
    leads = con.execute("SELECT count(*) FROM leads").fetchone()[0]
    qualified = con.execute("SELECT count(*) FROM leads WHERE qualification_status='QUALIFIED'").fetchone()[0]
    pending = con.execute("SELECT count(*) FROM outreach_drafts WHERE approval_status='PENDING_HUMAN_APPROVAL'").fetchone()[0]
    sums = con.execute("SELECT COALESCE(SUM(deal_value_php),0), COALESCE(SUM(deal_value_php*probability),0), COALESCE(SUM(closed_revenue_php),0) FROM leads WHERE stage!='LOST'").fetchone()
    con.close()
    return {"leads": leads, "qualified": qualified, "pending_drafts": pending, "pipeline_php": round(float(sums[0]), 2), "weighted_php": round(float(sums[1]), 2), "closed_php": round(float(sums[2]), 2)}


def cmd_weekly_digest(args: argparse.Namespace) -> None:
    db_path = Path(args.db)
    llm = query_llm_usage(days=7)
    kb = query_kanban_summary()
    crm = query_crm_summary()
    with connect(db_path) as con:
        projs = con.execute("SELECT slug, name, stage, owner_profile, status, next_milestone FROM projects ORDER BY updated_at DESC").fetchall()
        kpis = con.execute("SELECT department, metric_name, target_value, actual_value, unit, period FROM kpis ORDER BY id ASC").fetchall()
        decs = con.execute("SELECT decided_on, title, owner, decision FROM decisions ORDER BY id DESC LIMIT 10").fetchall()
        fin = con.execute("SELECT kind, COALESCE(SUM(amount_php),0), COALESCE(SUM(amount_usd),0) FROM ledger GROUP BY kind").fetchall()

    digest = [
        "# Hermes Startup OS Weekly Digest",
        "",
        f"Generated: {now_iso()}",
        "",
        "## 1. Active Projects",
        "| Slug | Name | Stage | Owner | Status | Next Milestone |",
        "|---|---|---|---|---|---|",
    ]
    for r in projs:
        digest.append(f"| `{r['slug']}` | {r['name']} | {r['stage']} | `{r['owner_profile']}` | {r['status']} | {r['next_milestone']} |")
    if not projs:
        digest.append("| (none) | | | | | |")

    digest.extend([
        "",
        "## 2. Kanban Workload",
        f"- Total tasks tracked: {kb['total']}",
        f"- By status: `{json.dumps(kb['by_status'])}`",
        "",
        "## 3. Sales Pipeline (Propose-Don't-Send)",
        f"- Leads: {crm['leads']} ({crm['qualified']} qualified)",
        f"- Pipeline (PHP): {crm['pipeline_php']:,.2f} | Weighted: {crm['weighted_php']:,.2f} | Closed: {crm['closed_php']:,.2f}",
        f"- Drafts awaiting founder approval: {crm['pending_drafts']}",
        "",
        "## 4. 7-Day LLM Usage Telemetry (`state.db`)",
        "| Model | Provider | Sessions | Calls | Input | Output | Cache Read | Cache % | Est USD |",
        "|---|---|---|---|---|---|---|---|---|",
    ])
    for r in llm:
        digest.append(
            f"| `{r['model']}` | `{r['provider']}` | {r['sessions']} | {r['calls']} | "
            f"{r['input_tokens']:,} | {r['output_tokens']:,} | {r['cache_read_tokens']:,} | {r['cache_hit_pct']}% | {r['est_usd']:.2f} |"
        )
    digest.extend(["", "## 5. Financial Ledger Summary"])
    if fin:
        for k, php, usd in fin:
            digest.append(f"- {k}: PHP {php:,.2f} / USD {usd:,.2f}")
    else:
        digest.append("- No ledger entries recorded yet (baseline).")

    digest.extend(["", "## 6. Recent Decisions", "| Date | Title | Owner | Decision |", "|---|---|---|---|"])
    for d in decs:
        digest.append(f"| {d['decided_on']} | {d['title']} | `{d['owner']}` | {d['decision']} |")
    digest.append("")

    out_digest = OPS_DIR / "WEEKLY_DIGEST.md"
    out_digest.write_text("\n".join(digest), encoding="utf-8")

    # Export KPIs file
    kpi_lines = [
        "# Startup OS Department KPIs",
        "",
        f"Updated: {now_iso()}",
        "",
        "| Department | Metric | Target | Actual | Unit | Period |",
        "|---|---|---|---|---|---|",
    ]
    for k in kpis:
        t = "" if k["target_value"] is None else f"{k['target_value']}"
        a = "" if k["actual_value"] is None else f"{k['actual_value']}"
        kpi_lines.append(f"| {k['department']} | {k['metric_name']} | {t} | {a} | {k['unit']} | {k['period']} |")
    kpi_lines.append("")
    (OPS_DIR / "KPIS.md").write_text("\n".join(kpi_lines), encoding="utf-8")

    # Export Decisions file
    dec_lines = [
        "# Startup OS Decision Log (ADR)",
        "",
        f"Updated: {now_iso()}",
        "",
        "| Date | Title | Owner | Context | Decision | Alternatives |",
        "|---|---|---|---|---|---|",
    ]
    with connect(db_path) as con:
        all_decs = con.execute("SELECT * FROM decisions ORDER BY id DESC").fetchall()
    for d in all_decs:
        dec_lines.append(f"| {d['decided_on']} | {d['title']} | `{d['owner']}` | {d['context']} | {d['decision']} | {d['alternatives']} |")
    dec_lines.append("")
    (OPS_DIR / "DECISIONS.md").write_text("\n".join(dec_lines), encoding="utf-8")

    print(f"OK wrote {out_digest}, {OPS_DIR/'KPIS.md'}, {OPS_DIR/'DECISIONS.md'}")


def main() -> int:
    p = argparse.ArgumentParser(description="Hermes Startup OS Operations CLI")
    p.add_argument("--db", default=str(DEFAULT_DB))
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")

    up = sub.add_parser("upsert-project")
    up.add_argument("--slug", required=True)
    up.add_argument("--name", required=True)
    up.add_argument("--stage", default="DISCOVERY")
    up.add_argument("--owner", default="default")
    up.add_argument("--status", default="ACTIVE")
    up.add_argument("--repo-path", default="")
    up.add_argument("--docs-path", default="")
    up.add_argument("--next-milestone", default="")

    lk = sub.add_parser("log-kpi")
    lk.add_argument("--department", required=True)
    lk.add_argument("--metric", required=True)
    lk.add_argument("--target", type=float, default=None)
    lk.add_argument("--actual", type=float, default=None)
    lk.add_argument("--unit", default="")
    lk.add_argument("--period", default="weekly")
    lk.add_argument("--notes", default="")

    lf = sub.add_parser("log-finance")
    lf.add_argument("--kind", choices=["revenue", "expense"], required=True)
    lf.add_argument("--category", required=True)
    lf.add_argument("--php", type=float, default=0.0)
    lf.add_argument("--usd", type=float, default=0.0)
    lf.add_argument("--description", required=True)
    lf.add_argument("--date", default=datetime.now(timezone.utc).strftime("%Y-%m-%d"))

    ld = sub.add_parser("log-decision")
    ld.add_argument("--title", required=True)
    ld.add_argument("--context", required=True)
    ld.add_argument("--decision", required=True)
    ld.add_argument("--alternatives", default="")
    ld.add_argument("--owner", default="default")
    ld.add_argument("--date", default=datetime.now(timezone.utc).strftime("%Y-%m-%d"))

    lu = sub.add_parser("llm-usage")
    lu.add_argument("--days", type=int, default=7)

    sub.add_parser("weekly-digest")
    args = p.parse_args()

    db_path = Path(args.db)
    if args.cmd == "init":
        init_db(db_path)
    elif args.cmd == "upsert-project":
        with connect(db_path) as con:
            con.execute(
                """INSERT INTO projects (slug, name, stage, owner_profile, status, repo_path, docs_path, next_milestone, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                   ON CONFLICT(slug) DO UPDATE SET
                     name=excluded.name, stage=excluded.stage, owner_profile=excluded.owner_profile,
                     status=excluded.status, repo_path=excluded.repo_path, docs_path=excluded.docs_path,
                     next_milestone=excluded.next_milestone, updated_at=excluded.updated_at""",
                (args.slug, args.name, args.stage, args.owner, args.status, args.repo_path, args.docs_path, args.next_milestone, now_iso()),
            )
        print(f"OK upserted project: {args.slug}")
    elif args.cmd == "log-kpi":
        with connect(db_path) as con:
            con.execute(
                "INSERT INTO kpis (department, metric_name, target_value, actual_value, unit, period, notes, recorded_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (args.department, args.metric, args.target, args.actual, args.unit, args.period, args.notes, now_iso()),
            )
        print(f"OK logged KPI: {args.department} / {args.metric}")
    elif args.cmd == "log-finance":
        with connect(db_path) as con:
            con.execute(
                "INSERT INTO ledger (kind, category, amount_php, amount_usd, description, occurred_on) VALUES (?, ?, ?, ?, ?, ?)",
                (args.kind, args.category, args.php, args.usd, args.description, args.date),
            )
        print(f"OK logged finance: {args.kind} {args.category}")
    elif args.cmd == "log-decision":
        with connect(db_path) as con:
            con.execute(
                "INSERT INTO decisions (title, context, decision, alternatives, owner, decided_on) VALUES (?, ?, ?, ?, ?, ?)",
                (args.title, args.context, args.decision, args.alternatives, args.owner, args.date),
            )
        print(f"OK logged decision: {args.title}")
    elif args.cmd == "llm-usage":
        print(json.dumps(query_llm_usage(args.days), indent=2))
    elif args.cmd == "weekly-digest":
        cmd_weekly_digest(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
