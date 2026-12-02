# MCP servers and credentials across Hermes profiles

Each profile under `~/.hermes/profiles/<name>/` is its own HERMES_HOME with its own
`config.yaml`, `.env`, skills dir and state. There is **no config merge with the root**.

## The rule

A profile with no `mcp_servers:` block has ZERO MCP tools. It does not inherit the root roster.
The symptom is `HERMES_HOME=~/.hermes/profiles/<p> hermes mcp list` printing
`No MCP servers configured` while the root looks fully wired — and every specialist worker
then runs with no MCP capability at all.

Consequence: give each profile its own role-scoped roster.

| Profile | Typical roster |
|---------|----------------|
| qa | codegraph, pagecast, firecrawl |
| engineering | the qa set plus opensandbox |
| research | firecrawl, tinyfish |
| finance / trading | llmquant-data, firecrawl |
| designer / documents / marketing | firecrawl, pagecast |
| channel / learning / sales | firecrawl |
| local (offline Ollama tier) | none, by design |

Every `${KEY}` referenced by a server URL or env block must exist in that profile's `.env`
(firecrawl's `${FIRECRAWL_API_KEY}` expands from the profile env, not the root env).

## Verify from inside the profile

```bash
HERMES_HOME=~/.hermes/profiles/qa hermes mcp list      # roster, not root's
HERMES_HOME=~/.hermes/profiles/qa hermes mcp test codegraph
```

In a live profile session MCP tools are **deferred**: run `tool_search` before calling one, or
the model reports a false `MCP_MISSING` even when the server is wired and healthy.

## Credentials

`sync-hermes-credentials.py` copies only the root `.env` variables referenced by that profile's
model/MCP configuration. It preserves profile-local lines, writes the file `0600`, and does not
copy `auth.json` — profile auth stays profile-local. Verify names and presence only, never print
values:

```bash
for p in ~/.hermes/profiles/*/.env; do
  printf '%s %s\n' "$(basename "$(dirname "$p")")" "$(grep -c '=' "$p")"
done
stat -c '%a %n' ~/.hermes/profiles/*/.env
```

A variable the profile needs at runtime but never references in config is invisible to the sync —
that is why profile `.env` files are backed up before a rewrite.

## The old advice is wrong for this layout

Earlier notes said to delete `mcp_servers:` from profile configs so the root set "shines through".
That was true for an overlay-config layout, not for profile-HOME isolation: deleting the block
there produces zero MCP servers, not inheritance. Do not re-apply it.

## What is genuinely per-profile

| Item | Shared with root? |
|------|-------------------|
| `mcp_servers` | no — own roster required |
| `.env` | no — route-scoped subset |
| `auth.json` | no — profile-local |
| `skills/` | no — curated subset, its own dir |
| `plugins/` | no — plugins loaded per home |
| `system_prompt` / SOUL | no — intentional |
| `allowed_tools` | no — intentional restriction |
