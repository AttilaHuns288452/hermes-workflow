#!/usr/bin/env python3
"""Measure how many tokens each MCP server's tool schemas cost on every turn.

An agent that loads many MCP servers injects every tool schema into every request. One verbose
server can cost more than the entire skill catalog, so measure per server before cutting anything.

Usage:
    python3 mcp_tool_schema_sizes.py                 # xkcode's enabled servers
    python3 mcp_tool_schema_sizes.py --config PATH   # any config.json with mcp.servers
    python3 mcp_tool_schema_sizes.py --json

Reads the config, runs a real stdio `initialize` + `tools/list` handshake against each server, and
sizes `len(json.dumps(tool))` per tool. Sorted by cost, with each server's share of the total.

Exit 0 normally; 1 if every server failed to answer (a wiring problem, not a cost finding).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

DEFAULT_CONFIG = Path.home() / ".xkcode/cli/config.json"

PROBE = r'''
import json, subprocess, sys
cmd = json.loads(sys.argv[1])
try:
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL, text=True, bufsize=1)
    def send(o):
        p.stdin.write(json.dumps(o) + "\n"); p.stdin.flush()
    def read():
        return json.loads(p.stdout.readline())
    send({"jsonrpc": "2.0", "id": 1, "method": "initialize",
          "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                     "clientInfo": {"name": "probe", "version": "1"}}})
    read()
    send({"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}})
    send({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
    tools = read().get("result", {}).get("tools", [])
    sized = sorted(((len(json.dumps(t)), t.get("name")) for t in tools), reverse=True)
    print(json.dumps({"n": len(tools), "chars": len(json.dumps(tools)),
                      "biggest": sized[:5], "median": sorted(c for c, _ in sized)[len(sized) // 2] if sized else 0}))
    p.terminate()
except Exception as e:
    print(json.dumps({"n": -1, "chars": 0, "err": str(e)[:80]}))
'''


def resolve_python() -> str | None:
    """A python that can import nothing special (the probe is stdlib-only) — prefer the launcher's."""
    import glob
    for cand in sorted(glob.glob(str(Path.home() / ".hermes/installs/*/environments/*/venv/bin/python"))):
        if os.access(cand, os.X_OK):
            return cand
    return sys.executable


def probe(argv: list[str]) -> dict:
    py = resolve_python()
    env = {**os.environ, "PYTHONPATH": "", "PYTHONHOME": "", "VIRTUAL_ENV": ""}
    try:
        r = subprocess.run([py, "-c", PROBE, json.dumps(argv)], capture_output=True,
                           text=True, timeout=90, env=env)
        return json.loads((r.stdout or "").strip().split("\n")[-1])
    except Exception as e:
        return {"n": -1, "chars": 0, "err": str(e)[:80]}


def main() -> int:
    cfg_path = DEFAULT_CONFIG
    if "--config" in sys.argv:
        cfg_path = Path(sys.argv[sys.argv.index("--config") + 1]).expanduser()
    as_json = "--json" in sys.argv
    if not cfg_path.exists():
        print(f"no config at {cfg_path}", file=sys.stderr)
        return 1

    cfg = json.loads(cfg_path.read_text())
    servers = {n: s for n, s in (cfg.get("mcp", {}).get("servers") or {}).items()
               if s.get("enabled", True)}
    if not servers:
        print("no enabled servers in that config", file=sys.stderr)
        return 1

    rows = []
    for name, spec in servers.items():
        cmd = spec.get("command")
        if not cmd:
            rows.append({"server": name, "tools": None, "chars": 0,
                         "note": "no command (http/oauth transport)"})
            continue
        d = probe([cmd] + (spec.get("args") or []))
        rows.append({"server": name, "tools": d.get("n"), "chars": d.get("chars", 0),
                     "median": d.get("median", 0), "biggest": d.get("biggest", []),
                     "note": d.get("err", ""), "enabled": True})

    total = sum(r["chars"] or 0 for r in rows)
    rows.sort(key=lambda r: -(r["chars"] or 0))

    if as_json:
        print(json.dumps({"total_chars": total, "total_tok": total // 4, "servers": rows}, indent=1))
        return 0 if any(r["tools"] and r["tools"] > 0 for r in rows) else 1

    print(f"{len(rows)} enabled servers from {cfg_path}\n")
    print(f"{'server':18s} {'tools':>6s} {'schema chars':>13s} {'~tok':>8s} {'share':>7s}")
    for r in rows:
        share = f"{100 * r['chars'] / total:.1f}%" if total and r["chars"] else "-"
        print(f"{r['server']:18s} {str(r['tools']):>6s} {r['chars']:>13,} {r['chars'] // 4:>8,} {share:>7s}"
              + (f"   {r['note']}" if r.get("note") else ""))
    print(f"\nTOTAL {total:,} chars = ~{total // 4:,} tok of tool schema on EVERY turn")
    worst = next((r for r in rows if r["chars"]), None)
    if worst:
        print(f"largest: {worst['server']} ({worst['tools']} tools, "
              f"median schema {worst.get('median', 0):,} chars)")
        for c, n in (worst.get("biggest") or [])[:3]:
            print(f"   {c:9,} chars  {n}")
    return 0 if any(r["tools"] and r["tools"] > 0 for r in rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
