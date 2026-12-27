# Workflow C: Acquire a New Customer

**Owner:** `sales` (coordinated by `default`)
**Governing skill:** `customer-acquisition-crm`
**Database:** `~/.hermes/startup-os/sales/crm.db` (`tools/startup_crm.py`)

## End-to-End Steps
1. **Define ICP (`sales`):** Document target company profile, decision maker, pain signals, budget fit, and disqualifiers (`icp.md`).
2. **Research Prospects (`sales` + `research`):** Use `web_search`/`firecrawl` to find real businesses with verifiable public evidence URLs.
3. **Qualify Leads (`sales`):** Score 0 to 100 via `startup_crm.py qualify` (`QUALIFIED`, `NURTURE`, or `DISQUALIFIED`).
4. **Record Evidence (`sales`):** Store `evidence_url` and factual notes. Leave unverified email fields blank (never guess).
5. **Personalized Messaging (`sales`):** Write specific, low-hype outreach referencing one verifiable fact per prospect.
6. **Save Approval-Gated Sequence (`sales`):** Store multi-step drafts via `startup_crm.py save-draft` (always `PENDING_HUMAN_APPROVAL`; `--send` is hard-blocked).
7. **Generate Proposals (`sales` + `documents`):** Draft pricing/scope proposals and log with `startup_crm.py save-proposal`.
8. **Founder Review & Manual Send:** Founder reviews `PIPELINE.md` and drafts, edits if needed, and sends manually.
9. **Track Interactions (`sales`):** Log replies, meetings, and stage transitions via `log-interaction` and `set-stage`.
10. **Analyze Outcomes (`sales` + `finance`):** Review conversion rates, weighted pipeline value, and closed revenue via `summary` and `export-md`.
