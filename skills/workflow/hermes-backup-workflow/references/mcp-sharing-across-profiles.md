# MCP Configuration Across Hermes Profiles

## Current rule

Each Hermes profile is its own `HERMES_HOME`. Profile configs do **not** inherit the
root `mcp_servers:` roster. A profile with no MCP block has no MCP tools. This is
intentional: role-scoped rosters keep tool schemas, credentials, and failure domains
small.

The root registry and the profile registries are separate surfaces:

```bash
hermes mcp list
HERMES_HOME="$HOME/.hermes/profiles/qa" hermes mcp list
HERMES_HOME="$HOME/.hermes/profiles/local" hermes mcp list
```

The current profile policy is:

| Profile | MCP roster |
|---|---|
| `channel` | `firecrawl` |
| `codingprofile` | `codegraph`, `firecrawl` |
| `designer` | `firecrawl`, `pagecast` |
| `documents` | `firecrawl`, `pagecast` |
| `engineering` | `codegraph`, `firecrawl`, `opensandbox` |
| `finance` | `firecrawl`, `llmquant-data` |
| `learning` | `firecrawl` |
| `local` | none, offline by design |
| `marketing` | `firecrawl`, `pagecast` |
| `qa` | `codegraph`, `firecrawl`, `pagecast` |
| `research` | `firecrawl`, `tinyfish` |
| `sales` | `firecrawl` |
| `trading` | `firecrawl`, `llmquant-data` |

Do not flatten these rosters into the root set. Add a server to a profile only when
that role needs it and the profile has the required environment variables.

## Credentials

`sync-hermes-credentials.py` copies only root `.env` variables referenced by each
profile's model/MCP configuration. It preserves profile-local settings and does not
copy `auth.json`; profile auth remains profile-local. After changing a route or
server, verify only the variable **names** and presence, never print credential values:

```bash
python3 - <<'PY'
from pathlib import Path
for p in sorted(Path.home().joinpath('.hermes/profiles').glob('*/.env')):
    names = sorted(line.split('=', 1)[0] for line in p.read_text().splitlines()
                   if '=' in line and line.strip() and not line.lstrip().startswith('#'))
    print(p.parent.name, names)
PY
```

## Deferred MCP tools

MCP schemas are discovered lazily. In a profile session, use the normal sequence:

1. Search for the MCP tool with `tool_search`.
2. Call the returned tool with a safe, read-only operation.
3. Verify the returned result, not just the registry entry.

A registry row alone proves configuration, not tool execution. `hermes mcp test <name>`
proves transport and tool discovery; a profile marker turn proves the profile can
actually use its route.

## Root versus profile checks

The root registry is useful for integrations owned by the orchestrator. Profile checks
are the acceptance test for specialists:

```bash
hermes mcp test codegraph
HERMES_HOME="$HOME/.hermes/profiles/engineering" hermes mcp test codegraph
HERMES_HOME="$HOME/.hermes/profiles/qa" hermes mcp test pagecast
HERMES_HOME="$HOME/.hermes/profiles/local" hermes mcp list
```

Expected behavior:

- enabled profile servers connect and expose tools;
- `local` stays MCP-free;
- disabled root servers are reported as disabled, not broken;
- a profile missing a required server is a scoped capability gap, not a reason to
  replicate the entire root registry.

## Historical note

Earlier versions of this document described Windows config inheritance and advised
removing `mcp_servers:` from profiles. That was wrong for the current isolated-profile
layout. Keep the old behavior only as historical context; do not apply it to Linux.
