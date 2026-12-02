---
name: xkiro-agent-harness
description: Use xKCode CLI as an agent shell with our skills and MCPs.
---

# xKiro agent harness (xKCode CLI)

Run xKCode CLI 2.0.1 as a third agent shell alongside `hermes` and `claude`, with the same
skills and discovery tools. Installed as `xkiro` on PATH.

```bash
xkiro "fix the failing test in this repo"
xkiro -p "<prompt>" --cwd /path --mode yolo
```

## What is wired

| Piece | How |
|---|---|
| Launcher | `~/.local/bin/xkiro` (auto-starts the shim, then execs `zcode.cjs`) |
| Model | CommandCode `deepseek/deepseek-v4.1-flash` via a loopback model shim on `:4141` |
| Skills | `~/.agents/skills/` — flat symlinks over `~/.hermes/skills` (607) |
| MCP | Hermes' enabled servers, mirrored by `xkcode_mcp_sync.py` — but trimmed for cost (see Pitfalls) |
| OAuth MCP | `~/.local/bin/mcp-oauth-proxy` bridges supabase/vercel/stripe/twelve-data over stdio |
| Skill picker | MCP `skill-find` → `~/.local/bin/skill-find-mcp` (`skill_find`, `skill_read`, `catalog_size`) |
| LightRAG | MCP `lightrag` → `~/.local/bin/lightrag-mcp` → `~/.hermes/scripts/lightrag_mcp.py` |
| CodeGraph | MCP `codegraph` → `codegraph serve --mcp` |
| Config | `~/.xkcode/cli/config.json` |
| Instructions | `~/.xkcode/AGENTS.md` — the global SOUL.md analogue for the main session |
| Subagents | `~/.xkcode/agents/*.md` — launchable specialist profiles |

### MCP parity: additive sync, never a wholesale overwrite

`~/.hermes/scripts/xkcode_mcp_sync.py` converts Hermes' `mcp_servers` block into xKCode's
schema, health-checks each stdio server with a real `initialize` handshake, and writes
`~/.xkcode/cli/config.json`. Run it after adding a server in Hermes; nightly
`discovery_refresh.py` also calls it.

**Cost tuning means hand-editing this file, so the sync MUST preserve hand-edits.** It runs nightly
and rewrites `mcp` and `skills`; if it rebuilds them from Hermes' config alone it silently undoes
every optimisation. Three rules the script must hold (it now does):

1. **Preserve servers absent from Hermes' config** instead of dropping them — `skill-find` lives only
   in xkcode (Hermes has `skills_list(query=)` natively), so a rebuild deletes xkcode's only skill
   picker.
2. **Honour an explicit `enabled: false`** rather than defaulting back to Hermes' `enabled: true`, or a
   disabled 529k-token server returns at 03:00.
3. **Preserve `skills.enabled` / `skills.roots`** from the existing file, not a hardcoded default.

After any hand-edit, run the sync once and re-read the file to confirm the edit survived — a nightly
job that reverts your change is indistinguishable from a change that never applied. Symptom to watch
for: a tool count that matches the pre-optimisation number.


Two schema differences it handles:

- **OAuth.** xKCode's `http` transport takes static headers, so an OAuth server dies when its
token expires. Those servers are bridged: `mcp-oauth-proxy <name>` reads the token Hermes
already obtained (`~/.hermes/mcp-tokens/<name>.json`), refreshes it via the stored
`refresh_token` + client registration, and forwards JSON-RPC over stdio. No re-auth, no
browser.
- **Cloudflare.** `mcp.supabase.com` answers urllib's default User-Agent with `403 Error
  1010`. The proxy sends a browser UA. Same trap as xKiro API calls.

Verify the wiring end to end:

```bash
python3 ~/.hermes/skills/xkiro-agent-harness/scripts/check_wiring.py
xkiro -p "Reply with two lines: your model id, and how many skills you can see. No tools." --cwd /tmp --mode yolo
# expect: xkiro/deepseek/deepseek-v4.1-flash  /  ~620
```

## The model-pinning trap (read before changing providers)

xKCode resolves its default model with `resolveInitialModelSelection`: if the configured
`defaultModelSelection` is absent from the registry **or carries no selectable reasoning
level**, it silently falls back to *the first visible model in the provider catalog*. That is
why it kept running `claude-sonnet-5-5` (and 400ing on CommandCode's chat endpoint) no matter
what `provider_config.json` said. `manualProviderModelRules` does not fix it.

The working fix is to make the catalog contain exactly one model: `~/.hermes/xkiro/shim.py`
is a 70-line loopback proxy that filters `/models` down to one id and streams every other
request straight through to `https://api.commandcode.ai/provider/v1`. Point xkcode at it:

```bash
export XKIRO_API_KEY=x-shim
export XKIRO_BASE_URL=http://127.0.0.1:4141
```

The shim only filters the model list — it never touches prompts, responses or tool calls.
Shape note: xkcode appends `/v1` to `XKIRO_BASE_URL`, so the shim strips a leading `/v1/`
before forwarding.

## Headless invocation

```bash
export XKCODE_BUILTIN_PROVIDER_CONFIG_FILE=/opt/xKCode/resources/config/provider/zcode-builtin.json
node /opt/xKCode/resources/glm/zcode.cjs -p "<prompt>" --cwd <dir> --mode yolo --no-color
```

`--mode yolo` = no permission prompts (headless needs this). The Electron app normally injects
the built-in provider catalog path; the CLI does not, hence the env var.

## Pitfalls

- **Tool schemas dominate the token bill.** Every enabled MCP server's schemas are injected into
  EVERY request, byte-identical whatever the task — the model pays for the declaration whether or not
  it calls the tool. Measured on a one-word prompt: 928 tools = 346,555 tok of a 377,922-tok turn
  (98%), against ~5.5k for system prompt + conversation combined. Audit per server with
  `python3 ~/.hermes/skills/workflow/skill-discovery-economy/scripts/mcp_tool_schema_sizes.py`
  before optimising anything else; disabling one rare-use server buys more than the entire skill
  catalog costs. Cutting `vercel` + `craft-anything` takes a turn from ~348k to ~63k.
- **The only working lever is the number of enabled servers.** Verify any claimed filtering mechanism
  by re-counting the tools actually declared, not by reading the config or the flag's docs: a
  `--disallowedTools mcp__<server>__*` style prefix left the tool count unchanged here. Weigh cost
  against capability before cutting, and prefer a reversible `enabled: false` over uninstalling.
- **`toolSearchMode: "auto"` does not defer schemas.** It lives in `~/.xkcode/v2/setting.json` (the
  desktop app's preferences, not `config.json`) and made zero measurable difference to a CLI turn.
  Do not count on it; the only working lever is the number of enabled servers.
- **`skills.roots` scans the whole home.** Left at `["/home/attila"]` it indexes thousands of
  unrelated SKILL.md files and renders a full path per skill. Prefer `skills.enabled: false` with
  `skill-find-mcp` for discovery — but note the native `Skill` tool dies with it, so `skill_read`
  becomes the only loader and `~/.xkcode/AGENTS.md` must be rewritten to say so.
- **Measuring turns: `started_at` is epoch MILLISECONDS** in `model_usage`. A seconds-based marker
  silently matches every row and makes the delta meaningless. Sum `input_tokens` across all rows in
  one run; a single call varies by ~7k and one config measured higher than its own baseline.
- **Memory.** One xkcode process can exceed the 4GB Hermes worker cgroup at 4-way concurrency.
  Batch runs go under `systemd-run --user --unit=... --property=MemoryMax=12G`.
- **Plugin blob.** 14 MCP plugins are enabled by default (computer-use, android-emulator,
  blender, jupyter...). They cost ~6.5s of connect time per cell. Trim via
  `plugins.enabledPlugins` in `~/.xkcode/cli/config.json`.
- **Skill roots are shallow.** xKCode scans `<root>/.agents/skills/SKILL.md` and
  `<root>/.agents/skills/<name>/SKILL.md` — one level, symlinks followed. Our tree is up to 3
  deep with two name collisions, so `xkcode_skill_sync.py` flattens it. Re-run after adding
  skills; nightly `discovery_refresh.py` does it automatically.
- **mcp 2.x renamed FastMCP.** `from mcp.server.fastmcp import FastMCP` raises a migration
  error; use `from mcp.server.mcpserver import MCPServer`. The `mcp` package lives in the
  Hermes venv (`~/.hermes/installs/*/environments/*/venv`), whose path changes on
  `hermes update` — hence the `lightrag-mcp` resolver wrapper.
- **xKiro's own API is not usable for the agent.** The plan is expired: every model 403s
  ("requires an active paid plan or real deposited balance"). The harness name is xKCode; the
  provider is CommandCode.
- **Usage truth** lives in `~/.xkcode/cli/db/db.sqlite` (`model_usage` joined to `session`),
  not in stdout.

## Subagents (`~/.xkcode/agents/*.md`)

xkcode launches profile-backed subagents from `~/.xkcode/agents/` (global) and
`<workdir>/.xkcode/agents/` (project). Each is a markdown file: YAML frontmatter
(`name` must equal the filename stem, `description`, `color`, `tools`) plus the body as the system
prompt. Eight domain specialists are installed: engineering, designer, qa, research, documents,
finance, marketing, sales.

**The trap: a malformed profile is dropped silently** — no error at launch, the agent simply never
appears. A bad `color`, a `name` disagreeing with the filename, or a typo'd tool name all fail
quietly. Always validate:

```bash
python3 ~/.hermes/scripts/check_xkcode_agents.py   # 8 agents, 0 broken
```

A listed name is not proof it runs; a real launch returns an id like `agent_52c2ffbb-...`.

Full format, valid enums/tool names, the tool-allowlist pattern for enforcing role independence,
and the rules for porting Hermes `SOUL.md` profiles into these:
**`references/subagent-profiles.md`**.

## Refreshing

```bash
python3 ~/.hermes/scripts/xkcode_skill_sync.py   # after adding/removing skills
python3 ~/.hermes/scripts/xkcode_mcp_sync.py     # after adding/removing MCP servers
python3 ~/.hermes/skills/xkiro-agent-harness/scripts/check_wiring.py   # verify
```

Nightly cron `d41d3840aec4` (discovery_refresh) runs both syncs plus LightRAG indexing.

## Instruction file and subagent profiles

`~/.xkcode/AGENTS.md` is xkcode's global user-instructions slot (the SOUL.md analogue), resolved
from `$HOME`, 100 KB cap, read via `rVa()` in `zcode.cjs`. It is separate from the per-agent profiles
in `~/.xkcode/agents/`.

It is a **protected agent-instruction file**: a write needs explicit user approval, and an approval
prompt that times out counts as *not consented* — do not retry through another path. Once written it
lives outside the hermes-agent repo, so `hermes update` does not touch it and no re-apply step is
needed.
