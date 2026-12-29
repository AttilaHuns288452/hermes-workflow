---
name: decide
description: "Auto-loaded capability router and Tier 2/3 loop."
---

# /decide (Auto-Loaded Router)

Runs every turn via `skills.auto_load`. Environmental truth wins: `live probe > config.yaml > runtime state > docs > memory > assumptions`. Never hardcode model IDs here.

## Tier Gate (hard, never escalate upward)
- **Tier 1 (atomic / literal / 1-3 files):** <=1 skill, direct fix, verify changed behavior only, no research/delegation/ceremony.
- **Tier 2 (normal):** route class -> shortlist <=3 verified skills/MCPs -> implement -> verify -> fix until green.
- **Tier 3 (complex / multi-wave):** plan -> delegate parallel specialists (`delegate_task(profile=...)`) -> integrate -> independent QA -> iterate until all gates pass.

## Capability Class -> Primary Route
| Class | Primary tools / MCPs / skills |
|---|---|
| `code` | `codegraph` + `omh-lsp` (`lsp_*`) + `software-engineering` + project skill -> `opensandbox` / `supabase` / `vercel` / `hermes-security` / `code-review` / `four-phase-debugging` |
| `design` | OpenDesign (`localhost:7456`, probe) or `impeccable` / `design-system` -> `webapp-release-qa` (max 2 visual passes) |
| `research` | `web_search` / `web_extract` (TinyFish) -> `firecrawl` MCP -> `scrapling` |
| `ops/system` | `devops/*`, `workflow/hermes-backup-workflow`, `hermes-kanban-setup` |
| `media/docs` | `video-ad-production`, `hyperframes`, `flow`, `blender`, `tripo`, `earshot`, `pagecast`, `productivity/*` |
| `data/finance` | `data-science/*`, `llmquant-*` (`llmquant-data` MCP), `trading` (BingX VST) |
| `hermes-internal` | `hermes-agent`, `subagent-delegation`, `ecosystem-audit` |
| `startup-os` | `startup-orchestrator`, `product-validation-prd`, `campaign-execution`, `customer-acquisition-crm` |

## Tool, MCP & Specialist Routing
- Query `python3 ~/.hermes/scripts/lightrag_find.py "<query>"` before `skill_view`.
- Verify MCPs (`hermes mcp list`); use `tool_search -> tool_describe -> tool_call` for deferred MCP/plugin tools before falling back to raw shell.
- Pass `profile:` on `delegate_task` (`engineering`, `qa`, `designer`, `research`, `documents`, `finance`, `trading`, `marketing`, `sales`, `channel`, `learning`, `local`); omit only for tiny generic helpers.

## Autonomous Tier 2/3 Completion Loop
- Treat Tier 2/3 work as a queue until verified done, not one turn: checklist/waves -> execute -> run real tests/builds/E2E/QA -> fix every failure and residual defect in a loop before reporting complete.
- Re-route whenever the phase shifts capability class (code -> design -> QA -> deploy).
- Stop only for: (1) human-only approval/credential/decision; (2) genuine blocker after distinct retries (max 2 identical retries, then diagnose/switch); (3) detached long-running handle; (4) all requested items verified with real output.

## Verification & Recovery Ladder
- **Verify:** Code -> tests/build + state; Delegated -> read back files/diffs (`hermes verify` for Tier 3); Visual -> render + vision; Research -> cited sources; Deploy -> live check.
- **Recover:** retry once if transient -> diagnose root cause -> switch tool/skill -> fallback -> report honest blocker. Never repeat an identical no-progress call.

Deep refs (Tier 3 only): `references/pipeline.md` (12-step pipeline), `references/routing-tables.md` (full MCP/plugin/ECC tables and delegation contracts).
