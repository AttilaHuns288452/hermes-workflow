#!/usr/bin/env python3
"""One-page operational rollup from state.db, the cron store and the failure ledger.

No new collection: it aggregates what the system already writes.
  python3 ops_rollup.py            # markdown to stdout + ~/.hermes/ops-report.md
  python3 ops_rollup.py --hours 168
"""
import json, os, sqlite3, sys, time

HOME = os.path.expanduser("~")
DB = f"{HOME}/.hermes/state.db"
CRON_DB = f"{HOME}/.hermes/cron/executions.db"
LEDGER = f"{HOME}/.hermes/ops-failures.jsonl"
OUT = f"{HOME}/.hermes/ops-report.md"


def q(db, sql, params=()):
    try:
        return sqlite3.connect(f"file:{db}?mode=ro", uri=True).execute(sql, params).fetchall()
    except sqlite3.Error:
        return []


def hours():
    return int(sys.argv[sys.argv.index("--hours") + 1]) if "--hours" in sys.argv else 24


def main():
    h = hours()
    since = time.time() - h * 3600
    since_iso = time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(since))

    by_source = q(DB, """SELECT source, COUNT(*), SUM(input_tokens), SUM(output_tokens),
                                SUM(tool_call_count), SUM(estimated_cost_usd)
                         FROM sessions WHERE started_at>=? GROUP BY source ORDER BY 2 DESC""", (since,))
    models = q(DB, """SELECT model, COUNT(*), SUM(input_tokens+output_tokens)
                      FROM sessions WHERE started_at>=? AND model IS NOT NULL
                      GROUP BY model ORDER BY 2 DESC LIMIT 6""", (since,))
    deleg = q(DB, """SELECT state, COUNT(*) FROM async_delegations WHERE dispatched_at>=?
                     GROUP BY state""", (since,))
    cron = q(CRON_DB, """SELECT lower(status), COUNT(*) FROM executions WHERE started_at>=?
                         GROUP BY 1 ORDER BY 2 DESC""", (since_iso,))
    incidents = q(CRON_DB, """SELECT COUNT(*) FROM cron_incidents
                              WHERE closed_at IS NULL AND last_seen_at>=?""", (since_iso,))
    failures = []
    if os.path.exists(LEDGER):
        failures = [json.loads(l) for l in open(LEDGER, errors="replace").readlines()[-500:] if l.strip()]
    by_class = {}
    for f in failures:
        by_class[f.get("class", "?")] = by_class.get(f.get("class", "?"), 0) + 1

    st = os.statvfs("/")
    disk = dict(free_gb=round(st.f_bavail * st.f_frsize / 1e9, 1),
                free_pct=round(100 * st.f_bavail / st.f_blocks, 1))
    db_mb = round(os.path.getsize(DB) / 1e6)

    tin = sum(r[2] or 0 for r in by_source)
    tout = sum(r[3] or 0 for r in by_source)
    tools = sum(r[4] or 0 for r in by_source)
    L = [f"# Hermes operational rollup — last {h}h",
         f"\nGenerated {time.strftime('%Y-%m-%d %H:%M')} · sources: state.db, cron executions, ops-failures.jsonl\n",
         "## Load",
         "| source | sessions | in tok | out tok | tool calls |",
         "|---|---|---|---|---|"]
    for src, n, it, ot, tc, cost in by_source:
        L.append(f"| {src} | {n} | {it or 0:,} | {ot or 0:,} | {tc or 0:,} |")
    L.append(f"| **total** | **{sum(r[1] for r in by_source)}** | **{tin:,}** | **{tout:,}** | **{tools:,}** |")
    cost = sum(r[5] or 0 for r in by_source)
    L.append(f"\nBilled cost recorded: ${cost:.4f} (route is plan-flat; tokens are the real currency here).\n")

    L += ["## Models", "| model | sessions | tokens |", "|---|---|---|"]
    L += [f"| {m} | {n} | {t or 0:,} |" for m, n, t in models]

    L += ["\n## Delegation", "| state | count |", "|---|---|"]
    L += [f"| {s} | {n} |" for s, n in deleg] or ["| (none) | 0 |"]

    L += ["\n## Cron", "| status | runs |", "|---|---|"]
    L += [f"| {s} | {n} |" for s, n in cron]
    L.append(f"\nOpen cron incidents: {incidents[0][0] if incidents else 0}")

    L += ["\n## Failures by class (ledger)", "| class | entries |", "|---|---|"]
    L += [f"| {k} | {v} |" for k, v in sorted(by_class.items(), key=lambda x: -x[1])] or ["| (none) | 0 |"]

    L += ["\n## Infrastructure",
          f"- disk free: {disk['free_gb']} GB ({disk['free_pct']}%)",
          f"- state.db: {db_mb} MB",
          f"- ledger entries retained: {len(failures)}"]

    md = "\n".join(L) + "\n"
    open(OUT, "w").write(md)
    print(md)
    print(f"written: {OUT}")


if __name__ == "__main__":
    main()
