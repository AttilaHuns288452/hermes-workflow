# Variant comparison audit (v1 vs a contributor's rebuild)

Use when another tool, agent, or designer produces a second version of the same site (a `/v2` route, a branch, a zipped folder) and the user asks "which is better" or wants a review before any edits. This is a READ-ONLY audit: edit neither version, measure both, report a verdict.

## 0. Establish what changed, and whether v1 survived

- `git fetch --all --prune`; `git log --oneline -8 origin/master`; `git diff --stat <last-good-sha> origin/master`; for each new commit `git show --stat <sha>`.
- **A contributor who worked from a stale snapshot pushes commits that ADD their version and silently REVERT yours.** The history still contains your commits, so `git log` looks fine; the tree does not. Diff-stat tells: deletions in files you shipped (copy tone, nav label, spec block, opaque header CSS, gate scripts rolled back, deleted probe scripts re-added, QA-LOG/scorecard sections removed), plus new dead files (a video component still present but no longer imported by its section, an orphan gate script).
- Prove the live regression with markers, not with history: fetch `/` HTML, pull the referenced `index-*.js` and CSS, `grep -oF` counts for your round's literals and `data-*` hooks (expected 1+, got 0) and sha256-compare the CSS to your last build.
- Recovery direction: replay the contributor's NEW files/route commits on top of the last good master (`git cherry-pick`, or rebase their directory), never merge their snapshot over yours. Report this as collateral damage, separate from the design verdict.

## 1. One Playwright capture over both versions

New context per (URL × viewport), viewports 1440x900 and 390x844 (`isMobile` + `hasTouch` for 390). Per page collect:

- title, meta description, canonical, robots meta, `h1` list, `h2` list, `h3` count, `section[id]` list.
- `document.documentElement.scrollHeight` (page length) and horizontal overflow `scrollWidth - innerWidth`.
- element counts: img, video, canvas, iframe, button, a[href], input+select+textarea, label, `[aria-label]`, svg.
- runtime design-floor counts: elements with text whose computed `fontSize < 12px` (count + samples); buttons in the interactive sections with `getBoundingClientRect()` height or width `< 44px` (count + samples).
- weight from `performance.getEntriesByType('resource')`: bytes grouped by type (img / script / css / media / font / total), request count, top 8 by `transferSize`. Note eager model + decoder fetches (`*.glb` + `meshopt_decoder*.js`), and note lazy images that fetched anyway thanks to the browser's lazy threshold.
- console errors, warnings (e.g. `THREE.Clock ... deprecated`), and `requestfailed`. Zero on v1 vs warnings on v2 is a finding.
- screenshots: fold at both widths; full-page only if the page is short enough to analyse; for the new version, element screenshot per section id with `animations: 'disabled'` (handle the sticky-header artifact below).

## 2. axe with the repo's axe-core

`page.addScriptTag({ content: readFileSync('node_modules/axe-core/axe.min.js', 'utf8') })` after a slow scroll-through (reveals fire), then:

```js
axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice'] } })
```

Print id, impact, node count, 2 sample targets plus the failure summary. On a rebuilt page expect some of: `color-contrast` (many nodes, e.g. #577393 on dark = 2.43:1), `target-size` (6x6 dots), `nested-interactive`, `scrollable-region-focusable`. Compare with v1's own gate result (often 0).

## 3. Interaction probes (read-only)

- React-controlled range inputs ignore `el.value = x` + dispatch. Focus the input, press `ArrowRight` N times, wait, then read text from the section. Do not judge response from the first 180 chars (static intro copy hides the change): read the node that actually changes (score, band, narrative).
- Chapter buttons: click one, read `video.currentTime` to prove seek works.
- Canvas count before scroll vs after scrolling to the explorer: `2` means the hero canvas stays mounted while a second context spins up (duplicate WebGL contexts, duplicate code).
- Mobile menu: open, dump links, header height, overflow.

## 4. Vision pitfalls specific to this audit

- **Element screenshots of sections include `position: sticky/fixed` headers at their current viewport position**, so vision reports "navbar slices the headline / covers the phone / hides pins". That is a capture artifact. Verify the real anchor behaviour instead (`scroll-margin-top` equals header height) and, if you need visual proof, take a viewport screenshot scrolled to the section.
- **"Huge empty tail" claims**: measure `section.offsetHeight` and content bottom from ABSOLUTE coordinates (`rect.bottom + scrollY`). Do not call `window.scrollTo(0,0)` right before measuring on a page with `scroll-behavior: smooth` (the page is still scrolling and numbers go nonsense). Only flag a tail above ~150px.
- Tiny-text observations from vision match the runtime `<12px` count; quote the count.
- Qualitative reads to keep (verify strings in source): AI-generated room/context photos (melted fixtures/objects, uniform warm grade, no product in frame, photo contradicts its own card title), an app mockup with a large blank screen area, a "Scan mobile QR" label with no QR, a fresh form missing a privacy/consent note, and internal citations in customer copy ("Priced from the feasibility study, Section 3.4").

## 5. Video and chapter truth

To check whether a video contains specific callouts, or whether chapter labels match the footage, extract frames at the EXACT chapter timestamps (`ffmpeg -ss <t> -i file -frames:v 1`), tile them (`hstack`/`vstack`), read the grid, and state per quadrant. A 1 fps contact sheet misses small on-screen callouts (it missed `EXPLODED – 12 MODULES` at 0:06 and `1L REMOVABLE RESERVOIR` at 0:10). Never claim a callout is absent from a contact sheet alone, and if a later exact capture contradicts an earlier note (yours or another agent's), say so plainly in the report.

## 6. Content, claims and release-readiness checks on the new variant

- Thresholds: if the direction doc says a numeric threshold is not public until owner approval, flag published band ranges (0–49 / 50–74 / 75–100), switch points ("65% switch"), and chart thresholds ("Watch 50", "Act 75").
- Internal citations or methodology references in customer-facing copy.
- SEO/IA: single page with anchor nav drops routed pages; preview title; indexable `/v2` (no noindex) absent from the sitemap.
- Form: visible labels? privacy/consent note? defaulted role select, placeholder using the company's real phone number, required rules.
- Duplication: new scene/viewer files duplicating existing ones (line counts), isolated CSS token block scoped under a wrapper class (good, no leak), re-used shared content module + mockup components (good, note it as a strength).

## 7. Report shape

- Bottom line first: which is better as a PRODUCTION site vs as a DESIGN CONCEPT; say clearly when the new version cannot replace the current one as-is because it fails standards the current site already gates.
- Head-to-head table of measured signals for both (routes, page length, first-load bytes, script bytes, canvases, console warnings, axe, <12px text, <44px targets, headings, SEO).
- New version strengths with evidence, then weaknesses by severity (blocking / serious).
- Collateral regression on the existing site as its own section.
- Recommendation: usually keep the current site as base and port the variant's best features in a named order, or list the blocking fixes if adopting wholesale.
- State what was NOT edited and where the evidence files live (`report.json`, axe output, screenshots in scratch).
