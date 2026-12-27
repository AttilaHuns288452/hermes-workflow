#!/usr/bin/env python3
"""Call the running flow-mcp owner over its localhost HTTP API.

Usage:
    flow_api.py health
    flow_api.py status '{"detailed": true}'
    flow_api.py generate @scenes.json

POSTs to http://127.0.0.1:8787/api/<method> with the x-flow-token header read from
~/.flow-mcp/token. Never print the token. A file argument is read with an @ prefix.
"""
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

TOKEN_FILE = Path.home() / ".flow-mcp" / "token"
BASE = "http://127.0.0.1:8787/api"


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    method = sys.argv[1]
    if method == "health":
        with urllib.request.urlopen(f"{BASE}/health", timeout=10) as r:
            print(r.read().decode())
        return 0
    raw = sys.argv[2] if len(sys.argv) > 2 else "{}"
    if raw.startswith("@"):
        raw = Path(raw[1:]).read_text()
    token = TOKEN_FILE.read_text().strip()
    req = urllib.request.Request(
        f"{BASE}/{method}",
        data=raw.encode(),
        headers={"content-type": "application/json", "x-flow-token": token},
        method="POST",
    )
    timeout = float(sys.argv[3]) if len(sys.argv) > 3 else 120
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read().decode()
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        print(body)
        return 1
    try:
        print(json.dumps(json.loads(body), indent=2))
    except ValueError:
        print(body)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
