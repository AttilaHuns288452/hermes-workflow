---
name: customer-acquisition-crm
description: Run Workflow C outbound sales using public-web lead research, ICP scoring, personalized outreach drafts, proposals, and local SQLite CRM tracking with a hard propose-don't-send gate.
---

# Customer Acquisition & CRM (Workflow C)

## Purpose
Convert an offer and ICP into qualified leads, verified public evidence, personalized outreach drafts, proposal drafts, and a live weighted pipeline inside `crm.db`.

## Activation Criteria
Use for ICP definition, prospect research, lead qualification, cold outreach drafting, sales proposals, follow-up tracking, or CRM pipeline reporting.

## Required Inputs
- Service/product offer and pricing range.
- Target geography, industry, and disqualifiers.
- Optional CRM DB path (defaults to `~/.hermes/startup-os/sales/crm.db`; use `--db` for sandboxes).

## Execution Workflow
1. Define ICP and hard disqualifiers in `icp.md` (include willingness-to-pay rationale).
2. Research real prospects via `web_search` / `firecrawl` (or Gojiberry MCP only if authenticated). Record verifiable public URLs. Never invent email addresses or names.
3. Log every prospect via `python3 ~/.hermes/startup-os/tools/startup_crm.py [--db <db>] add-lead ...`.
4. Score and qualify (`qualify --lead-id <id> --icp-score <0-100> --status QUALIFIED|NURTURE|DISQUALIFIED`).
5. Draft personalized multi-step outreach grounded in real prospect details (specific clinic/company fact, clear problem, low-friction CTA, zero hype). Save via `save-draft` (always `PENDING_HUMAN_APPROVAL`).
6. Create tailored proposal drafts and register them with `save-proposal`.
7. Export pipeline snapshot via `export-md` (`PIPELINE.md`) and list upcoming actions via `followups`.
8. After founder reviews and sends manually, log interactions (`log-interaction`) and update stages (`set-stage`).

## Relevant Tools
- `~/.hermes/startup-os/tools/startup_crm.py`
- `sales-os` (Gojiberry 13-role framework on `sales` profile)
- `web_search`, `firecrawl`

## Decision Rules
- **Hard approval gate:** NEVER send outreach autonomously (`--send` is blocked in `startup_crm.py` with exit code 2).
- Missing email/contact? Leave blank and record the verified website/contact page instead of guessing.

## Expected Outputs
- `icp.md`, `proposal.md`, populated CRM DB, exported `PIPELINE.md`, and `PENDING_HUMAN_APPROVAL` outreach drafts.

## Quality Checks
- Every lead has a verified `evidence_url`.
- Zero invented emails, fake reply quotes, or phantom sends.
- Weighted pipeline value equals `sum(deal_value_php * probability)` excluding `LOST`.

## Failure Handling
If a prospect's site blocks scraping, mark the field unverified and use secondary public listings (maps/directories/social pages).
