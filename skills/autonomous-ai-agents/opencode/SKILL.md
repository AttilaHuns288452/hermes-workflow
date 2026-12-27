---
name: opencode
description: "Delegate coding to OpenCode CLI (features, PR review)."
version: 1.2.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Coding-Agent, OpenCode, Autonomous, Refactoring, Code-Review]
    related_skills: [claude-code, codex, hermes-agent]
---

# OpenCode CLI

Use [OpenCode](https://opencode.ai) as an autonomous coding worker orchestrated by Hermes terminal/process tools. OpenCode is a provider-agnostic, open-source AI coding agent with a TUI and CLI.

## When to Use
## When to Use
- User explicitly asks to use OpenCode
- You want an external coding agent to implement/refactor/review code
- You need long-running coding sessions with progress checks
- You want parallel task execution in isolated workdirs/worktrees
- IMPORTANT: This tool is just one part of a broader workflow. Consult the `free-ai-model-router` skill first for model selection, and align with the user's role assignments before delegating.
  - Hermes handles orchestration/research.
  - OpenCode is the coder.
  - OpenDesign is the designer.
  - Obsidian is updated for notes/knowledge.

## Prerequisites

- OpenCode installed: `npm i -g opencode-ai@latest` or `brew install anomalyco/tap/opencode`
- Auth configured: `opencode auth login` or set provider env vars (OPENROUTER_API_KEY, etc.)
- Verify the actual route, not only the provider list: `opencode auth list` can be empty while a configured OpenCode Go route still answers. Run one exact-model smoke completion (below); do not block a requested OpenCode Go run solely because `auth list` shows no providers.
- Git repository for code tasks (recommended)
- `pty=true` for interactive TUI sessions

## Binary Resolution (Important)

The `opencode` binary on `PATH` can be a different program (for example a screenshot playground), not the coding CLI. On this machine the coding CLI is `/home/attila/.opencode/bin/opencode`. Verify and invoke that path explicitly:

```
terminal(command="which -a opencode")
terminal(command="/home/attila/.opencode/bin/opencode --version")
```

Use the full path for probes and real runs:

```
terminal(command="/home/attila/.opencode/bin/opencode run '...'", workdir="~/project", pty=true)
```

## Provider and Model Selection

When the user names OpenCode Go, use the exact provider ID from `opencode models`, not the config default or a similarly named provider:

```
terminal(command="/home/attila/.opencode/bin/opencode models | grep -i deepseek")
terminal(command="/home/attila/.opencode/bin/opencode run --standalone --auto --format json --model opencode-go/deepseek-v4.1-flash 'Reply with exactly OPENCODE-GO-READY and do not edit any files.'", workdir="~/project")
```

- For OpenCode Go coding work, the verified model ID is `opencode-go/deepseek-v4.1-flash` when it appears in `opencode models`.
- A listed model is not proof the route works: send one real completion and expect `OPENCODE-GO-READY` with no file edits.
- Do not substitute `commandcode/...` or the config-default `anthropic/...` alias for OpenCode Go. A 401/402 from those is a wrong-provider or wallet failure, not an OpenCode Go outage.
- A successful smoke probe is not permission to edit; give the real task the same exact `--model` value.
- When another reviewer wrapper or provider fails and the user names OpenCode with a model, switch to the real OpenCode binary and that exact model; do not keep retrying the failed wrapper or substitute another provider. A failed route elsewhere does not show OpenCode Go is down.
- Do not run a dependency-mutating task (`npm install`, `expo install --fix`, lockfile rewrites) in a shared working tree while sibling lanes are running tests: it changes `node_modules` under them and invalidates their snapshots. Wait for the lanes or use an isolated worktree.

## One-Shot Tasks

Use `opencode run` for bounded, non-interactive tasks:

```
terminal(command="opencode run 'Add retry logic to API calls and update tests'", workdir="~/project")
```

Attach context files with `-f`:

```
terminal(command="opencode run 'Review this config for security issues' -f config.yaml -f .env.example", workdir="~/project")
```

Show model thinking with `--thinking`:

```
terminal(command="opencode run 'Debug why tests fail in CI' --thinking", workdir="~/project")
```

Force a specific model with the explicit binary path and verified provider ID:

```
terminal(command="/home/attila/.opencode/bin/opencode run 'Refactor auth module' --standalone --auto --format json --model opencode-go/deepseek-v4.1-flash", workdir="~/project")
```

## Interactive Sessions (Background)

For iterative work requiring multiple exchanges, start the TUI in background:

```
terminal(command="opencode", workdir="~/project", background=true, pty=true)
# Returns session_id

# Send a prompt
process(action="submit", session_id="<id>", data="Implement OAuth refresh flow and add tests")

# Monitor progress
process(action="poll", session_id="<id>")
process(action="log", session_id="<id>")

# Send follow-up input
process(action="submit", session_id="<id>", data="Now add error handling for token expiry")

# Exit cleanly — Ctrl+C
process(action="write", session_id="<id>", data="\x03")
# Or just kill the process
process(action="kill", session_id="<id>")
```

**Important:** Do NOT use `/exit` — it is not a valid OpenCode command and will open an agent selector dialog instead. Use Ctrl+C (`\x03`) or `process(action="kill")` to exit.

### TUI Keybindings

| Key | Action |
|-----|--------|
| `Enter` | Submit message (press twice if needed) |
| `Tab` | Switch between agents (build/plan) |
| `Ctrl+P` | Open command palette |
| `Ctrl+X L` | Switch session |
| `Ctrl+X M` | Switch model |
| `Ctrl+X N` | New session |
| `Ctrl+X E` | Open editor |
| `Ctrl+C` | Exit OpenCode |

### Resuming Sessions

After exiting, OpenCode prints a session ID. Resume with:

```
terminal(command="opencode -c", workdir="~/project", background=true, pty=true)  # Continue last session
terminal(command="opencode -s ses_abc123", workdir="~/project", background=true, pty=true)  # Specific session
```

## Common Flags

| Flag | Use |
|------|-----|
| `run 'prompt'` | One-shot execution and exit |
| `--standalone` | Private server for this run instead of the shared background service |
| `--continue` / `-c` | Continue the last OpenCode session |
| `--session <id>` / `-s` | Continue a specific session |
| `--agent <name>` | Choose OpenCode agent (build or plan) |
| `--model provider/model` | Force specific model |
| `--format json` | Machine-readable output/events |
| `--file <path>` / `-f` | Attach file(s) to the message |
| `--thinking` | Show model thinking blocks |
| `--variant <level>` | Reasoning effort (high, max, minimal) |
| `--title <name>` | Name the session |
| `--attach <url>` | Connect to a running opencode server |

## Procedure

1. Verify tool readiness:
   - `terminal(command="/home/attila/.opencode/bin/opencode --version")`
   - `terminal(command="/home/attila/.opencode/bin/opencode auth list")`
   - If the user named a provider/model, confirm it in `terminal(command="/home/attila/.opencode/bin/opencode models")` and run one exact `--model` smoke probe.
2. For bounded tasks, use `/home/attila/.opencode/bin/opencode run '...' --standalone --auto --format json --model opencode-go/deepseek-v4.1-flash` (no pty needed).
3. For iterative tasks, start `opencode` with `background=true, pty=true`.
4. Monitor long tasks with `process(action="poll"|"log")`.
5. If OpenCode asks for input, respond via `process(action="submit", ...)`.
6. Exit with `process(action="write", data="\x03")` or `process(action="kill")`.
7. Summarize file changes, test results, and next steps back to user.

## PR Review Workflow

OpenCode has a built-in PR command:

```
terminal(command="opencode pr 42", workdir="~/project", pty=true)
```

Or review in a temporary clone for isolation:

```
terminal(command="REVIEW=$(mktemp -d) && git clone https://github.com/user/repo.git $REVIEW && cd $REVIEW && opencode run 'Review this PR vs main. Report bugs, security risks, test gaps, and style issues.' -f $(git diff origin/main --name-only | head -20 | tr '\n' ' ')", pty=true)
```

### Commit-range review in a detached worktree

For an independent review of a branch or commit range, review an isolated pinned tree, not the live feature checkout:

1. `git worktree add --detach <review-dir> <reviewed-commit>` and work there. Name the exact commit range (for example `<base>..<head>`) and the changed paths in the prompt.
2. Run `/home/attila/.opencode/bin/opencode run --standalone --auto --format json --model opencode-go/deepseek-v4.1-flash '<review prompt>'` with `workdir=<review-dir>`. Pass the exact model; a smoke probe is not the review. Save the raw JSON/output in the evidence directory.
3. Record reviewer version, model, reviewed commit/range, and raw output path in the evidence manifest or README. Do not edit code in the review worktree.
4. Verify each reported finding against the live code at that commit before patching; a reviewer's summary is a claim, not proof. Apply fixes on the feature branch, run typecheck/lint/tests, and run runtime verification for changed behavior. A follow-up review after fixes is a separate step; if it was not run, say so.

## Parallel Work Pattern

Use separate workdirs/worktrees to avoid collisions:

```
terminal(command="opencode run 'Fix issue #101 and commit'", workdir="/tmp/issue-101", background=true, pty=true)
terminal(command="opencode run 'Add parser regression tests and commit'", workdir="/tmp/issue-102", background=true, pty=true)
process(action="list")
```

## Session & Cost Management

List past sessions:

```
terminal(command="opencode session list")
```

Check token usage and costs:

```
terminal(command="opencode stats")
terminal(command="opencode stats --days 7 --models anthropic/claude-sonnet-4")
```

## MCP Server Setup

OpenCode MCP servers are configured in `~/.config/opencode/opencode.jsonc` under the `"mcp"` object.

**Verified schema:**
```json
{
  "$schema": "https://opencode.ai/config.json",
  ...
  "mcp": {
    "server-name": {
      "type": "local",
      "enabled": true,
      "command": ["npx", "-y", "@package/server"],
      "environment": {
        "PATH": "C:\\Users\\<user>\\.local\\bin;C:\\Program Files\\nodejs;C:\\Users\\<user>\\AppData\\Roaming\\npm"
      }
    }
  }
}
```

Key requirements:
- Config key is `"mcp"`, not `"mcpServers"` or `"mcp_servers"`.
- Local servers require `"type": "local"`.
- Environment vars use `"environment"`, not `"env"`.
- Command is an array: `"command": ["npx", "-y", "..."]`.
- On Windows, include `C:\Users\<user>\.local\bin` and Node.js paths in PATH so `npx` and engine binaries are found.
- File must be valid JSON/JSONC. Strip BOM (`\xEF\xBB\xBF`) if present.

**Pitfall:** `opencode mcp add <name> ...` may only print help and fail to edit config on some versions. In that case, edit `opencode.jsonc` directly. Windows-specific workaround details: `references/windows-mcp-workaround.md`.

**Verified template:** `templates/opencode-agentmemory-mcp.jsonc` (copy into `~/.config/opencode/opencode.jsonc`, replace PATH placeholders).

**Verification:**
```
terminal(command="opencode mcp list")
```
Expect `✓ <server-name> connected`. If you see `No MCP servers configured`, the server name or config key does not match what OpenCode expects.
```
Expect `✓ <server-name> connected`. If you see `No MCP servers configured`, the server name or config key does not match what OpenCode expects.

## Pitfalls

- **`opencode run` resolves its workspace from `$PWD`, not the process cwd.** A launcher script that sets `cwd=<run dir>` while `PWD` still points at the caller's directory gets an empty run dir and a cheerful `DONE` — the files landed in the launcher's directory. When driving OpenCode from Python/subprocess automation, pass `env={'PWD': run_dir}` alongside `cwd=run_dir`, and add `--standalone` so a shared background server does not carry session state across runs. Verify with `os.listdir(run_dir)` before scoring or reporting the run.
- **Custom OpenAI-compatible providers go in `provider.<name>` with `npm: "@ai-sdk/openai-compatible"`**, `options.baseURL`, `options.apiKey: "{env:VAR}"`, and a `models` map keyed by the provider's exact model id. `opencode run --model <provider>/<model-id>` then addresses it; the model id may itself contain a slash (`commandcode/deepseek/deepseek-v4.1-flash`).
- **Always specify `--model` for coding tasks.** When no `--model` flag is given, OpenCode may default to an unsuitable model (e.g., `google/gemini-3-pro-image-preview` — an image-only model that cannot write code). Always route explicitly: `--model openrouter/deepseek/deepseek-v4-flash:free`.
- **Smoke-test the model first.** Before running a multi-step coding task with a free-tier model, verify it serves requests: `opencode run 'Respond with OK' --model openrouter/<model>`. If it returns a server error, that model is unavailable — pick another.
- Interactive `opencode` (TUI) sessions require `pty=true`. The `opencode run` command does NOT need pty.
- `/exit` is NOT a valid command — it opens an agent selector. Use Ctrl+C to exit the TUI.
- PATH mismatch can select the wrong executable (the `opencode` on `PATH` may be a screenshot playground) or wrong provider/model config. Always invoke `/home/attila/.opencode/bin/opencode` and verify the exact `--model` ID.
- Local OpenCode service/config files (for example `service.json`) can hold a plaintext local-server password. Read only non-secret fields, never print the file to terminal output, and flag rotation to the owner if it is exposed.
- If OpenCode appears stuck, inspect logs before killing:
  - `process(action="log", session_id="<id>")`
- Avoid sharing one working directory across parallel OpenCode sessions.
- Enter may need to be pressed twice to submit in the TUI (once to finalize text, once to send).
- MCP config key is `"mcp"` not `"mcpServers"` or `"mcp_servers"`. The wrong key causes validation errors.

## Verification

Smoke test:

```
terminal(command="/home/attila/.opencode/bin/opencode run --standalone --auto --format json --model opencode-go/deepseek-v4.1-flash 'Respond with exactly: OPENCODE_SMOKE_OK'")
```

Success criteria:
- Output includes `OPENCODE_SMOKE_OK`
- Command exits without provider/model errors
- For code tasks: expected files changed and tests pass

## Rules

1. Prefer `opencode run` for one-shot automation — it's simpler and doesn't need pty.
2. Use interactive background mode only when iteration is needed.
3. Always scope OpenCode sessions to a single repo/workdir.
4. For long tasks, provide progress updates from `process` logs.
5. Report concrete outcomes (files changed, tests, remaining risks).
6. Exit interactive sessions with Ctrl+C or kill, never `/exit`.
