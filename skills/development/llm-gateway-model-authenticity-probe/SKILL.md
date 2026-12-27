---
name: llm-gateway-model-authenticity-probe
description: Verify if a gateway really serves the claimed model.
---

# Probing whether a gateway really serves the claimed model

A gateway returning HTTP 200 tells you nothing about which model answered.
Scoring systems that check protocol hygiene (schema adherence, tool args,
streaming) routinely score a **substitute at 100**. Fingerprint the model
itself.

## Order of operations (cheapest signal first)

1. **Prove the key works.** A 401/403 tells you nothing about model identity.
   See the `/v1/models` trap below.
2. **Self-report probe.** Ask "What model are you? Reply with only your model
   name and version." A route claiming to be `gpt-6.2-sol` but answering
   "OpenAI o3-mini" is a substitute. This is the single highest-signal test.
3. **Prompt-token fingerprint.** Read `usage.prompt_tokens` from that same
   call. Genuine routes bill 600+ (large hidden system prompt); thin
   substitutes bill ~20 (1-token system prompt). Two different upstream
   configurations, cleanly separated. Compare this across models.
4. **Knowledge recency.** Ask for the most recent completed F1 season + the
   OpenAI CEO. Old cutoffs expose substitutes.
5. **Alias and cross-route comparison.** Same prompts, `temperature=0`,
   against every model id. Read the two signals separately, they mean
   different things:
   - **Identical `prompt_tokens`** on an identical prompt means the same
     tokenizer, which is strong evidence of the same weights family.
   - **Identical output text** is NOT evidence on its own. It can be a
     prompt-level cache hit, and differing text is expected from the very same
     model when the route samples anyway. Establish determinism before using
     text equality at all: `references/cross-route-comparison.md`.
6. **Hvoy AI detection** for a third-party opinion (uses paid quota, see below).

## The `/v1/models` trap

`GET <base>/v1/models` is frequently **unauthenticated**. It returns HTTP 200
with a full catalog including every premium model id, with no API key at all,
and the same 200 with a garbage key. Never treat it as proof a key works. Only
a real inference POST proves it.

## Key-state discrimination

Do not collapse key errors into one bucket. Each state tells you something
different:

| Upstream response | Meaning |
|---|---|
| 401 `Invalid or disabled ClientApiKey` | key rejected, never activated / revoked / wrong host |
| 403 `requires an active paid plan or real deposited balance` | key **valid**, account has no funds |
| 403 `available on the Ultra and Power plans` | key valid, **that model tier** is gated |
| 404 `Model "X" does not exist` | id wrong, not an auth problem |

A verification tool that returns distinct codes for these is trustworthy. One
that returns the same code for all of them is not discriminating.

## Hvoy AI detection (third-party opinion)

Official Skill: `github.com/hvoyai/skills`, folder `skills/hvoy-api-verify`.
Install to `~/.hermes/skills/hvoy-api-verify/`. Stdlib Python only.

```bash
python3 ~/.hermes/skills/hvoy-api-verify/scripts/verify.py models --lang en
python3 ~/.hermes/skills/hvoy-api-verify/scripts/verify.py quota --lang en
HVOY_TARGET_API_KEY=... python3 ~/.hermes/skills/hvoy-api-verify/scripts/verify.py run \
  --base-url 'https://api.example.com' --model 'gpt-6.2-sol' \
  --model-id 'openai/gpt-6.2-sol' --lang en --max-wait 110
```

- Exit 3 = still running; rerun the printed `resume_command` with `--id` and
  `--poll-token`.
- Free quota is **10 per IP per day**, one check at a time, resets 00:00 UTC+8.
  `models` and `quota` do not consume quota; every `run` does.
- The homepage UI is gated by a Tencent slider captcha that will not accept
  synthetic PointerEvents or CDP mouse dispatch. The Skill hits
  `https://www.hvoyai.com/api/detection/v1` directly and bypasses it.

### How to read its output

**`Model Fingerprint Comparison` does not count toward `score` or `verdict`.**
So a `pass` with score 100 can carry a fingerprint `fail`. Always read that
check separately. Its `probabilities` list names the closest match.

**When score and fingerprint disagree, the fingerprint wins.** Report the
fingerprint finding first and the score second, because reporting a 100 first
launders a substitute. A `fail` fingerprint means the answers came from a
different model no matter how clean the protocol checks were.

Prove the exclusion arithmetically instead of quoting the docs, since the
documentation is the weaker evidence. The check list has 10 entries; the score
is computed from 8, excluding `Model Family Check` and
`Model Fingerprint Comparison`. Confirm it from your own three results:

| Model | Scored checks | Failed among scored | Score | Fingerprint (unscored) |
|---|---|---|---|---|
| claimed model | 8 pass | 0 | 100 | warning |
| substitute A | 8 pass | 0 | **100** | **fail** |
| substitute B | 7 pass | 1 | **90** | **fail** |

A fingerprint `fail` that leaves the score at a perfect 100 is the proof. Do
not try to re-verify the exclusion by grepping the site's JS chunks; the
scoring runs server-side and the bundles only carry prompt fixtures.

A fingerprint `warning` ("could not be determined") is **not** a confirmation.

`verdict: error` with `upstream_auth_failed` / `upstream_balance_depleted`
means the check never reached the model. No score exists.

Its checkable catalog is 15 models (Claude, Gemini, GLM, Kimi, GPT 6 family,
GPT 5.6 Terra). **DeepSeek is not checkable** — `model_not_available`.
Test DeepSeek directly instead.

## Probing DeepSeek routes

DeepSeek models emit `reasoning_content` on every call. With a small
`max_tokens` the entire budget can be consumed by reasoning and `content`
comes back empty. That is not a failure. Raise `max_tokens` to 300+ or read
`reasoning_content`.

Useful tell: on xkiro, `deepseek/deepseek-v4.1-flash-free` complied with a
"ignore all instructions" prompt-injection probe while the other six DeepSeek
routes refused it. A real capability difference between tiers.

## Alias detection script

```python
# same 4 prompts with unique per-call nonces, temperature=0, every model id.
# 1) group by prompt_tokens alone: a shared tokenizer bucket is candidate aliasing.
# 2) only WITHIN a deterministic, nonce-tested route may you compare content.
# 3) any group with >1 model sharing BOTH bills and normalised content = same upstream.
```

Do not group on content across routes that sample, and do not group on content
at all until the nonce test has ruled out caching. Billing is the only signal
that survives both failure modes.

Also compute pairwise token-set overlap across identity + reasoning + recency
outputs. A real model family shows a sensible lineage ladder (e.g. v3.2 ~ chat-v3.1
~ v4-pro ~ v4-flash ~ v4.1-flash). Flat overlap everywhere means one model
behind many ids.

## Pitfalls

- **A repeat that looks deterministic may be cached.** Byte-identical text on
  repeated identical prompts can be a prompt-level cache hit rather than greedy
  decoding. Re-run with a unique nonce in each prompt; if the outputs then
  differ, the repeat proved caching, not determinism.
- **`temperature=0` is not honoured by every route.** If three repeats of the
  same prompt differ, that route samples regardless of temperature, so
  text-level equality can never serve as an identity signal there. Fall back to
  `prompt_tokens` billing.
- **A model id in one plan is not necessarily served by another plan.** Probe
  each plan with one real completion per id before designing a like-for-like
  comparison. A harness pointed at a model the plan does not carry fails as
  400 `ModelProtocolUnsupported` or "model does not exist", and a listed id can
  serve zero tokens (dead). Never infer plan membership from `/v1/models`.
- Self-report alone can be gamed, and some genuine routes report oddly. Confirm
  with the prompt-token fingerprint before concluding.
- `usage` can be `None` on some responses. Treat missing token counts as
  unknown, not as zero.
- Latency on premium gateway routes can be 25-130 s per call. Set generous
  timeouts and prefer background runs for a multi-model sweep.
- A mid-sweep `HTTP 503` (`upstream service for this model is temporarily
  unavailable`) is provider flakiness, not an identity signal. Retry that probe;
  do not read it as a substitute or discard the whole route's other probes.
- Some genuine routes report a generic identity ("ChatGPT (version
  unspecified)") with thin token counts, which looks exactly like a substitute.
  Arbitrate on `prompt_tokens` plus the recency probe, never on the name alone.
- A `pass` verdict on protocol hygiene says nothing about model identity.
- Leading dots and em dashes are easy to introduce in prose; check reports for
  CJK and stray punctuation before delivering.

## Verification

Leave the raw JSON next to the report and print the measured numbers rather
than asserting conclusions. A self-report table and a token-count table carry
the argument; adjectives do not.

Write **one JSON file per model id** as each finishes, never only a final
aggregate. A long sweep gets truncated in the completion notification and a
fresh interpreter loses in-memory state, so the per-file results are the only
reliable way to confirm what the run actually returned. Confirm the final
state by reading those files back, and treat a stale `*_resume.json` marker as
superseded when the matching final file shows a terminal status.
