#!/usr/bin/env python3
"""Is every Hermes agent callable, and does it own the tools its role needs?

Two layers, because they fail independently:
  config  - what the profile declares (model, MCP servers, toolset allowlist)
  probe   - a real one-shot under that profile's HERMES_HOME, which proves the
            route works and reports how many mcp__ tools the agent can see

Usage:
  python3 check_agent_readiness.py             # config + live probe (all agents)
  python3 check_agent_readiness.py --config    # config only, no model calls
  python3 check_agent_readiness.py --only qa,engineering
Exit 1 when an agent is uncallable or a role is missing a capability it needs.
"""
import glob, json, os, re, subprocess, sys

HERMES = os.path.expanduser("~/.hermes")
BASE = f"{HERMES}/profiles"
TIMEOUT = int(os.environ.get("READINESS_TIMEOUT", "240"))

PROBE = ("Reply 'READY' on the first line, then one line naming your role, then "
         "'MCP=<n>' where n is how many mcp__ tools you can see.")

# What each role cannot do its job without. Missing = gap the orchestrator fixes
# by granting the minimal addition to that profile's config.
NEEDS = {
    "engineering":   {"toolsets": ["terminal", "file", "code_execution"], "mcp": ["codegraph"]},
    "codingprofile": {"toolsets": ["terminal", "file", "code_execution"], "mcp": ["codegraph"]},
    "qa":            {"toolsets": ["terminal", "browser"], "mcp": ["codegraph"]},
    "designer":      {"toolsets": ["image_gen", "browser", "vision"], "mcp": []},
    "documents":     {"toolsets": ["file", "terminal", "vision"], "mcp": []},
    "research":      {"toolsets": ["web"], "mcp": ["firecrawl"]},
    "finance":       {"toolsets": ["web", "terminal"], "mcp": []},
    "trading":       {"toolsets": ["web", "terminal"], "mcp": []},
    "marketing":     {"toolsets": ["web"], "mcp": ["firecrawl"]},
    "sales":         {"toolsets": ["web"], "mcp": ["firecrawl"]},
    "channel":       {"toolsets": ["web", "video_gen"], "mcp": []},
    "learning":      {"toolsets": ["web"], "mcp": []},
    "local":         {"toolsets": ["terminal", "file"], "mcp": []},
    "__root__":      {"toolsets": ["terminal", "file"], "mcp": []},
}


def load(path):
    import yaml
    return yaml.safe_load(open(path, errors="replace")) or {}


def agents(only=None):
    out = [("__root__", HERMES)]
    for d in sorted(glob.glob(f"{BASE}/*/")):
        out.append((os.path.basename(d.rstrip("/")), d.rstrip("/")))
    if only:
        keep = set(only) | ({"__root__"} if "root" in only or "default" in only else set())
        out = [a for a in out if a[0] in keep]
    return out


def probe(home):
    env = dict(os.environ, HERMES_HOME=home)
    try:
        p = subprocess.run(["hermes", "-z", PROBE, "--yolo"],
                           env=env, cwd="/tmp", capture_output=True, text=True, timeout=TIMEOUT)
        text = (p.stdout or "") + (p.stderr or "")
    except subprocess.TimeoutExpired:
        return False, 0, f"timeout {TIMEOUT}s"
    ready = bool(re.search(r"^\s*READY\b", text, re.M))
    m = re.search(r"MCP\s*=\s*(\d+)", text)
    count = int(m.group(1)) if m else len(set(re.findall(r"mcp__\w+?:?", text)))
    return ready, count, ("ok" if ready else text.strip().splitlines()[-1][:120] if text.strip() else "no output")


def main():
    config_only = "--config" in sys.argv
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    rows, failures = [], 0

    for name, home in agents(only):
        cfg_path = f"{home}/config.yaml"
        if not os.path.exists(cfg_path):
            rows.append(dict(agent=name, status="NO CONFIG", model="", mcp="", gaps="config.yaml missing"))
            failures += 1
            continue
        cfg = load(cfg_path)
        model = (cfg.get("model") or {}).get("default", "?")
        mcp_cfg = list((cfg.get("mcp_servers") or {}).keys())
        enabled = [k for k, v in (cfg.get("mcp_servers") or {}).items()
                   if not (isinstance(v, dict) and v.get("enabled") is False)]
        cli = ((cfg.get("platform_toolsets") or {}).get("cli") or [])
        need = NEEDS.get(name, {"toolsets": [], "mcp": []})
        missing_ts = [t for t in need["toolsets"] if cli and t not in cli]
        missing_mcp = [m for m in need["mcp"] if m not in enabled]
        gaps = []
        if missing_ts:
            gaps.append("toolsets:" + ",".join(missing_ts))
        if missing_mcp:
            gaps.append("mcp:" + ",".join(missing_mcp))

        status, seen, detail = "config-only", None, ""
        if not config_only:
            ok, seen, detail = probe(home)
            status = "callable" if ok else "UNCALLABLE"
            if not ok:
                failures += 1
        if gaps:
            failures += 1
        rows.append(dict(agent=name, status=status, model=model,
                         mcp=f"{len(enabled)} enabled" + (f" / sees {seen}" if seen is not None else ""),
                         gaps="; ".join(gaps) or "-", detail=detail))

    w = max(len(r["agent"]) for r in rows)
    print(f"{'agent':<{w}}  {'status':<12} {'model':<22} {'mcp':<22} gaps")
    for r in rows:
        print(f"{r['agent']:<{w}}  {r['status']:<12} {r['model']:<22} {r['mcp']:<22} {r['gaps']}")
    bad = [r for r in rows if r["status"] in ("UNCALLABLE", "NO CONFIG") or r["gaps"] != "-"]
    if bad:
        print("\nFIXES:")
        for r in bad:
            print(f"  {r['agent']}: {r['status'] if r['status'] != 'callable' else 'gap'} -> {r['gaps']} {r.get('detail','')}")
    print(f"\n{len(rows)} agents, {failures} issue(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
