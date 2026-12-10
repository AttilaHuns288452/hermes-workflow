#!/usr/bin/env python3
"""Derive the failure ledger from what the system already records.

Sources: cron executions + incidents, async_delegations, error log, disk, db.
Nothing is self-reported by an agent: every row has a machine origin.

  python3 check_ops_health.py            # report + append new findings to ledger
  python3 check_ops_health.py --dry-run  # report only
  python3 check_ops_health.py --json

Exit 1 when a hard threshold is crossed, so cron/CI can gate on it.
"""
import json, os, re, sqlite3, subprocess, sys, time
from hashlib import sha1

HOME = os.path.expanduser("~")
DB = f"{HOME}/.hermes/state.db"
CRON_DB = f"{HOME}/.hermes/cron/executions.db"
ERRLOG = f"{HOME}/.hermes/logs/errors.log"
LEDGER = f"{HOME}/.hermes/ops-failures.jsonl"
LOOKBACK_H = 24
DB_WARN_MB, DB_FAIL_MB = 2500, 4000
DISK_FAIL_PCT = 10

# ponytail: keyword heuristic, replace with per-component parsers only if the
# misclassification rate actually matters.
CLASSES = [
    ("infra", ("disk", "memory", "oom", "no such file", "permission denied", "cgroup")),
    ("external", ("timeout", "connection", "dns", "502", "503", "rate limit", "insufficient credits")),
    ("model", ("400", "401", "403", "model", "context length", "token")),
    ("mcp", ("mcp", "tool not found", "toolset")),
    ("plugin", ("plugin", "hook")),
    ("skill", ("skill",)),
    ("routing", ("delegat", "fallback", "route")),
]


def classify(err):
    low = (err or "").lower()
    for name, keys in CLASSES:
        if any(k in low for k in keys):
            return name
    return "unknown"


def fingerprint(*parts):
    return sha1("|".join(str(p) for p in parts)[:400].encode()).hexdigest()[:16]


def iso(dt):
    return time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(dt))


def rows(sql, params=(), db=DB):
    try:
        return sqlite3.connect(f"file:{db}?mode=ro", uri=True).execute(sql, params).fetchall()
    except sqlite3.Error:
        return []


def cron_failures(since_iso):
    out = []
    for jid, status, started, err in rows(
            "SELECT job_id, status, started_at, COALESCE(error,'') FROM executions "
            "WHERE started_at >= ? AND lower(status) NOT IN ('completed','ok','success','running','claimed') "
            "ORDER BY started_at DESC LIMIT 50", (since_iso,), CRON_DB):
        out.append(dict(component="cron", ref=jid, detail=f"{status}: {err[:160]}", when=started))
    for jid, sig, err in rows(
            "SELECT job_id, error_sig, error FROM cron_incidents "
            "WHERE closed_at IS NULL AND last_seen_at >= ? AND (acked_at IS NULL OR acked_at < last_seen_at) "
            "ORDER BY last_seen_at DESC LIMIT 50", (since_iso,), CRON_DB):
        out.append(dict(component="cron_incident", ref=f"{jid}/{sig}", detail=err[:160], when=since_iso))
    return out


def delegation_failures(since_ts):
    return [dict(component="delegation", ref=d, detail=f"state={s} at {iso(t)}", when=iso(t))
            for d, s, t in rows("SELECT delegation_id, state, COALESCE(completed_at,updated_at) FROM async_delegations "
                                "WHERE dispatched_at >= ? AND state NOT IN ('completed','delivered') "
                                "ORDER BY dispatched_at DESC LIMIT 50", (since_ts,))]


def log_failures(since_ts):
    if not os.path.exists(ERRLOG):
        return []
    cut = time.strftime("%Y-%m-%d %H:%M", time.localtime(since_ts))
    pat = re.compile(r"(\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2})")
    out, seen = [], {}
    with open(ERRLOG, errors="replace") as fh:
        tail = fh.readlines()[-4000:]
    for line in tail:
        m = pat.search(line)
        if not m or m.group(1).replace("T", " ") < cut:
            continue
        if " ERROR " not in line and " CRITICAL " not in line:
            continue  # warnings are config noise here, not failures
        text = line.strip()[:200]
        key = re.sub(r"\d+", "#", text)[:120]
        if key in seen:
            seen[key]["n"] += 1
            continue
        seen[key] = dict(component="log", ref=key[:40], detail=text, when=m.group(1), n=1)
        out.append(seen[key])
    return out[:30]


def tool_failures(since_ts):
    """Per-tool failure rate from the transcript itself, not from logs."""
    data = rows("""SELECT COALESCE(NULLIF(tool_name,''),'(unknown)'), COUNT(*),
                       SUM(CASE WHEN (json_valid(content) AND json_extract(content,'$.error') IS NOT NULL)
                                OR content LIKE '%Traceback (most recent call last)%'
                                OR (json_valid(content) AND CAST(json_extract(content,'$.exit_code') AS INTEGER) <> 0)
                           THEN 1 ELSE 0 END)
                FROM messages m JOIN sessions s ON s.id=m.session_id
                WHERE m.role='tool' AND s.started_at >= ? GROUP BY 1 HAVING COUNT(*) >= 3
                ORDER BY 3 DESC LIMIT 6""", (since_ts,))
    return [dict(tool=t, calls=c, errors=e or 0) for t, c, e in data]


def infra():
    out = []
    st = os.statvfs("/")
    total, free = st.f_blocks * st.f_frsize, st.f_bavail * st.f_frsize
    free_pct = 100 * free / total
    db_mb = os.path.getsize(DB) / 1e6 if os.path.exists(DB) else 0
    if free_pct < DISK_FAIL_PCT:
        out.append(dict(component="disk", ref="/", detail=f"{free_pct:.1f}% free", when=iso(time.time())))
    if db_mb > DB_WARN_MB:
        out.append(dict(component="state.db", ref="size", detail=f"{db_mb:.0f} MB", when=iso(time.time())))
    return out, dict(disk_free_pct=round(free_pct, 1), state_db_mb=round(db_mb), free_gb=round(free / 1e9, 1))


def ledger_seen():
    if not os.path.exists(LEDGER):
        return set()
    with open(LEDGER, errors="replace") as fh:
        return {json.loads(l).get("fp") for l in fh.readlines()[-5000:] if l.strip().startswith("{")}


def main():
    dry = "--dry-run" in sys.argv
    as_json = "--json" in sys.argv
    now = time.time()
    since_ts, since_iso = now - LOOKBACK_H * 3600, iso(now - LOOKBACK_H * 3600)

    found = cron_failures(since_iso) + delegation_failures(since_ts) + log_failures(since_ts)
    infra_rows, stats = infra()
    found += infra_rows
    tool_rows = tool_failures(since_ts)

    seen, new = ledger_seen(), []
    for f in found:
        f["fp"] = fingerprint(f["component"], f.get("ref", ""), f.get("detail", ""))
        f["class"] = classify(f.get("detail", ""))
        f["captured_at"] = iso(now)
        f["occurrences"] = f.get("n", 1)
        if f["fp"] not in seen:
            seen.add(f["fp"])
            new.append(f)
    if not dry and new:
        os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
        with open(LEDGER, "a") as fh:
            for f in new:
                fh.write(json.dumps(f) + "\n")

    crossing = stats["disk_free_pct"] < DISK_FAIL_PCT or stats["state_db_mb"] > DB_FAIL_MB

    if as_json:
        print(json.dumps(dict(stats=stats, open=len(found), new=len(new), rows=found), indent=1))
        return 1 if crossing else 0

    print(f"Ops health — last {LOOKBACK_H}h (sources: cron, delegations, log, disk, db)\n")
    print(f"  disk free      {stats['free_gb']} GB ({stats['disk_free_pct']}%)")
    print(f"  state.db       {stats['state_db_mb']} MB")
    print(f"  open issues    {len(found)}   new since last run: {len(new)}\n")
    if tool_rows:
        print("\n  tool failures (calls / errors, last %dh):" % LOOKBACK_H)
        for t in tool_rows:
            print(f"    {t['tool']:<24} {t['calls']:>6} / {t['errors']}")
    if found:
        print(f"\n  {'class':<10} {'component':<14} detail")
        for f in found:
            print(f"  {f['class']:<10} {f['component']:<14} {f['detail'][:110]}")
    else:
        print("  clean")
    if crossing:
        print("\nTHRESHOLD CROSSED (disk<10% or state.db>4GB)")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
