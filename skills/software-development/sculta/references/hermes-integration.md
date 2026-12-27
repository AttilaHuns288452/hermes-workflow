# Sculta in Hermes (profile-scoped MCP)

## How it is registered here

- Native binaries: `~/.local/bin/sculta` and `~/.local/bin/sculta-mcp` (the native pair; do not fall back to `npx -y -p sculta-3d` when the native pair is present).
- Root skill `~/.hermes/skills/sculta/SKILL.md`, copied byte-identically to `~/.hermes/profiles/<p>/skills/sculta/`.
- Profile-scoped MCP entries only, one per profile, each with `trust: untrusted`, a project-scoped `--root <dir>`, and a tool allowlist:

| Profile | Tools granted |
|---|---|
| designer, engineering | `eval`, `inspect`, `tx`, `export` |
| qa | `inspect`, `export` |
| research | `inspect` |

Root config and unrelated profiles carry no `sculta` server. Profile configs are full HERMES_HOMEs and do not inherit root `mcp_servers`.

## Verifying the integration

1. Per profile: `HERMES_HOME=~/.hermes/profiles/<p> hermes mcp test sculta` → `Connected`, `Tools discovered: 4`.
2. Approval gate: a fresh non-interactive session WITHOUT `--yolo` must stop on the untrusted-server approval prompt (the call does not run). That is correct.
3. End to end: fresh session with `--yolo` calling `inspect` once. An empty scene returns `status=WARN` with `EMPTY_SCENE` lint — that is a valid tool response, not a failure.
4. Confinement: call `eval` through the raw JSON-RPC probe with a `load("<path outside --root>")` and confirm the server answers with an outside-root error and writes nothing.
5. Re-run the Hermes gateway/profile acceptance check afterward; root config stays untouched.

## Pitfalls

- **Checkpoints are process-local.** `tx(action="checkpoint")` state lives in the running `sculta-mcp` process. An MCP server restart (new process) returns `unknown checkpoint` for a previously created tag, so do not promise cross-process rollback and do not design multi-process export pipelines around `tx`.
- **`--root` is enforced by the native binary**, not by the agent or the tool filter: `load()` outside the allowed root fails hard (exit 2). Keep `--root` scoped to the project workspace, not `$HOME`.
- **Root-escape probes belong in raw JSON-RPC**, not in an agent turn: an agent may refuse on principle and mask whether the server itself enforces the boundary.
- **`eval` is a write-capable tool**; QA and research get `inspect`/`export` only so they cannot mutate the scene.
- **Skill copies drift**: the profile copies are plain files. If the root `SKILL.md` is updated, re-copy to the four profiles or they keep serving the old text.
