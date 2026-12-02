---
name: skill-discovery-economy
description: Use when skill-token cost or a skill picker is questioned.
version: 1.0.0
---
# Skill discovery economy

The skill catalog is injected every turn. At ~900 skills that is ~18k tokens, and the catalog is
~6% of a month's token bill on this box (measured: 32.6k API calls, 592M catalog tokens of 9.4B
total input). Descriptions are already truncated to ~80 chars/row, so only ROW CONTENT changes cost.

**Size the TOOL SCHEMAS before optimising the catalog.** In an agent that loads many MCP servers one
verbose server can cost 10x the whole skill list: in xkcode, measuring an actual request showed
**928 tool schemas = 346,555 tok (98% of the turn)** against a 4,285-tok conversation and a
1,209-tok system prompt. Two servers (vercel 275 tools, craft-anything 322) were 83% of it. Measure
both, fix the bigger one.

The tool array is **byte-identical on every request whatever the task** — the provider bills for the
declaration whether or not the model calls the tool, so "it was never used" is not a defence. The only
lever that works is the number of enabled servers; verify any claimed deferred/filtered loading by
re-counting the tools declared, never by reading the flag's docs.

Audit with `scripts/mcp_tool_schema_sizes.py` (per-server `tools/list` sizing, no model call). For
the full method — the three measurement levels, cross-validating against the provider's own
`prompt_tokens`, the `cached_tokens` nuance, and the capability check to run BEFORE proposing any
cut — see **`references/mcp-schema-cost-audit.md`**.

## The architecture that works: names in the prompt, descriptions on demand

A names-only catalog (~9k tok) plus one ranking call per task is the whole design. Measured on this
box: 18,144 -> 8,949 catalog tokens (-50.7%), all 894 rows still present, query recall@1 18/20 and
recall@3 20/20 on a 20-query sweep of the real catalog.

Three pieces, all built:

1. **Hermes prompt** (`agent/prompt_builder.py`, config `skills.names_only_catalog: true`) — every
   category is demoted to a comma-separated names line. `_render_skills_index` NEVER drops an entry;
   pruning was tried upstream and caused silent capability loss.
2. **`skills_list(query=...)`** (`tools/skills_tool.py`) — BM25F over name (4x) / category (2x) /
   description (1x), in-process over rows already in memory. ~550 tok for the top 8.
3. **`skill-find-mcp`** (`~/.hermes/scripts/skill_find_mcp.py`, wrapper `~/.local/bin/skill-find-mcp`)
   — the same ranker as an MCP server with `skill_find` / `skill_read` / `catalog_size`, so
   non-Hermes agents (xkcode, Codex, Claude Code) get the same lookup.

## Pitfalls that cost real debugging time

- **BM25 per field, not one concatenated doc.** A 250-char description buries a name hit when all
  fields share one length norm. `roblox-data-stores` lost to `data-scraper-agent` until each field
  got its own norm (BM25F).
- **`sort_skills()` after ranking destroys the ranking.** Alphabetical output looked plausible and
  scored 3/16 top-1. Sort only when there is NO query.
- **Stopwords are load-bearing.** "make a tiktok video" matched `make-interfaces-feel-better`
  because "make" sits in hundreds of descriptions. Dropping verbs/filler moved short-form-video to #1.
- **Light stemming**: cut tokens >5 chars to 5 (`deployments` -> `deplo`). Without it "vercel deploy
  blocked" misses `vercel-deployment` entirely.
- **IDF-weighted coordination coverage.** A skill matching one common query token ("model" from its
  name) outranked skills matching the distinctive "excel". Weighting coverage by per-token IDF fixed
  the spreadsheet queries.
- **The preamble must change with the catalog.** A names-only index under the old "scan the skills
  below" instruction is an instruction the model cannot follow. `skills_list(query=...)` must be named
  explicitly in the prompt, or the model ships without skills and nobody notices.
- **Prompt cache key includes the flag.** `_SKILLS_PROMPT_CACHE` keys on `_names_only_catalog_enabled()`;
  without it, flipping the config serves the stale prompt until restart.

## xkcode specifics

- Its own renderer already falls back to names-only when the listing exceeds `skills.metadataBudget`
  (20,000 chars) — with an 863-skill catalog that fallback is ALWAYS active, and it has no search
  tool of its own. That is why `skill-find-mcp` matters there.
- Config lives in `~/.xkcode/cli/config.json` under `mcp.servers`; `alwaysLoad: true` is right for a
  discovery tool.
- Point the MCP entry at the **wrapper**, never at a `~/.hermes/installs/<hash>/.../venv/bin/python`
  path; the hash changes on `hermes update`.
- Its user-instruction slot is `$HOME/.xkcode/AGENTS.md` (resolved by `rVa()` in `zcode.cjs`,
  100 KB cap). It is a protected agent-instruction file: a write needs explicit user approval, and a
  timed-out approval prompt counts as refusal, not consent.
- `skill_find` is what restores the descriptions the 20k-char `metadataBudget` drops. See
  `xkiro-agent-harness` for the MCP/subagent wiring.

### The two costs that actually matter in xkcode

1. **`skills.roots` defaults to the whole home directory.** With `roots: ["/home/attila"]` it scans
   4,743 SKILL.md files (backups, agent profiles, project docs, other tools' skill dirs) and renders a
   full absolute path per skill. `skills.enabled: false` + `skill-find-mcp` for discovery measured
   5.1% of a turn. Narrowing `roots` instead is NOT a reliable win (measured *higher* in one A/B);
   turn it off. Cost: the native `Skill` tool dies with it (`skillPort` is undefined when
   `skills.enabled` is false), so `skill_read` must be used — and the AGENTS.md skills section must be
   rewritten to match, or the prompt describes a listing that no longer exists.
2. **Every enabled MCP server's tool schemas load on EVERY turn.** This dwarfs the skill catalog:
   `rea` alone was 170 tools / 2,116,060 chars of JSON schema for reverse-engineering tools used
   rarely. Disabling it took a turn from 514,648 to 377,923 tokens — **-136,725, -26.6%**, more than
   the entire skill catalog ever cost. Audit before assuming which server is expensive: stdio
   JSON-RPC `tools/list`, then size `len(json.dumps(tool))` per tool. A server with a 8.7k-char
   MEDIAN schema and 170 tools is the usual culprit.
   `toolSearchMode: "auto"` (in `~/.xkcode/v2/setting.json`, not config.json) made NO measurable
   difference here — do not count on it to defer schemas.

### Re-enabling a disabled server

`~/.xkcode/cli/config.json` → `mcp.servers.<name>.enabled = true`. Backups sit beside each file as
`config.json.bak-*` / `setting.json.bak-*`. Measure with the `model_usage` table in
`~/.xkcode/cli/db/db.sqlite` (`input_tokens`, `started_at` in epoch MILLISECONDS — a seconds-based
marker silently matches every row).

## Claude Code: the coding-specialist slice

Role split: Hermes orchestrates and owns the heavy MCPs; Claude Code writes, reviews and verifies code.
Connected here: **codegraph, lightrag, skill-find** only (~1,188 tok/turn total). Deliberately absent:
vercel, supabase, craft-anything, rea, blender, packet-tracer, opensandbox, earshot — each belongs to the
orchestrator, and vercel alone would add 190k tokens per turn.

### Three silences that cost debugging time

- **`claude agents --json` lists PLUGIN agents only.** Empty output does NOT mean your files failed to
  parse. Do not rewrite working config chasing that signal; validate with
  `claude --agents <file.json> -p 'x'` instead, which errors on a bad schema and prints output on a good one.
- **`tools:` must be a YAML ARRAY.** A comma-separated string is rejected outright
  (`tools: Invalid input: expected array, received string`), and in a file it is dropped with no message.
- **Registration is not permission.** An MCP tool needs BOTH `claude mcp add --scope user` AND a
  `mcp__<server>__<tool>` entry in `permissions.allow` in `~/.claude/settings.json`. Without the allowlist
  entry the tool reports "you haven't granted it yet", which reads exactly like a broken server.
  Subagents also need `Bash(python3:*)`, `WebFetch`, `WebSearch` or they cannot run a harness or cite
  a source, and will (correctly) report that they could not verify anything.

### Visual QA harness

`~/.hermes/scripts/qa_screenshot.py <url> [outdir] [--full] [--probe '<json>']` captures real Chromium at
1440x900 and 390x844 and returns measured facts, not prose: `overflowX`, `wideElements`, `clippedText`,
`imagesBroken`, `pageHeight`, `consoleErrors`, plus `probes` (x/y/w/h/visible per selector).
Always judge the PNGs too — verify with `Read` on the image path. Cache-bust (`?cb=<ts>`) before capture
when the site was just deployed, or you photograph a stale build.
Verify a harness on BOTH directions before trusting it: planted defects must fire, and a clean page must
return zeros (this one was checked both ways: 1225px overflow and a 44-in-18 box detected, clean page 0).

### Language drift

glm/deepseek models drift into Chinese in subagent output even when the parent session is English. A
`## Language — Always answer in English` block in EVERY agent file plus the top-level CLAUDE.md fixed it;
verified 0 CJK characters after. Check for CJK in any subagent output before relaying it.

### Vision

The coding model has native vision and Claude Code forwards images through the bridge correctly (a 64x64
red PNG answered "Red"), so visual QA needs no separate vision tool. A direct API vision probe needs
`max_tokens >= 2000`: reasoning consumes a 50-token budget and returns empty content with
`finish_reason: length`.

## Re-apply after `hermes update`

`python3 ~/.hermes/scripts/ensure_agent_patches.py` repairs the prompt gate and renderer (string
swaps) and calls `~/.hermes/scripts/ensure_skills_query_patch.py` for the 120-line BM25F block, which
is deliberately a script: a 120-line string anchor is what silently rots.

Guard tests: `~/.hermes/hermes-agent/tests/tools/test_skills_names_only.py` (7 checks) and
`~/.hermes/scripts/check_skill_find_mcp.py` (live stdio handshake + real tool calls).

**Never name a guard script `test_*.py` under `~/.hermes/scripts/`.** The disk-cleanup sweeper
classifies by filename prefix and deletes them: every deletion it has made in that directory is a
`test_*` file, and it has eaten the same guard more than once after it was re-created. A guard that
gets swept is not a guard. `hermes-agent/tests/` is never swept, so pytest-style tests belong
there; scripts under `~/.hermes/scripts/` use `check_` or `ensure_` prefixes.

Corollary: when a script you verified vanishes, check `~/.hermes/disk-cleanup/cleanup.log` for a
`DELETED:` line before assuming the write failed — and fix the *name*, not just the file.

## What NOT to do

- Do not prune or delete skills to save tokens. Capability loss is silent; nothing is gained per-turn
  that the on-demand query does not restore.
- Do not reach for LightRAG as the picker. It is a graph + LLM pass (seconds, real tokens) for
  conceptual questions ABOUT the corpus. Keyword ranking is the cheap first hop.
