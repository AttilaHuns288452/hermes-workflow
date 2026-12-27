# Comparing one model id that two gateways both claim to serve

Use when the question is "are these two routes the same model, and are they
really the same model the plan advertises" rather than "is this route a
substitute".

## Why naive comparison fails

Two gateways serving the same weights still disagree on output text, because
they differ in sampling defaults, system prompts and serving stack. Two
gateways serving *different* weights can also produce near-identical text for
short, easy prompts. Text similarity is therefore a weak signal in both
directions. Billing is the strong one.

## Procedure

1. **Fix membership first.** Send one real completion per model id on *each*
   plan. Record which ids are served, which reject, and which return empty.
   Only ids served by both plans enter the comparison. A missing id ends the
   question for that model: there is nothing to compare, and saying so is the
   finding.
2. **Bill the same prompt on both routes.** Send a long fixed system prompt
   plus a fixed user turn with `max_tokens` small enough to stay cheap. Compare
   `usage.prompt_tokens`.
   - Equal counts (within a token or two) means the same tokenizer, so the same
     weights family.
   - A large gap on the *same* text means a different tokenizer or a wrapper
     injecting its own prompt, so treat identity as unproven.
3. **Establish determinism per route before comparing text.** Repeat one fixed
   prompt three times at `temperature=0`.
   - Three identical outputs: candidate deterministic. Confirm it is not a
     cache (step 4) before trusting it.
   - Three different outputs: the route samples regardless of temperature.
     Never use text equality on this route; report the variance as the finding.
4. **Break the cache.** Re-run the same three calls with a unique nonce
   appended to each prompt (a short request id is enough), normalise the nonce
   out of the output, then compare. Still identical means genuinely greedy;
   now varying means the earlier determinism was a cache hit.
5. **Profile behaviour, not just identity.** Differences that matter to a user
   choosing a route: reasoning-channel presence, tool-call emission, code fence
   conventions, refusal style, latency, and whether a trivial prompt returns
   empty `content` because the budget went to `reasoning_content`.

## Reporting shape

A table with one row per route and these columns carries the whole argument:
`model id served`, `prompt_tokens`, `deterministic (Y/N)`, `cache-tested (Y/N)`,
`notable behaviour`. State the conclusion as a rule the evidence supports:
"same tokenizer, different serving stack, output equality unavailable" is a
complete and honest answer. Do not upgrade it to "same model" without the
billing match, and do not downgrade it to "substitute" because the text
differed.

## Many version labels on one gateway

A gateway can advertise `model-6.2`, `model-6.1` and `model-6` and serve one
model behind all three. Treat it as an alias question, not an upgrade question.

1. Same prompts, small `max_tokens`, every label.
2. Compare `usage.prompt_tokens` per prompt. **Identical counts across all
   labels** is the decisive signal: one tokenizer, so treat them as one weights
   family until something contradicts it.
3. Compare text only on a route that passed the nonce test. Count exact matches
   on the deterministic prompts, similarity on the open-ended ones.
4. A genuine version bump keeps the tokenizer but changes answers on open-ended
   prompts and usually drifts the billing a little. Three labels with identical
   billing, identical answers wherever the answer is determinate, and ~0.8
   similarity elsewhere is one model with sampling jitter, not three releases.

Report "these version labels are one model", and state plainly that which name
is the accurate one cannot be determined from outside.

## Pitfalls

- A `400 ModelProtocolUnsupported` on a decision/reasoning endpoint does not
  mean the model is absent; it means the wrong protocol for that id. Re-probe
  with a plain chat completion before recording it as missing.
- Do not compare `reasoning_content` across routes without checking whether one
  route even emits that field.
- Empty `content` with a small `max_tokens` is budget exhaustion, not a dead
  route. Raise the budget before concluding.
