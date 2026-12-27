# Workflow A: Build a Software Startup

**Owner:** `default` (AI Chief of Staff)
**Governing skill:** `startup-orchestrator`
**Project folder:** `~/.hermes/team/projects/<slug>/`

## End-to-End Steps
1. **Frame Objective (`default`):** Copy `~/.hermes/team/projects/_template/` to `<slug>/`, write `BRIEF.md`, register via `startup_ops.py upsert-project`.
2. **Market & Problem Research (`research`):** Run `product-validation-prd`; collect cited market/competitor facts into `RESEARCH.md`.
3. **Problem Validation (`research` + `sales`):** Evaluate frequency, urgency, willingness to pay, and switching cost.
4. **Commercial Viability Gate (`default` + `finance`):** GO / PIVOT / KILL decision logged via `startup_ops.py log-decision`.
5. **Positioning Draft (`marketing`):** Initial segment and positioning in `MARKET.md`.
6. **PRD Creation (`research`):** Write prioritized MVP scope, explicit non-goals, and metrics in `PRD.md`.
7. **Product Design (`designer`):** User flows, design tokens, and interactive HTML prototype in `DESIGN.md`.
8. **MVP Implementation (`engineering`):** Inspect via CodeGraph first, write `ARCHITECTURE.md`, build MVP + tests.
9. **Functional & Visual QA (`qa`):** Run unit/E2E tests + `qa_screenshot.py` (desktop 1440x900, mobile 390x844), record in `TESTPLAN.md`.
10. **Deploy Gate (FOUNDER APPROVAL):** Present verified diff, tests, and deploy plan. Deploy only after explicit approval.
11. **Launch Materials (`marketing` + `documents`):** Write launch copy, FAQ, and onboarding docs (`CAMPAIGN.md`).
12. **Video & Creative (`channel` + `designer`):** Run Workflow D (`produce_video_ad.py`) to render launch ads.
13. **Prospecting (`sales`):** Run Workflow C (`startup_crm.py`) to build qualified ICP lead list and draft outreach (`PENDING_HUMAN_APPROVAL`).
14. **Onboarding & Ops (`documents` + `default`):** Prepare SOPs and checklist.
15. **Measure & Iterate (`default` + `finance`):** Log KPIs/revenue/expenses in `ops.db`; run `startup_ops.py weekly-digest`.

## Exit Criteria
Every department deliverable exists on disk, `qa` verdict is PASS, all external actions stopped cleanly at founder approval gates, and `ops.db` reflects current status.
