---
name: campaign-execution
description: Plan and draft evidence-driven marketing campaigns (Workflow B) combining RMBC copywriting, one-variable ad tests, CRO landing variants, and UTM measurement under a strict draft-only gate.
---

# Marketing Campaign Execution (Workflow B)

## Purpose
Produce publishing-ready marketing campaign packages (positioning, angles, ad copy variants, landing CRO tests, measurement framework) without AI slop or unauthorized spend.

## Activation Criteria
Use when launching a product, running an ad campaign, building landing-page messaging, or planning SEO/content distribution.

## Required Inputs
- Product description, verified features, and pricing.
- Target audience / ICP (from `PRD.md` or `RESEARCH.md`).
- Campaign objective (leads, signups, demos, sales) and channels.

## Execution Workflow
1. Load `rmbc-context` when writing direct-response copy (on `marketing` profile).
2. Research audience language and competing ads via `web_search` / `firecrawl`.
3. Define positioning: target segment, problem, unique mechanism, verified proof (no invented numbers), and key objections.
4. Generate 3 to 5 distinct creative angles (e.g., problem-first, pattern-interrupt, direct-callout, concrete-workflow).
5. Write ad copy variants isolating **one variable per test** (hook test first, then CTA/offer test). Score every draft on RMBC's 4 dimensions (specificity, mechanism novelty, proof believability, CTA clarity).
6. Draft landing page hero/CTA CRO variants matching the ad hook (message-match).
7. Define measurement schema: primary KPI, secondary KPIs, UTM taxonomy (`utm_source`, `utm_medium`, `utm_campaign`, `utm_content`), and kill/scale thresholds.
8. Hand off visual/video briefs to `designer` and `channel` (Workflow D).
9. Stamp every deliverable `DRAFT - REQUIRES FOUNDER APPROVAL`.

## Decision Rules
- Reject vague buzzwords ("revolutionary", "seamless", "game-changer", "supercharge").
- Never invent customer testimonials, case-study percentages, or fake urgency.
- Never publish posts or launch/modify paid campaigns autonomously.

## Expected Outputs
- `positioning.md`, `ad-copy-variants.md`, `landing-cro-variants.md`, `measurement-framework.md` (or consolidated `CAMPAIGN.md`).

## Quality Checks
- Every hook matches its CTA promise.
- Every numeric claim is verified or clearly marked as an internal target/placeholder.
- Approval header present on all publishing-ready drafts.

## Failure Handling
If product proof is missing, substitute transparent demo/mechanism proof instead of fabricating testimonials.
