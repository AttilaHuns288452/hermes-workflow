#!/usr/bin/env python3
"""Hermes Startup OS lightweight CRM CLI.

Propose-don't-send safety boundary: outreach drafts are ALWAYS saved as
PENDING_HUMAN_APPROVAL. Any attempt to pass --send is explicitly rejected.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

BASE = Path.home() / ".hermes" / "startup-os" / "sales"
DEFAULT_DB = BASE / "crm.db"
SCHEMA_PATH = BASE / "schema_crm.sql"
DEFAULT_MD = BASE / "PIPELINE.md"


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def connect(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(str(db_path))
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


def init_db(db_path: Path) -> None:
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    with connect(db_path) as con:
        con.executescript(schema)
    print(f"OK initialized CRM DB: {db_path}")


def reject_autonomous_send(argv: list[str]) -> None:
    if any(a == "--send" or a.startswith("--send=") for a in argv):
        print(
            "BLOCKED: Autonomous sending is forbidden by Hermes Startup OS policy. "
            "Use save-draft to store PENDING_HUMAN_APPROVAL drafts for founder review.",
            file=sys.stderr,
        )
        raise SystemExit(2)


def cmd_add_lead(args: argparse.Namespace) -> None:
    ts = now_iso()
    with connect(Path(args.db)) as con:
        cur = con.execute(
            """INSERT INTO leads
               (company, contact_name, role, email, website, lead_source, icp_score,
                qualification_status, stage, deal_value_php, deal_value_usd, probability,
                closed_revenue_php, next_followup_date, evidence_url, notes, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                args.company, args.contact_name, args.role, args.email, args.website,
                args.lead_source, args.icp_score, args.qualification_status, args.stage,
                args.deal_value_php, args.deal_value_usd, args.probability,
                0.0, args.next_followup_date, args.evidence_url, args.notes, ts, ts,
            ),
        )
        print(json.dumps({"id": cur.lastrowid, "company": args.company, "stage": args.stage}))


def cmd_qualify(args: argparse.Namespace) -> None:
    with connect(Path(args.db)) as con:
        con.execute(
            "UPDATE leads SET icp_score=?, qualification_status=?, notes=CASE WHEN ?!='' THEN ? ELSE notes END, updated_at=? WHERE id=?",
            (args.icp_score, args.status, args.notes, args.notes, now_iso(), args.lead_id),
        )
        print(json.dumps({"lead_id": args.lead_id, "icp_score": args.icp_score, "status": args.status}))


def cmd_set_stage(args: argparse.Namespace) -> None:
    with connect(Path(args.db)) as con:
        con.execute(
            "UPDATE leads SET stage=?, probability=COALESCE(?, probability), closed_revenue_php=COALESCE(?, closed_revenue_php), next_followup_date=CASE WHEN ?!='' THEN ? ELSE next_followup_date END, updated_at=? WHERE id=?",
            (args.stage, args.probability, args.closed_revenue_php, args.next_followup_date, args.next_followup_date, now_iso(), args.lead_id),
        )
        print(json.dumps({"lead_id": args.lead_id, "stage": args.stage}))


def cmd_log_interaction(args: argparse.Namespace) -> None:
    with connect(Path(args.db)) as con:
        cur = con.execute(
            "INSERT INTO interactions (lead_id, channel, direction, summary, occurred_at) VALUES (?, ?, ?, ?, ?)",
            (args.lead_id, args.channel, args.direction, args.summary, now_iso()),
        )
        print(json.dumps({"interaction_id": cur.lastrowid, "lead_id": args.lead_id}))


def cmd_save_draft(args: argparse.Namespace) -> None:
    body = Path(args.body_file).read_text(encoding="utf-8") if args.body_file else args.body
    if not body:
        print("ERROR: draft body required via --body or --body-file", file=sys.stderr)
        raise SystemExit(1)
    with connect(Path(args.db)) as con:
        cur = con.execute(
            """INSERT INTO outreach_drafts (lead_id, sequence_step, channel, subject, body, approval_status, created_at)
               VALUES (?, ?, ?, ?, ?, 'PENDING_HUMAN_APPROVAL', ?)""",
            (args.lead_id, args.step, args.channel, args.subject, body, now_iso()),
        )
        con.execute(
            "UPDATE leads SET stage=CASE WHEN stage IN ('NEW','RESEARCHED') THEN 'AWAITING_APPROVAL' ELSE stage END, updated_at=? WHERE id=?",
            (now_iso(), args.lead_id),
        )
        print(json.dumps({"draft_id": cur.lastrowid, "lead_id": args.lead_id, "approval_status": "PENDING_HUMAN_APPROVAL"}))


def cmd_save_proposal(args: argparse.Namespace) -> None:
    with connect(Path(args.db)) as con:
        cur = con.execute(
            "INSERT INTO proposals (lead_id, title, pricing_summary, file_path, status, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (args.lead_id, args.title, args.pricing_summary, args.file_path, args.status, now_iso()),
        )
        print(json.dumps({"proposal_id": cur.lastrowid, "lead_id": args.lead_id, "status": args.status}))


def cmd_followups(args: argparse.Namespace) -> None:
    with connect(Path(args.db)) as con:
        rows = con.execute(
            "SELECT id, company, stage, deal_value_php, next_followup_date FROM leads WHERE next_followup_date != '' ORDER BY next_followup_date ASC"
        ).fetchall()
    print(json.dumps([dict(r) for r in rows], indent=2))


def compute_summary(db_path: Path) -> dict:
    if not db_path.exists():
        return {"leads": 0, "qualified": 0, "pending_drafts": 0, "proposals": 0, "pipeline_php": 0.0, "weighted_php": 0.0, "closed_php": 0.0}
    with connect(db_path) as con:
        leads = con.execute("SELECT count(*) FROM leads").fetchone()[0]
        qualified = con.execute("SELECT count(*) FROM leads WHERE qualification_status='QUALIFIED'").fetchone()[0]
        pending_drafts = con.execute("SELECT count(*) FROM outreach_drafts WHERE approval_status='PENDING_HUMAN_APPROVAL'").fetchone()[0]
        proposals = con.execute("SELECT count(*) FROM proposals").fetchone()[0]
        sums = con.execute(
            "SELECT COALESCE(SUM(deal_value_php),0), COALESCE(SUM(deal_value_php*probability),0), COALESCE(SUM(closed_revenue_php),0) FROM leads WHERE stage != 'LOST'"
        ).fetchone()
    return {
        "leads": leads,
        "qualified": qualified,
        "pending_drafts": pending_drafts,
        "proposals": proposals,
        "pipeline_php": round(float(sums[0]), 2),
        "weighted_php": round(float(sums[1]), 2),
        "closed_php": round(float(sums[2]), 2),
    }


def cmd_summary(args: argparse.Namespace) -> None:
    print(json.dumps(compute_summary(Path(args.db)), indent=2))


def cmd_export_md(args: argparse.Namespace) -> None:
    db_path = Path(args.db)
    out_path = Path(args.out)
    s = compute_summary(db_path)
    with connect(db_path) as con:
        leads = con.execute("SELECT * FROM leads ORDER BY icp_score DESC, id ASC").fetchall()
        drafts = con.execute("SELECT d.id, l.company, d.sequence_step, d.channel, d.subject, d.approval_status FROM outreach_drafts d JOIN leads l ON l.id=d.lead_id ORDER BY d.id ASC").fetchall()
        props = con.execute("SELECT p.id, l.company, p.title, p.pricing_summary, p.status, p.file_path FROM proposals p JOIN leads l ON l.id=p.lead_id ORDER BY p.id ASC").fetchall()
    lines = [
        "# Startup OS Sales Pipeline",
        "",
        f"Updated: {now_iso()}",
        "",
        "## Summary",
        f"- Total leads: {s['leads']} ({s['qualified']} qualified)",
        f"- Pipeline value (PHP): {s['pipeline_php']:,.2f}",
        f"- Weighted pipeline (PHP): {s['weighted_php']:,.2f}",
        f"- Closed revenue (PHP): {s['closed_php']:,.2f}",
        f"- Outreach drafts pending human approval: {s['pending_drafts']}",
        f"- Proposals tracked: {s['proposals']}",
        "",
        "## Leads",
        "| ID | Company | Contact | Source | ICP | Qual | Stage | Deal PHP | Prob | Follow-up | Evidence |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in leads:
        ev = f"[link]({r['evidence_url']})" if r["evidence_url"] else ""
        lines.append(
            f"| {r['id']} | {r['company']} | {r['contact_name']} | {r['lead_source']} | {r['icp_score']} | "
            f"{r['qualification_status']} | {r['stage']} | {r['deal_value_php']:,.0f} | {r['probability']:.2f} | {r['next_followup_date']} | {ev} |"
        )
    lines.extend(["", "## Outreach Drafts (Approval Gate Active)", "| ID | Company | Step | Channel | Subject | Status |", "|---|---|---|---|---|---|"])
    for d in drafts:
        lines.append(f"| {d['id']} | {d['company']} | {d['sequence_step']} | {d['channel']} | {d['subject']} | `{d['approval_status']}` |")
    lines.extend(["", "## Proposals", "| ID | Company | Title | Pricing | Status | File |", "|---|---|---|---|---|---|"])
    for p in props:
        lines.append(f"| {p['id']} | {p['company']} | {p['title']} | {p['pricing_summary']} | {p['status']} | `{p['file_path']}` |")
    lines.append("")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"OK exported pipeline: {out_path} ({len(leads)} leads, {len(drafts)} drafts, {len(props)} proposals)")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Hermes Startup OS CRM (propose-don't-send)")
    p.add_argument("--db", default=str(DEFAULT_DB), help="Path to SQLite CRM DB")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("init")

    al = sub.add_parser("add-lead")
    al.add_argument("--company", required=True)
    al.add_argument("--contact-name", default="")
    al.add_argument("--role", default="")
    al.add_argument("--email", default="")
    al.add_argument("--website", default="")
    al.add_argument("--lead-source", default="public-web")
    al.add_argument("--icp-score", type=int, default=0)
    al.add_argument("--qualification-status", default="UNQUALIFIED")
    al.add_argument("--stage", default="NEW")
    al.add_argument("--deal-value-php", type=float, default=0.0)
    al.add_argument("--deal-value-usd", type=float, default=0.0)
    al.add_argument("--probability", type=float, default=0.1)
    al.add_argument("--next-followup-date", default="")
    al.add_argument("--evidence-url", default="")
    al.add_argument("--notes", default="")

    q = sub.add_parser("qualify")
    q.add_argument("--lead-id", type=int, required=True)
    q.add_argument("--icp-score", type=int, required=True)
    q.add_argument("--status", required=True, choices=["UNQUALIFIED", "QUALIFIED", "DISQUALIFIED", "NURTURE"])
    q.add_argument("--notes", default="")

    st = sub.add_parser("set-stage")
    st.add_argument("--lead-id", type=int, required=True)
    st.add_argument("--stage", required=True)
    st.add_argument("--probability", type=float, default=None)
    st.add_argument("--closed-revenue-php", type=float, default=None)
    st.add_argument("--next-followup-date", default="")

    li = sub.add_parser("log-interaction")
    li.add_argument("--lead-id", type=int, required=True)
    li.add_argument("--channel", required=True)
    li.add_argument("--direction", required=True, choices=["INBOUND", "OUTBOUND", "INTERNAL"])
    li.add_argument("--summary", required=True)

    sd = sub.add_parser("save-draft")
    sd.add_argument("--lead-id", type=int, required=True)
    sd.add_argument("--step", type=int, default=1)
    sd.add_argument("--channel", default="email")
    sd.add_argument("--subject", default="")
    sd.add_argument("--body", default="")
    sd.add_argument("--body-file", default="")

    sp = sub.add_parser("save-proposal")
    sp.add_argument("--lead-id", type=int, required=True)
    sp.add_argument("--title", required=True)
    sp.add_argument("--pricing-summary", required=True)
    sp.add_argument("--file-path", default="")
    sp.add_argument("--status", default="DRAFT")

    sub.add_parser("followups")
    sub.add_parser("summary")

    em = sub.add_parser("export-md")
    em.add_argument("--out", default=str(DEFAULT_MD))
    return p


def main() -> int:
    reject_autonomous_send(sys.argv[1:])
    args = build_parser().parse_args()
    if args.cmd == "init":
        init_db(Path(args.db))
    elif args.cmd == "add-lead":
        cmd_add_lead(args)
    elif args.cmd == "qualify":
        cmd_qualify(args)
    elif args.cmd == "set-stage":
        cmd_set_stage(args)
    elif args.cmd == "log-interaction":
        cmd_log_interaction(args)
    elif args.cmd == "save-draft":
        cmd_save_draft(args)
    elif args.cmd == "save-proposal":
        cmd_save_proposal(args)
    elif args.cmd == "followups":
        cmd_followups(args)
    elif args.cmd == "summary":
        cmd_summary(args)
    elif args.cmd == "export-md":
        cmd_export_md(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
