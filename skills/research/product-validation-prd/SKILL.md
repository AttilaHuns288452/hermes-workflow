---
name: product-validation-prd
description: Validate startup ideas with market/competitor evidence, customer discovery hypotheses, pricing logic, and prioritized PRDs before engineering begins.
---

# Product Validation & PRD

## Purpose
Turn a raw business idea into an evidence-backed `RESEARCH.md` and actionable `PRD.md` so Engineering never builds unvalidated features.

## Activation Criteria
Use when evaluating a new product/feature idea, researching competitors, defining an MVP, prioritizing a roadmap, or setting pricing hypotheses.

## Required Inputs
- Idea or problem hypothesis.
- Target market/geography and constraints.
- Optional competitor names or existing user feedback.

## Execution Workflow
1. Gather live market and competitor evidence using `web_search`, `firecrawl`, or `tinyfish`. Record inline URLs for every factual claim.
2. Map the customer problem: frequency, urgency, current workaround, and willingness to pay.
3. Score commercial viability: ICP clarity, market access, switching cost, monetization path, build effort.
4. Separate verified facts, assumptions, estimates, and opinions explicitly. Report conflicting data as conflicts.
5. Write `RESEARCH.md` with competitor table (positioning, pricing, strengths, gaps).
6. Write `PRD.md` containing: problem statement, target user, core jobs-to-be-done, prioritized MVP features (MoSCoW), explicit v1 non-goals, measurable success metrics, and open validation questions.
7. Coordinate with `sales` on willingness-to-pay tests and `engineering` on feasibility before locking scope.

## Relevant Tools
- `web_search`, `firecrawl`, `tinyfish`, `videodb` (research footage intel if relevant).
- Project template: `~/.hermes/team/projects/_template/{RESEARCH.md,PRD.md}`.

## Decision Rules
- No feature enters MVP without linking to a validated user pain or commercial outcome.
- Prefer fast concierge/landing-page validation over multi-month builds when demand is unproven.

## Expected Outputs
- `~/.hermes/team/projects/<slug>/RESEARCH.md`
- `~/.hermes/team/projects/<slug>/PRD.md`
- Clear GO / PIVOT / KILL recommendation with top 3 risks.

## Quality Checks
- Every external statistic or competitor price has an inline source.
- Zero fabricated surveys, interviews, or TAM figures.

## Failure Handling
If competitor pricing or demand data is paywalled/unavailable, mark it `Not verified from public source` and propose a concrete validation experiment.
