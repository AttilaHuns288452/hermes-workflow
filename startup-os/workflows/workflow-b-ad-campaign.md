# Workflow B: Create an Advertising Campaign

**Owner:** `marketing` (coordinated by `default`)
**Governing skill:** `campaign-execution`

## End-to-End Steps
1. **Product Brief (`default`):** Confirm verified features, pricing, constraints, and proof points.
2. **Target Audience (`research` / `marketing`):** Map awareness level, pain language, and buying objections.
3. **Competitor Ad Analysis (`research`):** Inspect live competitor messaging and landing pages via `firecrawl`/`web_search`.
4. **Campaign Objective (`default`):** Define single primary KPI (leads, demos, signups, sales) and budget ceiling.
5. **Creative Directions (`marketing`):** Develop 3 to 5 distinct RMBC angles.
6. **Ad Copy Variants (`marketing`):** Write hook-matched copy isolating one variable per test; score each variant (RMBC 0 to 100).
7. **Static Creative Assets (`designer`):** Build ad visuals via OpenDesign/Tesseract/`image_gen`.
8. **Video Ads (`channel`):** Execute Workflow D (`produce_video_ad.py`) for `16:9`, `9:16`, and `1:1`.
9. **Landing Page CRO Variants (`designer` + `marketing`):** Message-match hero, proof, and CTA to winning ad hooks.
10. **Measurement Framework (`marketing`):** Define UTM schema, conversion events, and kill/scale thresholds.
11. **Founder Approval Gate:** Stamp all deliverables `DRAFT - REQUIRES FOUNDER APPROVAL`. Stop before posting or spending money.
12. **Analyze & Iterate (`marketing` + `finance`):** After founder runs approved tests, analyze real CPA/CTR/conversion data and log next hypotheses.
