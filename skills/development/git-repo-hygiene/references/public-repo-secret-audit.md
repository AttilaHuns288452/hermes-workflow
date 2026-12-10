# Public repo secret audit

## When to Use

Use when the question is "is our public GitHub repo safe from our private secrets", before changing a repo to public, or after a suspected exposure.

A clean staged-diff scan does not answer it. History is public forever, and GitHub alerts are only one signal.

## Evidence stack (use all of it)

1. **Current tracked tree**
   - Run the repo's own gate if it has one (for example `scripts/audit_public_secrets.py`); record `public_paths`, `text_scanned`, and `secret_hits`.
   - Otherwise scan every tracked text file with the pattern set below.
   - Check `git ls-files` for sensitive names: `.env`, `*.pem`, `*.key`, `auth.json`, `credentials*`, `state.db`, `*.sqlite`, `mcp-tokens`, and any `config.yaml` that could hold real keys. Only `.env.example` with empty values should be tracked.
2. **Full git history**
   - Old commits, deleted files, and force-pushed history can remain readable. Scan all git objects, not just HEAD.
   - Use `scripts/scan_git_history_secrets.py` from this skill. It streams `git cat-file --batch-all-objects --batch` and masks every match in its report.
   - Do NOT run `git cat-file --batch` and write every SHA to stdin before reading stdout: the stdin and stdout pipes both fill and the process deadlocks. `--batch-all-objects` streams without that handshake.
   - Check files ever added: `git log --all --diff-filter=A --name-only --pretty=format: | sort -u`.
3. **GitHub-side state**
   - `gh api repos/<owner>/<repo> --jq '.security_and_analysis'` shows whether secret scanning and push protection are enabled. Zero alerts with scanning disabled is not evidence.
   - `gh api repos/<owner>/<repo>/secret-scanning/alerts --jq 'length'` and inspect `.state` for open alerts.
   - Public repos usually have provider-pattern scanning on. Non-provider patterns and validity checks are extra hardening.
4. **Scope accounting**
   - Report the number of tracked files, commits, and objects scanned. A "clean" claim without the scope is not auditable.

## Pattern set

High-confidence only. The goal is to find real credentials, not every string that resembles one.

- OpenAI/xKiro/OpenRouter/Anthropic: `sk-`, `sk-ant-`, `sk-or-v1-`
- GitHub: `ghp_`, `gho_`, `ghu_`, `ghs_`, `ghr_`, `github_pat_`
- Google: `AIza...`
- AWS: `AKIA[0-9A-Z]{16}`
- Slack: `xox[baprs]-`
- Private keys: `-----BEGIN ... PRIVATE KEY-----`
- JWTs: three base64url segments starting `eyJ`
- Telegram bot tokens, Discord bot tokens, Supabase `sb_secret_`
- Database URLs with inline credentials: `postgres://user:***@host`, `mongodb+srv://...`, `redis://...`

## False positives to expect

- `sk-` matches CSS `mask-composite`, custom properties like `--sk-focus-color`, and hyphenated prose like `task-reviewer-prompt`. Anchor the pattern (`(?<![A-Za-z0-9])sk-`) and read the context.
- The AWS docs key `AKIA...EXAMPLE`, GitHub `ghp_xxx...`, `[REDACTED PRIVATE KEY]`, and tutorial JWTs are examples, not leaks. Confirm by reading the surrounding line.
- Doc URLs such as `postgres://user:***@host:5432/db` are placeholders. A real leak has a plausible host and user plus a non-placeholder password.
- Regex scanners cannot prove a bespoke secret format is absent. Say that in the report; do not overclaim.

## Report

State: repo visibility, forks, scanning status, files/commits/objects scanned, hit count, and any examples reviewed and dismissed. Keep dependency advisories separate from secret leaks.

## If a real secret is found

1. Rotate or revoke it first. Assume it is compromised from the moment it was public; deleting the commit is not enough.
2. Then purge history with `git filter-repo` (or BFG), force-push, and contact the provider if the key was used.
3. Invalidate forks, caches, and any packaged build that embedded it.
4. Add the pattern to the pre-push gate and, if possible, enable GitHub push protection.
