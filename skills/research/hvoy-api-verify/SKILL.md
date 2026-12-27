---
name: hvoy-api-verify
description: Check whether the model this agent session is using is genuine, using hvoyai.com. Use when the user asks if you, this model, this session, or the current API is real, swapped, or a cheaper substitute, or how many free checks are left today. If the user explicitly gives another API address and key, check that endpoint instead. Free daily checks, no sign-up.
allowed-tools:
  - Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/verify.py models:*)
  - Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/verify.py quota:*)
  - Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/verify.py run --session:*)
  - Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/verify.py resume:*)
---

# Verify the model this session is using

hvoyai.com sends a short set of test requests to an endpoint and tells whether the answers come from the claimed model. One check takes about 1–3 minutes.

This skill runs inside the assistant. The default check is the model and endpoint this conversation is already using. Check a different API only when the user explicitly gives that API's base URL and key.

## Default: this session

Do this when the user asks to check, verify, or test the model, and does not give another endpoint. A model name alone does not start a check. Start only when this session's base URL and key are readable. If they are not, say so and ask for both. Do not ask them to paste a model name first.

1. **Model.** The model the user names for this session, such as "测一下当前会话是不是 Opus 5.5". If they do not name one, use the model this session is running. Do not substitute a different one.
2. **Base URL and API key.** The ones this session uses to call that model. Read them from this process's environment or from the assistant config that launched this session. You may read the base URL so you can tell the user the host. Never read or print the key.
   - Claude Code gateway: `ANTHROPIC_BASE_URL` is set, and the key is in `ANTHROPIC_API_KEY` or, when that is absent, in `ANTHROPIC_AUTH_TOKEN`. Start the check with `run --session`. Do not put either variable in the command. Do not judge the host. A host such as `api.site` is still the address this session uses.
   - No base URL is set: do not send `ANTHROPIC_AUTH_TOKEN`. It may be a sign-in token. Ask for an API key.
   - OpenAI-compatible session: `OPENAI_BASE_URL` or `OPENAI_API_BASE` with `OPENAI_API_KEY`.
   - Use the pair that matches the model this session is running. If several pairs match, tell the user the variable names and each base URL host, and ask which one to use.
3. Match the model. If `models` runs, match the current model to one entry; if this session calls it by a different id, pass that id as `--model-id` and the matched name as `--model`. If `models` is stopped by the permission check, skip it: run `run --session --model-id '<this session's model id>'` and the script matches the entry itself. If the id matches nothing, say so and stop. Do not pick a nearby model.
4. When it matches, start the check right away. Do not ask for confirmation and do not wait for a reply. Never show the key.

If this session's base URL or key is not available to you, say that you cannot see the endpoint this session is using, and ask for the base URL and the key itself. The user can paste the key in chat. Do not ask them to put it in an environment variable or to tell you the variable's name. Do not invent them, and do not search for unrelated keys.

## Another API

Only when the user explicitly gives both a base URL and a key, check that endpoint instead of this session.

- If they also name a model, match it with `models` the same way, then start right away. Never show the key. Do not ask for confirmation.
- If they do not name a model, run `models` and let them pick. Do not assume it is the model this session is using. After they pick, start right away.

Do not drive the hvoyai.com home page form in a browser instead of the script. The site gates its detection UI behind a slider CAPTCHA that rejects synthetic and CDP pointer events, so a browser run stalls there and burns turns. The script talks to the same detection backend the UI uses, with no CAPTCHA, and is the sanctioned path. The set of checkable models is whatever `models` returns; an id absent from it answers `model_not_available` and is not a verdict about the provider.

## Attributing an `error` result

`verdict: error` is not an answer — it means the checks never ran. Read `error.code` first and report which one it is, because the same `error` verdict hides very different causes:

| `error.code` | Meaning | What it says about the model |
|---|---|---|
| `upstream_auth_failed` | The endpoint rejected the key at authentication. | Nothing — the key is dead, disabled or wrong-host, and nothing was tested. Not evidence of a fake model. |
| `upstream_balance_depleted` | Auth passed, but the key has no balance or plan. | Nothing — the key is real but unfunded. |
| `model_not_available` | hvoyai.com does not check that model. | Nothing — pick a model from `models`. |

Before naming a cause, run controls: (1) re-run the pasted key on a *second supported model* — the same `upstream_auth_failed` proves the failure is key-level, not model-level; (2) if available, re-run a *known-good key* on the same model — a different code such as `upstream_balance_depleted` proves the backend does real auth and that the pasted key is genuinely rejected. Report the attribution plainly: a rejected key means no Sol/model verdict exists, and saying so is the correct answer.

**Never treat a model catalog as proof a key works.** Some gateways serve `GET /v1/models` unauthenticated and return the full catalog, target model included, to garbage keys. A 200 there says nothing; only a real completion (the POST that `run` performs) tests auth. Inference routes are POST only — a `GET` returns 404 that looks like a missing route.

See `references/error-codes.md` for the full taxonomy, a copy-paste control matrix, and direct provider probe commands.

## Permissions

The skill declares the one script it needs, so the assistant pre-approves these commands:

- `python3 <skill folder>/scripts/verify.py models ...`
- `python3 <skill folder>/scripts/verify.py quota ...`
- `python3 <skill folder>/scripts/verify.py run --session ...`
- `python3 <skill folder>/scripts/verify.py resume ...`

Start the script with `python3` and nothing in front of it. An environment assignment (`HVOY_TARGET_API_KEY=...`, `ANTHROPIC_AUTH_TOKEN=...`), `bash -c`, a pipe, `;` or `&&` falls outside the grant, so a routine check turns into a permission prompt or a rejection. Do not wrap it.

`run --base-url` with a key the user pasted is not granted on purpose; the user runs that one themselves.

If a command is still stopped — an older assistant build without skill grants, an organization deny rule, or a sandbox — do not retry it, do not rewrite it, and do not read the key to get around it. Give the user the same command as one `!` line; it contains no key. Then wait for the result.

## Handling the key

The user can paste the key in chat. Do not ask for it again, and do not repeat it in a reply, a command, standard input, or a file.

A Bash command is rejected by the assistant's permission check when the key text appears in that command. Do not retry with `printf`, a pipe, `HVOY_TARGET_API_KEY='sk-...'`, or a `!` command that contains the key.

That key-in-command rejection is Claude Code's skill-grant gate, not a property of the script. Under harnesses without skill grants (Hermes and similar) the env-prefix form `HVOY_TARGET_API_KEY='<key>' python3 scripts/verify.py run --base-url ... --model ...` executes directly and is the practical path once the user has pasted a key. Either way the key value is never printed, echoed, or written to a file — only passed as a process environment assignment.

- For this session, run `run --session`. The script reads the base URL and key from the environment. Do not assign `HVOY_TARGET_API_KEY`, and do not put `ANTHROPIC_AUTH_TOKEN` or `ANTHROPIC_API_KEY` in the command. Do not expand the key, print it, or measure its length.
- When the key exists only in the chat, under Claude Code do not use it in any tool command: give the user the one `!` line in Commands and the script asks for the key with hidden input. Under a harness without that gate (Hermes), the env-prefix run above is fine.
- To find the address and key, print variable names only: `env | awk -F= '/^(ANTHROPIC|OPENAI)_/ {print $1}'`. Do not run `env`, `printenv`, or `grep` in a way that prints values.
- Do not resolve or probe the endpoint host before the check.
- If the base URL variable is unset, stop and ask for the address. Do not invent a host, and do not discard a host because its name looks generic.

## Commands

The script needs only Python 3 (no packages). `SCRIPT` below is `scripts/verify.py` in this skill's folder. These four shapes are the granted ones; keep them exactly.

This session. The command does not mention the key variable:

```bash
python3 SCRIPT models --lang en                     # models that can be checked
python3 SCRIPT quota                                # free checks left today for this IP
python3 SCRIPT run --session --model '<model>' --lang en
python3 SCRIPT run --session --model-id '<model id>' --lang en   # no `models` needed
python3 SCRIPT resume --id '<id>' --poll-token '<poll_token>' --lang en
```

If the assistant still stops one of these, hand the user the same line with `!` in front, with the absolute path filled in. Do not rewrite it.

The key was pasted in chat. Give the user this line; the script asks for the key with hidden input. Do not fill the key in:

`! python3 SCRIPT run --base-url '<base url>' --model '<model>' --lang en`

If no prompt appears, the user runs this block instead:

```bash
printf 'API key: '; read -rs HVOY_TARGET_API_KEY; echo
python3 SCRIPT run --base-url '<base url>' --model '<model>' --lang en
unset HVOY_TARGET_API_KEY
```

- `--lang` is the language of check titles and messages: `zh`, `en`, `es` or `ru`. Use the one closest to the user's language; for other languages use `en` and translate when you explain.
- `run` waits up to 110 seconds. If the check is still going it exits with code 3 and prints `resume_command`; run that command (it waits another 110 seconds). Repeat until it finishes.
- Every command prints one JSON object. `ok: false` means the request was rejected; show the user `error.message` (it is already in the chosen language) and, if present, when they can try again (`retry_after_seconds`).

## Explaining the result

From the JSON printed by `run` / `resume`:

- `verdict`: `pass` = the endpoint behaves like the claimed model; `fail` = it does not (likely a different or cheaper model); `error` = the check could not finish, usually because the endpoint rejected the key, ran out of balance or returned errors (`error.message` says which).
- `score`: 0–100.
- `checks`: each item has a `title`, a `status` (`pass` / `warning` / `fail`) and a `detail` sentence. Summarize the ones that are not `pass`. The Model Fingerprint Comparison item also has `probabilities`: how likely the answers came from each model; name the model it is closest to when that is not the claimed one. This item does not count toward `score` or `verdict`.
- `fingerprint_compare`: `on` = Model Fingerprint Comparison ran (it sends a few more requests, so the check takes a little longer); `off` = it did not run; `unsupported` = this model does not support it, so it was skipped and the rest ran as usual. Mention it only when it is `unsupported` or the user asks what was checked.
- `metrics`: latency, output speed and token counts, if the user cares.
- `report_url`: a shareable page with the full result. Give it to the user when it is present. A check that ends as `error` has no report.
- `quota.remaining_today`: free checks left today.

Answer in the user's language. Lead with a one-line conclusion (genuine or not, and the score), then the notable checks, then the report link when there is one. State the result as it is; do not add hedges the result does not contain.

## Limits

- Free use: a daily number of checks per IP (resets at 00:00 Beijing time, UTC+8), one check at a time per IP. The exact numbers are in the script output: `quota.daily_limit` and `quota.remaining_today`, or run `quota`. Do not quote a number from memory. A check that fails because the endpoint rejected the key or has no balance still uses one; a check that fails on hvoyai.com's side does not.
- When the free checks run out, tell the user they can check again tomorrow, or on the hvoyai.com home page.
- Users with an hvoyai.com detection API key can set `HVOY_API_KEY` to use their paid credits instead of the free checks. The script asks for Model Fingerprint Comparison on paid checks too, at no extra credits.

## Network

The script only talks to `https://www.hvoyai.com`. In sandboxes that block outbound traffic (for example claude.ai with network access off), ask the user to allow `www.hvoyai.com`.
