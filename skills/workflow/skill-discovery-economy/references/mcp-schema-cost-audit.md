# Auditing what an agent turn actually costs in tokens

An agent's per-turn cost is dominated by things nobody suspects. Measure before cutting, and measure
at the level that gives the answer cheaply.

## Three levels, cheapest first

**1. Deterministic render calculation** (no model call, instant).
For anything the agent renders from files (a skill catalog, an instruction file), replicate the
renderer's format and count chars. This settles "is the catalog the problem" in one second:

```python
blob = prefix + "\n".join(f"- {n}: {d} (file: {p})" for n, d, p in rows)
print(len(blob), len(blob) // 4)   # chars/4 is a good-enough estimator
```

Beware the renderer's own budget rule: if `len(blob)` exceeds a configured budget the agent may
switch to a cheaper format, so compute BOTH branches and report which one actually applies.

**2. `tools/list` per MCP server** (a few hundred ms per server, no model call).
Each stdio MCP server can be asked for its schemas directly. This attributes cost per server, which
is the number you need to decide what to cut. Use
`scripts/mcp_tool_schema_sizes.py` in this skill.

**3. Live request capture** (one real model call).
Only this proves the total. A diagnostic proxy in front of the provider records the outgoing request
body and splits it into system prompt / conversation / tool schemas, then reads the provider's own
`usage` from the response stream and reports both side by side. `~/.hermes/xkiro/measure_shim.py`
does this for xkcode; the same shape works for any OpenAI-compatible provider (log
`len(body)`, parse `messages` by role, `len(json.dumps(tools))`, tee the response).

## Cross-validate, never trust one number

The provider's `prompt_tokens` and a `chars/4` estimate landing within ~10% of each other means both
are trustworthy. If they disagree wildly, a request field is being counted that you did not account
for (embedded images, a second system message, duplicated tool definitions).

## Worked example: xkcode, 928 tools

A single `-p "Reply with exactly: BENCHMARK"` call:

```
request body       1,343,192 bytes
tools              928 schemas   1,386,222 chars  = ~346,555 tok
system prompt                     4,839 chars   = ~1,209 tok
conversation                     17,143 chars   = ~4,285 tok
provider prompt_tokens          377,922        (est 352,051, -7%)
cached_tokens                   377,600        (99.9%)
completion_tokens                     4
```

**98% of the turn was tool schemas.** The skill catalog, SOUL, memory and the user's actual question
together were under 2%. Per-server attribution:

| server | tools | schema chars | share |
|---|---|---|---|
| vercel | 275 | 760,551 | 55.6% |
| craft-anything | 322 | 377,588 | 27.6% |
| packet-tracer | 61 | 83,655 | 6.1% |
| opensandbox | 19 | 53,894 | 3.9% |
| supabase | 36 | 35,979 | 2.6% |
| earshot | 16 | 27,425 | 2.0% |
| blender | 10 | 19,740 | 1.4% |
| everything else (5 servers) | 117 | ~18,000 | 1.3% |

The profile to look for: **many tools with a large median schema**. `rea` (170 tools, median 8,746
chars each) and `vercel` (275 tools) are that shape; a server with 3 tools is never the problem
however verbose they are.

## The `cached_tokens` nuance (do not over-cut)

377,600 of those 377,922 prompt tokens were cache reads. Cached input bills at roughly a tenth of
fresh input, so the dollar cost is far below what the raw number suggests. What the number DOES cost
fully is **context window**: that much of every request is spent before the user's first word, which
caps usable session length.

State both consequences when proposing a cut. "Saves N tokens of billing" and "saves N tokens of
context" are different claims and the user will notice which one you made.

## Capability check before cutting anything

Do this BEFORE proposing a cut, not after:

1. **Is there an independent fallback?** `command -v` the real binary or CLI. A git-push deploy path
   survives losing a deploy MCP; a reverse-engineering MCP has no substitute for Ghidra-class work.
2. **Is the other agent affected?** Hermes and xkcode keep SEPARATE MCP configs. Disabling a server
   in `~/.xkcode/cli/config.json` leaves `hermes mcp list` untouched. Say which agent loses access
   and which keeps it.
3. **Do the tools actually work?** A server can advertise 322 tools while its primary engine is
   unrouted; check before pricing it as capability.
4. **How often is it used?** A rarely-used 190k-token server is the right cut; a daily-use 20k one is
   not.
5. **Is the cut reversible in one step?** Prefer flags over uninstalling. Say exactly how to restore.

Present the trade as recoverable-with-cost, not as a loss, and let the user choose the scope: they
may want only the single worst offender rather than the top three.

## Re-measure after cutting

One call is not enough to detect a change: identical-looking runs varied by ~7k tokens, and one
config measured HIGHER than the baseline it was supposed to beat. Take the post-change measurement
from the provider's `usage`, sum across the calls in one run, and compare against a baseline captured
the same way. A single-sample A/B that contradicts your arithmetic is noise, not a discovery.

## Prove the change survives the automation that owns the file

A hand-edited config is not persisted until something has tried to overwrite it and failed. Synced
config files are rewritten by scheduled jobs that rebuild from a source of truth, and a rebuild that
replaces a whole block drops two things silently: **servers that exist only in the target file**, and
**explicit `enabled: false` opt-outs** (the source says `true`). Both restore the cost you just removed.

So after any cost edit to a synced config: run the sync once yourself, then re-read the file and
re-count the tools actually declared. Do not wait for the nightly run to discover it. The tell is a
count that matches the pre-optimisation number — a change that looks applied but is not.

Fix the sync itself, not the file: preserve keys absent from the source, honour a target-side
`enabled: false`, and carry target-only settings forward. A sync should add and update; it should
never resurrect or delete.
