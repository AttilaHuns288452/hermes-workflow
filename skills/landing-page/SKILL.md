---
name: landing-page
description: Use when designing or rewriting a high-converting landing page (single-offer page) for SaaS/apps/services. Covers structure, layout patterns, conversion strategies, copywriting, SEO/AEO, and common pitfalls.
---

# Landing Page (High‑Conversion) — Web Design Skill

A landing page is not a homepage.
A homepage serves multiple intents.
A landing page wins one intent: **one offer → one audience → one primary action**.

## Before you design/write

**Establish the design basis before writing a line.** A project directory can hold several conflicting design sources — a `DESIGN.md`, a live stylesheet, a mobile app-screen board, and a promo PDF — and they are different designs, not drafts of one. Each is internally consistent, so the wrong pick ships confidently and costs a full rebuild per correction. Confirm from what the user names, then prove it by sampling that artifact's own pixels and tokens; the repo's stylesheet is not evidence of the intended design when the brief points elsewhere.

Gather (ask if missing):

### 1) Page purpose
- What is the ONE primary action? (trial, demo, buy, waitlist, download)
- What’s the offer? (exactly what do they get?)
- What counts as conversion? (click, signup, purchase)

### 2) Audience + context
- Who is the ICP?
- What problem are they trying to solve?
- Top 3 objections (why they don’t convert today)
- Traffic source: ads / search / social / email
- What do visitors already know when they land?

### 3) Proof + assets
- Any proof points: logos, testimonials, numbers, case studies
- Screenshots, demo video, product GIFs
- Guarantees / refund / cancellation terms

### 4) Constraints
- Brand voice: casual vs professional
- Design direction: minimal editorial vs playful 3D vs glass UI
- Mobile priority?

---

## Core structure (what it should include)

### Above the fold (must)
1) **Headline** (outcome + audience)
2) **Subheadline** (clarifies “how” + adds specificity)
3) **Primary CTA** (clear verb + what they get)
4) **One proof signal** (logo strip / stat / short testimonial)
5) **Hero visual** (product screenshot/video) *or* a strong illustration

### Mid page (argument)
6) **Problem → solution** (1 section)
7) **Benefits** (3–5, outcome-driven)
8) **How it works** (3 steps)
9) **Social proof** (testimonials/case study)

### Bottom (objection handling)
10) **FAQ** (6–12 Q/A)
11) **Risk reversal** (trial, cancel anytime, guarantee)
12) **Final CTA** (same as top)

---

## Layout types (pick one)

### A) Classic hero + sections (most common)
Best when:
- product is understandable with a hero screenshot

### B) Long-form story (sales page)
Best when:
- you need to educate + overcome skepticism

### C) Minimal conversion page
Best when:
- high-intent traffic (email → known users)
- short offer (download, waitlist)

### D) Comparison landing page
Best when:
- search intent includes alternatives (“X vs Y”, “best for…”)—usually paired with SEO pages

---

## High‑conversion strategies (practical)

### 1) Match message to source
If traffic is from ads:
- mirror the ad headline in the hero
- use the same promise and visual tone

### 2) Make the next step obvious
- one primary CTA
- avoid multiple competing CTAs above the fold

### 3) Write benefit-first
- Features: what it does
- Benefits: what that means for them

### 4) Use specificity
- ❌ “Save time and streamline”
- ✅ “Cut your weekly reporting from 4 hours to 15 minutes”

### 5) Reduce risk
Pick at least one:
- free trial
- free plan
- no credit card
- cancel anytime
- money-back guarantee

### 6) Objection handling is a section, not a footer
- add FAQ earlier if it’s a high-friction offer
- put proof right next to the claim it supports

---

## Copywriting templates

### Headline formulas
- “{Outcome} without {pain}”
- “The {category} for {audience}”
- “Ship {result} in {time}”

### Subheadline rules
- 1–2 sentences
- clarify what it is + who it’s for

### CTA rules
- Verb + what they get
- Avoid weak CTAs: “Learn more”, “Submit”

Examples:
- “Start free trial”
- “Book a demo”
- “Get the checklist”

### Benefit bullets
Format:
- **Benefit** — proof/detail

Example:
- **Faster iteration** — generate 3 layout variants in one click.

---

## Section-by-section workflow (designer-friendly)
Work in this order:
1) Hero
2) Benefits
3) How it works
4) Proof
5) FAQ
6) Final CTA

Rule: don’t rebuild the whole page each time.
Iterate section-by-section to keep control.

---

## SEO + AEO checklist (when relevant)

### When landing pages should NOT be indexed
- ad-only campaigns
- highly time-bound offers

Use:
- `noindex` (or keep it behind a non-indexed path)

### When they SHOULD be indexed
- evergreen offers
- search intent matches the promise

Add:
- clear title + meta
- internal links from homepage/feature pages
- FAQ in plain Q/A for AEO

Optional:
- FAQ schema (if appropriate)

---

## Common pitfalls
- Too many CTAs above the fold
- Vague value prop (“streamline”, “optimize”)
- Big feature list with no outcomes
- Proof hidden at the bottom
- Mobile layout breaks readability
- No clear next step
- **Promotional CTAs in sub-sections** — cross-utility CTAs (shadows, animations, components) belong on the first-view landing page, not buried inside component template tabs.
- **Dead-end CTAs behind a login** — when every path on the page ultimately requires sign-in, buttons promising actions ("Book a visit", "Patient portal") that only bounce to the sign-in card read as broken, not gated. Collapse to ONE honest CTA (e.g. "Sign in to book") pointing at the auth card; action-verb CTAs belong to post-login surfaces.
- **Desktop-only hero** — an H1/hero band wrapped in `hidden md:block` (or a desktop-only style) leaves the mobile page headless while desktop looks complete. Mobile-first means the hero AND its CTA must render at ~390px; verify with a mobile screenshot before calling the page done.
- **Sticky nav covers every anchor target** — the nav links jump but the heading lands underneath the bar. One rule fixes all of them: `section[id], main[id]{scroll-margin-top:84px}` (nav height + room). Verify numerically (heading `top` vs nav `bottom`), never by eye.
- **Nav and footer links are the smallest tap targets on the page** — they inherit a ~20px line box. Give them `display:inline-flex; align-items:center; min-height:44px` or a mobile audit fails on the most-tapped controls.
- **Entrance animations hide content from a full-page capture** — sections held at `opacity:0` until they intersect the viewport read as blank bands. Release the reveals before capturing, and never conclude an element is missing without reading its computed opacity and its position against the viewport height.
- **A handful of real defects hides behind "the product render looks fine"** — for inline-SVG product visuals, verify the actual geometry against the object's real anatomy, and check that gradients are applied to `fill` on a non-degenerate shape rather than as a `stroke` on a perfectly vertical/horizontal line (a zero-width bbox paints nothing).
- **An invented number beside a real photo destroys credibility faster than no number.** A spec readout (`82 cm tall`) sitting next to a caption that says "tabletop" contradicts itself, and a buyer only has to grep the source to catch it. Every dimension, price, percentage and compatibility claim must trace to the supplied source — grep the PDF/deck for it first, and if the source is silent, remove the figure rather than estimating. Absence statements are clutter too: if a cost or feature does not exist, delete its rows rather than adding "there is no X".
- **Never fabricate the three things buyers look for.** Price, proof (testimonials, measured results, deployments) and compatibility specifics each need a fact only the owner has. Inventing one is a one-line credibility loss that no amount of design recovers. Ship the section that would HOLD the fact, state the honest model without a figure ("one-time cost, quoted per installation"), and surface the missing input to the owner as the blocker.
- **A CTA must name what actually happens next.** "Check your risk" that lands on a sales form, and "Get the app" with no store link, both read as bait-and-switch at the highest-trust moment on the page. If the destination is a form, say so ("Get a quotation"); if the deliverable does not exist yet, do not promise it. Collapse competing CTAs to ONE filled primary, and demote the nav CTA and the hero's secondary to outlines/text links — two equal-weight buttons split the decision.
- **Selling an inquiry, not a checkout.** When there is no verified price, stock, or payment path, the honest funnel ends in a quotation request — say so on the button and state the terms plainly once ("built to order; price and delivery confirmed in writing"). A fake Buy button is worse than no button.
- **Answer the comparison the buyer is already making.** A challenger product must name the cheap alternative and say where it differs ("a dehumidifier dries when you switch it on; this one decides when to dry"). Omitting it does not avoid the comparison, it just leaves the buyer to resolve it alone — and usually against you.
- **Repeat the differentiator, never the disclaimer.** State the business model (one-time, no subscription) once per page. The same reassurance in the hero, a pill, the offer card, and the footer reads as anxiety and cheapens the offer; keep the one placement nearest the price.
- **Feature rows need a customer outcome in the heading, not a noun.** "Every number the risk engine needs" describes the engineering; "See which days caused the problem" describes the buyer's reason to care. Same content, different conversion rate.

---

## Output format (when generating a landing page)
Return:
1) **Page outline** (sections + order)
2) **Hero copy** (headline, subheadline, CTA, proof line)
3) **Benefits section** (3–5 bullets)
4) **How it works** (3 steps)
5) **FAQ** (6–12 Q/A)
6) **SEO/AEO** (indexing recommendation + title/meta if indexed)
7) **Layout recommendation** (A/B/C/D + why)

---

## Quick questions (if user says “make a landing page”)
- What’s the ONE primary CTA?
- Who is the ICP and what’s the main pain?
- Any proof (numbers/testimonials/logos)?
- What’s the offer and risk reversal?
- Where is traffic coming from?

## Motion (when the page must feel premium)

A promotional page that has to "make people curious" needs a motion SYSTEM, not
scattered effects: one table of durations/easings, every animation doing a named
job (orient, reveal, confirm, focus), and deliberate still bands so the visitor
can actually read. Follow `references/motion-system.md` for the token spec, the
pattern set that earns its place, the viewport-entry binding rule, the
`prefers-reduced-motion` end-state requirement, and the before/after probes that
prove a transition runs rather than merely existing in the CSS.

## Psychology review (after building)
Once the page is written, load the `ux-psychology` skill and run it as a review layer: pull the 3-5 principles for a landing page (first impressions, anchoring, social proof, information scent), apply them to the actual markup and copy, and check the anti-pattern list.

## Single-file HTML artifacts
When the deliverable is one self-contained `.html` file (no build step, no network
deps) — the fastest way to show a design — follow
`references/single-file-html-artifact.md`: token setup, the product-render
approach, the concrete verification probes (opacity, overflow, anchor offset, tap
targets, reduced motion, tag-tree parse), and the SVG/geometry pitfalls that make
a render look broken when it is only mis-specified.
