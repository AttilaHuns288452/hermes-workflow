---
name: hermes-cli-automation
description: Use when adding MCP servers or skills to Hermes.
---

# Hermes CLI Automation

Operating the Hermes CLI from inside an agent session: no TTY, no human at the prompt, and a tool result that must be real. Covers non-interactive registration of MCP servers and skills, and end-to-end verification in the app. For the full CLI command reference see the bundled `hermes-agent` skill; for per-server config quirks (Composio, Figma, Firecrawl, env-block secrets) see `mcp-integrations`.

## The confirmation-prompt rule (always-on)

Every `hermes ... add/install/create` subcommand can end in an interactive confirm. With no TTY the prompt reads EOF and the command CANCELS — while still exiting with plausible-looking output. Always pipe an answer, and always read the LAST line for `✓ Saved` vs `Cancelled` — exit code alone never proves the save landed.

- `printf 'Y\n' | hermes mcp add ...` works — both prompts ("Enable all N tools?" and "Save config anyway?") consume stdin.
- `hermes skills install <url>` does NOT accept piped input (TTY-bound confirm, exits `Installation cancelled`). Skip the installer: `curl -fsSL <raw SKILL.md url>` and write it directly to `~/.hermes/skills/<name>/SKILL.md` — the exact destination the installer uses — then confirm with `hermes skills list`.
- Registering BEFORE the backend works: `hermes mcp add` fails its connect probe, then asks "Save config anyway? [y/N]" and saves the entry DISABLED. There is no `hermes mcp enable` subcommand (the CLI offers only serve/add/remove/list/test/configure/login/reauth/picker/catalog/install) — flip it with `hermes config set mcp_servers.<name>.enabled true`, then `hermes mcp test <name>` once the backend is up.
- Disabling is config-only too: there is no `hermes mcp disable`. Use `hermes config set mcp_servers.<name>.enabled false` and confirm `hermes mcp list` shows `✗ disabled`.
- **A pipeline hides the real exit status.** `printf 'Y\n' | hermes mcp add ... | tail -3 || hermes config set ...` never runs the fallback: the last command in the pipe (`tail`) exits 0, so `||` sees success while the command that mattered failed. Run the recovery as its own call, or branch on the output text (`✓ Saved` vs `Cancelled`/error line).

## Registering a third-party MCP server (worked procedure)

1. **Read the repo's install docs.** Fetch raw files and release assets with `curl` into `/tmp` — `web_extract` is for HTML pages; raw file endpoints and binaries need curl. Check what the server actually exposes (the tool count in a README is a hypothesis).
2. **Probe the server standalone BEFORE registering.** Pipe JSON-RPC `initialize` + `tools/list` into the launch command: `scripts/probe_mcp_stdio.py -- <command> [args...]`. The tool count is your baseline; a server that won't answer standalone will never pass `hermes mcp test`.
3. **Python/PyPI server on a PEP 668 host:** isolated venv, never system python —
   `uv venv ~/.local/share/mcp-servers/<name>/.venv && uv pip install --python ~/.local/share/mcp-servers/<name>/.venv/bin/python <pypi-pkg>`
   Register with the venv interpreter in module form (works even when the package ships no console script):
   `printf 'Y\n' | hermes mcp add <name> --command <venv>/bin/python --args -m <pkg_module>`
   Pitfall: `--args` must be the LAST option (argparse `nargs=*` swallows trailing options into args); `--env` goes before it. There is no `--stdio` flag — anything unknown trailing after `--args` becomes junk server argv and kills the handshake.
3b. **Node/npm server:** register an absolute interpreter + absolute entry script (`--command /usr/bin/node --args /path/to/pkg/entry.mjs`), never the package's bin shim or a bare `npx`:
    - A fresh install whose bin was never linked (`npx <pkg>` → `<bin>: not found` despite a clean install) is a packaging bug — `npm i -g <pkg>` usually links the bin, but pointing at the entry script directly works regardless of linking.
    - A shebang bin (`#!/usr/bin/env node`) dies silently when the MCP spawn's PATH lacks the interpreter dir — the spawn env is not the login shell env; absolute paths sidestep it.
    - Cold-start `npx` downloads can exceed the 30s connect window — pre-warm the package (run the command once) or install globally before registering; raise `--connect-timeout` for heavyweight servers.
3c. **Repo-vendored server (the repo itself is the package):** clone to a durable location (`~/Documents/Projects/<name>`), `uv sync` in the repo, and register `<repo>/.venv/bin/python` with `--env PYTHONPATH=<repo-root>` (plus `--env PYTHONUNBUFFERED=1` for py servers). `hermes mcp add` has no `--cwd` flag, so PYTHONPATH is what makes a repo-local module importable from the gateway's spawn directory.
4. **Verify in layers** — each layer catches a different failure:
   - `hermes mcp list` → saved + enabled (tool count shown)
   - `hermes mcp test <name>` → handshake + tool discovery. **`Tools discovered: 0` is a failure, not a pass:** a server that connects and exposes nothing still pays its connect time every session. Fix the backend or disable it.
   - **platform exposure:** `platform_toolsets.<platform>` in config.yaml is an explicit allowlist. If it names any MCP server (e.g. `codegraph`), `_merge_mcp_servers()` merges only the named servers; a newly added server stays invisible to the model even though `mcp list` and `mcp test` pass. Add its name with `hermes config set platform_toolsets.cli '<json list>'`, preserving every existing entry. `hermes tools list` saying "all tools enabled" is server-level state, not proof of exposure.
   - real end-to-end: `hermes chat -q "call <tool> with <simple args> and report one line"` — proves a fresh session can invoke a tool. Newly registered MCP tools do NOT appear in the session that registered them; 'registered' is not 'working' until a fresh session calls one. The same applies after a platform-allowlist change: the current session's schema is frozen at start, so verify from a new one. Cheaper equivalent when you don't want to spend a fresh agent turn: `scripts/mcp_call_tool.py <tool> '<json-args>' -- <command> [args...]` invokes one tool over raw JSON-RPC against the launch command.
   - run that end-to-end call from a FOREIGN cwd (e.g. `/tmp`): a server that resolves its config or `.env` relative to cwd passes from the repo directory and fails from the gateway's spawn directory. Prefer a tool whose result reports its own resolved config (models, endpoints) — that output is the proof.
5. **Companion skill from the repo (if shipped):** install via direct file write (see prompt rule), but land it adapted, not copied — run the `workflow/external-skill-import` transforms first (rewrite install placeholders like `{{PY}}` / `/path/to/<tool>` to this machine's real paths across the whole tree, translate the source runtime's tool names and brand prose). Confirm via `hermes skills list`, then rebuild LightRAG.
6. **GUI-side extensions** (desktop app modules, e.g. live-deploy bridges): download the release asset with curl, hand the user the in-app menu steps. GUI menus and any sign-in wall are the user's click — never guess credentials.

Notes: `resources/list` may legitimately return empty even when the project advertises resources — `tools/list` count is the metric that matters. Some servers log to stderr on every JSON-RPC request; that is normal, parse stdout line-wise.

## Plugin operations (a different surface from MCP)

- Inventory: `hermes plugins list --json` (machine-readable) or `--plain`; the Rich table wraps and is unreadable. `--user` narrows to installed packs.
- Enable/disable DOES exist here: `hermes plugins disable <name>` / `enable <name>`. The gateway hot-reloads the registry and tells you what changed now versus "next session" — tools and the system prompt only take effect in a NEW session, so verify from one.
- Settings bindings live in config: `plugins.entries.<name>.settings.<key>`. A load error naming a missing binding (a profile secret scope, an owned state home) is usually fixed by that one line, not by disabling the plugin. Set it, reload, then prove the plugin with a real tool call from a fresh session.
- Plugin-registered skills can lack a description: `ctx.register_skill(name, path)` takes it optionally, and an omitted one leaves a bare `plugin:skill` row with no trigger, so routing never fires. Check by rendering `build_skills_system_prompt()`; the root fix is hydrating from the SKILL.md in `hermes_cli/plugins_content.py` (local patch #5), verified by `~/.hermes/scripts/check_plugin_skill_descriptions.py`.
- Before calling a plugin dead, read `requires_env` in its `plugin.yaml` against the profile `.env`. A key-less plugin is blocked, not broken: either store the key (`~/.hermes/.env`, 600, validated against the provider's own API first) or disable the plugin so the layer stays honest.

## Vendor installers and their own registration commands

Many tools now ship a `connect`/`setup` subcommand that knows Hermes as a first-class client. Use it rather than hand-writing the entry — it writes both halves (the MCP registration in the vendor's own format, plus a skill), and it keeps working when the vendor changes their URL or auth scheme.

**Configure for full capability by default.** This user asks for a tool's whole surface, not a trimmed one: expose every MCP tool, enable the analysis/inspection modes, install the optional engines. Trimming needs a reason (a missing token, a module that will not import, a capability that genuinely duplicates one already working) and the reason has to be stated — "tidier" is not one.

1. **`--dry-run` first, always.** Read the plan: the exact config path, the exact block it will insert, and the backup file it will write. Then apply. A vendor command that edits `config.yaml` is doing something you cannot undo from memory.
2. **Verify the artifact before you run it.** Fetch the release checksums and the signing key, `gpg --verify` the checksum file, then `sha256sum -c` the artifact. On a box with no build toolchain, a checksum-verified prebuilt tarball (both the GUI binary and its CLI) beats building from source; a vendor's own `engines-install`-style subcommand that pins a SHA-256 is better still.
3. **A re-run silently drops flags already in the entry.** Setup regenerates the block from its template, so extra args — `--all-tools`, `--restricted`, a profile flag — disappear and the server comes back with the small default toolset. Read the current entry before re-running; when it already carries extra args, change them with `hermes config set mcp_servers.<name>.args '<json array>'` instead of running setup again.
4. **It may change config you never mentioned.** A `connect` that advertises "route your web tools to us" rewrites `web.search_backend` / `web.extract_backend` as a side effect. Snapshot the relevant config keys before, diff after, and then re-verify the capability that existed *before* the install — an integration that quietly repoints an existing provider is a behaviour change, not an addition.
5. **Check the tool's own defaults for capability that ships switched off.** An inspection engine defaulting to a "clean-room"/safe mode refuses every deep query; a website tool with no Chromium on `PATH` lists its browser tools as unavailable. Both are one-line fixes (`settings_set <mode> true`, symlink a browser into `~/.local/bin`) and both are invisible unless you run the vendor's capability report *and* one real functional call. Engine storage lands under the tool's own config dir — measure it before declaring the install cheap.
6. **Prove it with the CLI, not the plugin.** Vendor CLIs read the env file directly, so they work in the same turn the plugin cannot see the key yet (see the process-environment rule in `workflow/ecosystem-audit`). One real fetch or search through the CLI is the honest proof; the in-session tool call is a separate, later check that needs a restart.

## Verification (runnable check)

`scripts/probe_mcp_stdio.py` — pipes `initialize`/`tools/list`/`resources/list` into any stdio MCP command and prints counts + sample tool names. Use it before registration (step 2) and any time a registered server misbehaves; exit 1 means the launch command itself is wrong (missing package, bad args, PATH) — fix that before touching config.

For a silent `Connection closed` (no error, empty child stderr) follow `references/mcp-stdio-debugging.md` — the escalation chain ends in `scripts/mcp_sdk_roundtrip.py`, which runs Hermes's own MCP client stack against the same command to separate server faults from launch faults.
