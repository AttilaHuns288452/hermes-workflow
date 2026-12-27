#!/usr/bin/env python3
"""Self-check: is xkiro wired to our model, skills and both MCP servers?

Run after any xkcode/plugin/config change. Exit 0 = all green.
"""
import glob, json, os, subprocess, sys, urllib.request

import yaml

JS = "/opt/xKCode/resources/glm/zcode.cjs"
ENV = {
    **os.environ,
    "XKCODE_BUILTIN_PROVIDER_CONFIG_FILE": "/opt/xKCode/resources/config/provider/zcode-builtin.json",
    "XKIRO_API_KEY": "x-shim",
    "XKIRO_BASE_URL": "http://127.0.0.1:4141",
}


def check(label, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {label}{(' -- ' + detail) if detail and not ok else ''}")
    return ok


def main() -> int:
    ok = True

    try:
        with urllib.request.urlopen("http://127.0.0.1:4141/models", timeout=5) as r:
            ids = [m["id"] for m in json.load(r)["data"]]
        ok &= check("model shim", ids == ["deepseek/deepseek-v4.1-flash"], str(ids))
    except Exception as e:
        ok &= check("model shim", False, f"unreachable ({e}); start ~/.hermes/xkiro/shim.py 4141")

    dst = os.path.expanduser("~/.agents/skills")
    names = os.listdir(dst) if os.path.isdir(dst) else []
    broken = [d for d in names if not os.path.isfile(os.path.join(dst, d, "SKILL.md"))]
    ok &= check("skills mirror", len(names) > 500 and not broken, f"{len(names)} links, {len(broken)} broken")

    # every external_dirs skill must be mirrored too, or xkiro silently loses a skill pack
    hcfg = yaml.safe_load(open(os.path.expanduser("~/.hermes/config.yaml"))) or {}
    missing_sk = []
    for root in ((hcfg.get("skills") or {}).get("external_dirs") or []):
        for p in glob.glob(os.path.join(root, "**", "SKILL.md"), recursive=True):
            n = os.path.basename(os.path.dirname(p))
            if os.path.isdir(os.path.join(dst, n)):
                continue
            # a local skill of the same name legitimately shadows it
            if os.path.isdir(os.path.expanduser(f"~/.hermes/skills/{n}")):
                continue
            missing_sk.append(n)
    ok &= check("external skills mirrored", not missing_sk, f"missing: {missing_sk[:5]}")

    cfg = json.load(open(os.path.expanduser("~/.xkcode/cli/config.json")))
    servers = cfg.get("mcp", {}).get("servers", {})
    enabled_xk = {k for k, v in servers.items() if v.get("enabled")}

    hermes_cfg = yaml.safe_load(open(os.path.expanduser("~/.hermes/config.yaml"))) or {}
    hermes_srv = hermes_cfg.get("mcp_servers") or {}
    enabled_h = {k for k, v in hermes_srv.items() if v.get("enabled", True)}

    missing = enabled_h - enabled_xk
    ok &= check(f"mcp parity ({len(enabled_h)} hermes servers)", not missing,
                f"missing: {sorted(missing)}")
    ok &= check("lightrag mcp", "lightrag" in enabled_xk, "not registered")
    ok &= check("skill roots", cfg.get("skills", {}).get("roots") == [os.path.expanduser("~")],
                 str(cfg.get("skills", {}).get("roots")))

    r = subprocess.run(["node", JS, "skills", "list"], capture_output=True, text=True,
                       env=ENV, timeout=120)
    first = (r.stdout or "").splitlines()[0] if r.stdout else ""
    ok &= check("skills list", "Available skills" in first, first or r.stderr[:120])

    print("\nALL GREEN" if ok else "\nWIRING INCOMPLETE")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
