# Plugin lifecycle operations

Truth sources: `hermes plugins list --json` (name, status, version, source), `hermes plugins check-updates` (catalog/git/pip pins), and `plugins.enabled` / `plugins.disabled` in config. `source: bundled` plugins live in the repo, not `~/.hermes/plugins`; a missing directory under the user tree is not evidence of a broken plugin.

## Update

- `hermes plugins update <name>` — a new pin that ADDS tools asks for confirmation; in a non-interactive session it fails closed ("adds tools ... Confirm to continue").
- `--yes` only applies to `hermes plugins update` with **no name** (update every listed plugin). It does not confirm a named plugin's added tools.
- To update one named plugin that adds tools, run it under a PTY and answer the prompt: `terminal(background=true, pty=true)`, then `process_manage(action="submit", data="y")`.
- A symlink anywhere in the plugin tree blocks the update ("links are not followed into an update"). Remove test scratch symlinks (e.g. `.pytest_tmp/*`) and retry; the installed plugin is left unchanged on failure.
- A catalog update replaces the plugin directory. Re-apply local edits afterwards or keep them in an idempotent ensure script.
- Updating a disabled plugin is harmless but noise; update it only if you plan to enable it.

## Adopt self-cloned plugins

`hermes plugins adopt <name>` reads the directory's git origin and writes the provenance row so `check-updates` and `update` work. It needs a clean tree: if `git diff --ignore-all-space` is empty, a large dirty count is line endings only — `git checkout -- .` first, then adopt. Do not adopt a fork with real local edits without committing them.

## Disable / enable

`hermes plugins disable <name>` edits config and reloads the gateway; already-wired platform hooks stay until a gateway restart. Disable plugins that cannot work (no token/URL) or are inert (a memory provider with `memory.provider` empty); disabling is reversible and frees hook and tool surface. `hermes plugins enable <name>` is the rollback.

## Plugin-declared MCP servers

A plugin can declare an MCP server (`plugin.json` → `extensions.com.nousresearch.hermes.servers`). That server is NOT listed by `hermes mcp list` / `hermes mcp test`, which read `config.yaml` only. Do not delete a config `mcp_servers` entry assuming the plugin will serve it — deleting the entry can drop the tool surface entirely. Verify the actual tool list before removing, and prefer updating the config's package pin instead.

## Doctor

`hermes plugins doctor <plugin-path> --ci` validates one plugin. With no target it treats the current directory as the plugin and errors when cwd is not a plugin.

## Security

`plugins.scan_on_install: true` is the install-time scan gate. Do not leave enabled a plugin that needs a credential you do not have; it sits enabled with zero working tools. Record each keep/update/disable decision with a reason.

## Test an installed plugin

- When a plugin exposes its own diagnostic tool or command, call it first (`colab_doctor` for hermes-colab). It names the exact missing credential or setup step; a missing credential is a setup item, not a broken plugin.
- Catalog plugins ship a pytest suite under `~/.hermes/plugins/<name>/tests`. Verify the plugin code without touching Hermes's runtime python: build a throwaway venv OUTSIDE the plugin tree (scratch dir) from the plugin's `pyproject.toml` `[dependency-groups] dev`, then `cd ~/.hermes/plugins/<name> && <venv>/bin/python -m pytest tests -q`. Never put `.venv` or symlinks inside the plugin dir — they block `hermes plugins update`.
- `hermes-colab`'s suite is self-contained: it runs a real local Jupyter server as the Colab VM stand-in (upload, output sync, resume on a fresh runtime, dashboard API). Green tests prove the plugin code, not a linked Colab account — that is only `colab_doctor`.
