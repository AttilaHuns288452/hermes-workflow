# Detection error codes and control matrix

## `error.code` taxonomy

| code | stage reached | cause | not the same as |
|---|---|---|---|
| `upstream_auth_failed` | request sent, rejected at auth | key invalid, disabled, revoked, expired, or issued for another host | a fake/substituted model — nothing ran |
| `upstream_balance_depleted` | auth passed, billing refused | key is real, but no plan/credits for this model | a dead key |
| `model_not_available` | no request sent | hvoyai.com does not check that model id | a provider failure |
| `rate_limited` (+ `retry_after_seconds`) | throttled | daily or concurrency limit | any model or key verdict |

`verdict: error` with `score: null`, `checks: []` and `report_url: null` always
means zero checks executed. Only a `pass` or `fail` verdict says anything about
whether the model is genuine.

## Control matrix

Run these to attribute an `error`, cheapest and most decisive first:

| # | Key | Model | If you see | Conclusion |
|---|---|---|---|---|
| 1 | pasted key | named model | `upstream_auth_failed` | key rejected — continue to 2 |
| 2 | pasted key | a second supported model | same `upstream_auth_failed` | failure is key-level, not model-level |
| 3 | a known-good key | named model | `upstream_balance_depleted` | backend does real auth, so the pasted key is genuinely rejected |
| 4 | pasted key | any model | `upstream_balance_depleted` | key is fine, account just needs funds |
| 5 | pasted key | any model | `model_not_available` | wrong model choice, not a verdict |

Control 3 is the one that proves the tool works and the key does not: a different
`error.code` from a known-good key shows the backend distinguishes rejected keys
from accepted-but-unfunded ones. Each run spends one free check, so plan two to
four targeted runs rather than a sweep.

## Direct provider probes

Only when you need to confirm outside hvoyai.com. Inference routes are POST — a
`GET` on a POST-only path returns 404, which reads like a missing route when the
route is fine.

```bash
curl -s -o /tmp/o.json -w '%{http_code}\n' \
  -X POST https://HOST/v1/chat/completions \
  -H "Authorization: Bearer $KEY" \
  -H 'Content-Type: application/json' \
  -d '{"model":"MODEL","messages":[{"role":"user","content":"hi"}],"max_tokens":1}'
```

| Response | Meaning |
|---|---|
| 401 "invalid/disabled ... key" | key rejected at auth, on every model and header |
| 403 "requires ... plan or balance" | key valid, model/plan not purchased |
| 200 | key works — now the hvoyai check is meaningful |

Vary the auth header (`Authorization: Bearer`, `x-api-key`, `api-key`) and the
protocol (`/v1/chat/completions`, `/v1/messages`, `/v1/responses`) before
concluding a key is dead; some gateways accept only one shape and answer 401/404
to the others.

## The model-catalog trap

`GET /v1/models` on some gateways is **unauthenticated** and returns the full
catalog to any caller, including an obviously fake key. A 200 with the target
model listed is not evidence the key under test works. Confirm with a POST that
returns a completion, never with the catalog listing.

## Quota

A check that fails on auth or on balance still consumes one free check; a check
that fails on hvoyai.com's own side does not. `quota.remaining_today` after each
run is the ground truth — read the limit and concurrency from `quota`, never from
memory.
