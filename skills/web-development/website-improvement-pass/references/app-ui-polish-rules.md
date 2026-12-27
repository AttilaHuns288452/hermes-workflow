# App UI polish rules (functional prototypes / panel-compliance passes)

Use this set when the deliverable is a FUNCTIONAL web app or prototype (React/Tailwind or similar, interactive flows, committed QA gates) receiving a polish / modernize / panel-compliance pass. The Figma-import rules in `static-figma-build.md` (no animation, no transitions) do NOT apply here — this class has a deliberate, restrained animation policy.

Panel meaning of "simple" = **easy to understand and navigate**, not visually plain. Target: modern, polished, professional, mobile-first, clean, restrained, intuitive, visually hierarchical. Avoid: excessive gradients/glassmorphism, giant decorative elements, too many buttons, redundant nav, excessive animation, visual noise, dashboard-widget stuffing.

## Design rules

- **Solid chrome beats glass.** Header/bottom-nav = `bg-white` + border + subtle shadow. Reserve `backdrop-blur` for truly floating overlays. A full-page primary-color background becomes a neutral surface (`bg-gray-50`) + white cards + primary accents.
- **Restrained active states.** Nav active = color + font-weight + `aria-current`, with ~150ms transitions. No colored capsules, dots, or icon plates — vision QA reads them as noise. Icon "chips" lose their decorative backgrounds; role pills go subtle-tint instead of solid.
- **One primary action per screen.** Two stacked primaries = pick one, demote the other. Filter is the primary control of its screen; secondary actions become ghost/text buttons.
- **Money honesty.** Never hardcode a fee/price as authoritative — load it from settings with loading ("…") and unavailable ("—") states. Payment summary shows the trio: estimated total / fee due now / amount due later, plus what happens at the clinic.
- **Honest empty states, factual rows.** "No active treatment plan" beats fabricated data. List rows show only fields the data model actually has (name / price / duration); never invent descriptions. Preserve required disclosures (e.g. demo-data notices) — restyle, don't remove.
- **Empty and zero states are DESIGNED, not left bare.** A data-management page that legitimately has no rows must still communicate what the resource is FOR and look intentional: a hero/intro that explains the resource's purpose and its relationship to the real data source ("labels group the live catalog; add one only when you need a curated collection" — not "No data yet" begging for input), live summary counts drawn from REAL related data beside the empty list, and an empty-state card with an icon, one explanatory line, and a next-action button. Zero-valued analytics need a deliberate "no data recorded yet" panel instead of an empty/zero chart (an unguarded `Math.max(...[])` over an empty dataset yields -Infinity width math), and zero-state stat cards must not wear directional trend styling (green/red arrows imply a measured change). Admin pages judged from screenshots get this treatment first — this user reads an unfinished empty page as a bug.
- **Dev/QA affordances that ARE the prototype's feature** (a role-switcher standing in for login) get restyled, not deleted: a subtle "Demo" pill, layered BELOW modal z so overlays cover it.
- **Animation policy:** purposeful only (nav active state, card hover/press, modal/sheet entrance AND exit, expand/collapse + chevron rotation, selection feedback, one restrained success moment). 150–300ms; transform/opacity/shadow only; `prefers-reduced-motion` honored. **Page entrances animate opacity only** (see pitfall below).

## Verification battery (run before the commit)

1. Build clean (bundler build, no warnings that matter).
2. Committed QA gates + a route crawl: every route × role renders a real page (not a placeholder).
3. Responsive sweep: N viewports × routes with programmatic zero-horizontal-overflow assertion.
4. Vision QA on rendered screenshots (mobile + desktop) for hierarchy/polish — but **adjudicate every vision claim with a DOM/measurement probe before acting** (vision misreads scrims, mid-animation states, and floating controls).
5. Ship screenshots to `~/Downloads/<project>-<pass>/` per the deliverable convention.

Report shape: changes made (grouped by area) · files changed · QA results with real tool output · remaining limitations (genuine only) · short honest assessment (including self-corrections).

## Answering a pasted external review

A third-party assessment (product/UX/SEO batch) is a claims list, not a bug list. Triage every finding against the repo and the live deploy before touching code: the same round can mix one real defect, two false positives, items already shipped in an earlier round, and owner-decision scope.

- **Blank-media claims are usually capture failures.** A review that says the hero image or QR code is blank has not decoded pixels. Rebut with: `curl -sI` status, content-type and byte length; in-browser `img.complete`, `naturalWidth`, `getBoundingClientRect` size, computed opacity/visibility/display; and for a QR SVG drawn to canvas, scan a pixel grid for dark modules and check 0 dark pixels on the right and bottom edges (no clipped modules). Then add that decoded-media check to the browser gate at desktop and mobile widths so the next reviewer gets the number: assert `complete && naturalWidth > 0`, box > ~20px, opacity 1, visible, for hero, inline images, QR and a lazy team photo (scroll lazy ones into view first).
- **A reviewer that contradicts itself across passes** ("all images load cleanly" then "hero and QR blank") is describing its own network or capture environment, not the site. Never change healthy assets or layout because of it; record the contradiction in the disposition.
- **A genuine fallback-copy fix cascades into string-coupled gates.** See the stale-assertion rule below: grep the gate scripts for the old copy and the old `alt*=` selectors in the same change; prefer a durable `data-*` hook (`img[data-print-still]`) over matching alt text; report the first-run failure count and the final green.
- **Declined items get a reason and stay owner calls**, not silence: name what is already present (measured), what is deferred (information architecture, pricing/claims, mockup-only drawers), and do not build "Redesign notes" artifacts or invented metrics to satisfy a review.
- **Disposition shape:** verdict first; Fixed (commit) · Rebutted (numbers) · Already present before the assessment · Declined/deferred (one-line reason); verification table local vs live; rollback commit; open items from earlier rounds.
- **Sort each finding into one of four buckets before touching code: measured defect, non-defect, owner direction, owner data.** Owner direction = what the docs/artboards pin (CTA strategy, nav label and QR behavior, section rhythm, copy tone and contracted phrasing, approved-artboard pills/captions such as "Sample reading" or a photo caption): leave it and ask, do not strip it because an auditor calls it clutter. Owner data = facts the repo never held (room coverage m², extraction mL/day, watts, dB, Wi-Fi band, adapter, warranty, shipping, response SLA) and contact identity (which email, local phone format, published hours): inventing them is fabrication, so list them as data/identity questions in the reply. A real defect is still fixed in the same round regardless of how many other items are non-defects.
- **Re-measure the quoted count before accepting a repetition claim.** "Repeated 5x on screen" measured as 2 exact hits plus 4 differently-worded inclusions is a wording trim, not the claimed slur; a "250-300px dead zone" measured as `gapBetweenSections: 0` with a uniform 108px padding on each side is the section rhythm, not a hole. Rebut with the numbers, record the real size of the gap, and queue cosmetics behind anything that changes what a buyer sees first.
- **A native control the site already styles is not "unstyled".** Check the element's `className` for the project's field class (`input` or equivalent) before styling it; the OS popup rendering is the browser's, not a CSS gap.

## Pitfalls

- **Page-entrance `animation … both` on a route/page root freezes a containing block for every `fixed` overlay** (sheet footer unreachable, clicks land on the nav behind). Opacity-only page entrances, or fill `backwards`. Diagnosis recipe in `webapp-release-qa` pitfalls.
- **`flex-1 overflow-y-auto` sheet bodies need `min-h-0`** (container `overflow-hidden`) or the pinned footer is clipped below max-height.
- **Fuzzy patching structural JSX silently eats adjacent tags.** Build immediately after each structural patch batch; if the build error moves after each fix, stop patching and rewrite the file (`safe-file-patching`).
- **A committed QA gate that flips red after your change is the spec** unless the user directed that behavior change — restore or ask, never weaken the assert to bless it.
- **grep alternation through the terminal tool needs `grep -E 'a|b'`** — `\|` gets mangled by the shell layer and silently returns nothing.
- **`pkill -f <script>` also matches the shell whose command line contains that script name**, so the kill can take out its own session (exit -15, no output). Use a bracket trick (`pkill -f '[q]a_debug'`) or kill by the exact PID from `pgrep`; and remember foreground commands reject `&`, so long gate runs go through a background terminal call, not a trailing `&`.
- **Grep the served JS only for literal copy; assert class names and icons on the rendered DOM.** Tailwind arbitrary classes and icon libraries compose class strings at runtime (`lucide-<name>` comes from a component map), so a correctly rendered new icon greps `0` in the bundle. Check `document.querySelectorAll('svg.lucide-<name>')` or computed styles in the browser; keep bundle grep for authored literals such as a new sentence.
- **Run one browser suite per shell call.** Two Playwright/Chromium runs launched in the same `execute_code` call contend and one dies with `page.goto: Timeout 30000ms`, which reads exactly like a real site failure and sends you debugging working code. Re-run it alone before diagnosing: a navigation timeout that disappears on a solo run was contention, not a bug. The same applies to a suite run while a build rewrites the served bundle underneath it.
- **A responsive/clipping probe must wait for webfonts before it measures.** With the fallback face still active a word can be ~4px wider than its box and reports as `CLIPPED`; once the real font lands the same word fits. Probe the same page at 500ms and at 3s and watch the failure evaporate — that is a measurement race, not a layout bug, so fix the probe instead of the CSS. Guard it with a bounded wait (`Promise.race([document.fonts.ready, new Promise(r => setTimeout(r, 3000))])`): bare `await document.fonts.ready` never settles when a font request has been aborted and hangs the whole suite. Symptom to recognise: a single short word (`Temperature`) in an unrelated component flags as clipped, its `scrollWidth` exceeds `clientWidth` by only a few px, and a manual re-probe 2s later reports zero.
- **Isolate a reported overflow per route before believing it.** A sweep that reports `OVERFLOW @320: +2px` while a direct probe of that route shows `scrollWidth === innerWidth` is reporting cross-route state from one shared browser instance (or a mid-animation snapshot). Re-run the single route in a fresh page; if the number vanishes it was never in the layout.
- Keep the audit/QA battery discipline (evidence-only results, gate semantics, adversarial passes) in `webapp-release-qa`; this file covers the polish-pass design and verification loop only.

## Interactive reveals: keep controls geometrically stable

A scroll-reveal that translates an ancestor of buttons is a real click-swallowing bug, not a cosmetic detail.

- **Cause:** the reveal flips `pointer-events: auto` when it starts moving, not when it stops. A pointer pressed mid-travel starts on row A, the row shifts under it, the release lands on row B, and the browser dispatches the synthetic `click` to the nearest common ancestor (the shared `<ul>`/container). The row handler never runs and the panel does not update. It reproduces only with a held press across the travel window; instant synthetic clicks pass.
- **Fix at the source:** interactive reveals animate **opacity only, no transform** — `.reveal:has(button, a, input, select, textarea, summary) { transform: none; pointer-events: auto; }`. Passive prose keeps the translate. The same applies inside staggered sequences: `.seq > :has(button, a, …) { transform: none; }`.
- **Verify with a real held pointer, not a DOM click.** `await page.mouse.move(x, y); await page.mouse.down(); await page.waitForTimeout(160); await page.mouse.up();` then assert the panel changed. A press→hold→release 160ms is enough to straddle a ~460ms reveal start.
- **Never fix this by changing the test.** Replacing a failing real click with `el.click()` makes the suite green while the user-facing first click stays broken — a DOM click bypasses hit-testing entirely and can never see the bug. If a test starts failing after adding motion, the motion is wrong.

## Section grouping: separate bands, then separate rows

Two distinct failures, both read by the user as "it all looks like one block":

- **Adjacent sections with the same computed background merge visually.** Probe it per route: collect `main section[id]` in DOM order with `getComputedStyle(s).backgroundColor` and assert no adjacent pair is equal. A pure-white section following another pure-white section fuses into one ~1500px slab no matter how much padding sits between them. Fix by moving one to the pale band, not by adding a divider.
- **A long single-band section of repeated rows needs internal grouping.** Four rows on one background with only 1px rules read as one wall of text. Give alternating rows a full-width tint that escapes the content column:
  ```css
  .rows > :nth-of-type(even) {
    background: #f4f8fd;
    box-shadow: 0 0 0 100vmax #f4f8fd;
    clip-path: inset(0 -100vmax);
  }
  ```
  A `color-mix()` tint mixed into an already-pale paper colour is invisible at screenshot scale — use a definite hex.
- **Verify the selector against the real DOM before trusting it.** Rows are usually wrapped one-per-`<Reveal>`, so `.row:nth-child(even)` matches nothing and `#section > section` may miss a `.fx-groups`-style intermediate. Read the actual parent chain (`row.parentElement`, then `parentElement.children`) and write the selector from that, then assert the computed backgrounds differ per row.

## Removing decorative labels ("AI slop")

The signal is a label that restates information already adjacent to it. It is not about colour or layout.

- **Delete labels that carry no new information:** figure numbers on a single unstyled photo (`Fig. 01`), a section title that just names the grid (`System capability index`), a highlight tag that repeats the first card's heading (`Core engine`), a kicker that restates the headline, a stage name printed inside the panel controlled by the stage tab directly above it, a brand line repeated from the header inside a status card, and status pills that duplicate the line beneath them (`NO SUBSCRIPTION` above "One payment. No subscription.").
- **Rename rather than delete when the label is doing real work but vaguely:** `Current band` → `Where this reading sits`, `Why it matters` → `What changes`.
- **How to find them:** query rendered `main` for leaf elements whose class contains `uppercase`, `rounded-full`, or a ≤11px text size, then read each one and ask whether deleting it loses information. Enumerate the survivors and judge them as text; a screenshot alone will not show the duplication reliably.
- **Keep disclaimers.** `Sample data`, `illustrative readings`, and price/quotation conditions are load-bearing honesty, not decoration — restyle them, never delete them.

## Mobile header: one row or it reads as broken

Logo + menu toggle + primary CTA is the failure point. When their combined width plus gaps exceeds the content width, `flex-wrap` pushes the CTA onto a second row and the header jumps from ~69px to ~117px with an awkward gap under the menu icon.

- Fix with a **shorter CTA label on phones** (`Get a quote` on small screens, the full label from `lg:`) plus tighter logo/gap sizes stepped with `min-[380px]:` and `sm:`.
- A 1px overflow still wraps — if the row breaks at 320px only, reduce the logo size or the gap by a step rather than assuming a larger breakpoint will catch it.
- Verify numerically at every width: the CTA's `getBoundingClientRect().y` must equal the logo's, and the header height must stay constant. Symbols/broken layout are a symptom of the wrap, not a separate bug.

## Reordering a mobile hero with CSS `order`: visual order is not reading order

Moving a block above another with CSS `order` (flex/grid) changes only where sighted users see it. DOM order stays put, so a screen reader still reads the later block first and `Tab` follows DOM order. When the visual has no focusable children and both blocks' CTAs keep their sequence the tab order still agrees, but the spec list and its link are read before the product image. Either restructure the DOM (`copy-A -> visual -> copy-B`) and place columns with explicit `lg:` grid start/row, or keep the reorder and state the mismatch in the QA record as an accepted trade-off.

- **Probe the first screen, not the whole page.** Measure the visual's frame top against the viewport at 320x700 and 390x844 (811 -> 588 and 737 -> 562 in one pass, frame visible at both). A 320x568-class screen still shows no product above the fold; report that class as a known limit instead of shrinking type or CTAs.
- **A caption that overlays the visual at desktop turns into a clipped chip on phones** when the visual moves into a narrow column. Make the caption static and fully visible under the photo below the overlay breakpoint (640px up keeps the absolute chip), and gate it: caption has height, sits inside the viewport, does not intersect the readout beneath.
- **One-column spec lists below `xl:`** when moving the hero: a 3-column bullet row in a 344px card wraps to one word per line; stack until the card is wide enough for three.

## WebGL stages: fix every instance, and fall back to a real image

- **One page can host several `DeviceViewer`/canvas stages.** Grep the whole tree for the stage wrapper (`radial-gradient`, `DeviceViewer`, `data-device-canvas`) before declaring a background change complete — fixing the hero and missing a placement section further down leaves the old tone on the page.
- Hero/explore/placement stages should share ONE gradient string; assert it by reading `backgroundImage` from each mounted canvas's nearest painted ancestor and comparing the set.
- **A stage is only mounted when scrolled into view**, so a DOM sweep at page top returns one canvas, not three. Scroll each section into view before probing.
- **The no-WebGL path must show the product.** When the context probe returns null, the old fallback drew a grey silhouette and a sentence, which reads as a broken hero. Reuse the still image already reserved for print (`data-print-still`) and reveal it on failure, then keep the explanation to one short line beneath it.
- **Word the fallback as a still product view, never as an error.** A fallback that reads "Interactive 3D is unavailable here" / "3D failed" at the top of a polished product section is a visible defect to any headless reviewer. Use neutral subject copy ("MoldGuard product photo · component list", "Pick one from the list below to see what each part does.", alt "shown as a still product photo") and assert the instruction paragraph matches no `/unavailable|failed|not supported/i` tone. Scope that tone regex to the instruction paragraph element, not the whole section `innerText`, so a legitimate body sentence cannot false-fail it.
- **Gate the fallback on the painted still, not just its existence.** Assert the `img[data-print-still]` is `complete`, `naturalWidth > 0`, has a real box (> ~40px), computed opacity not `0`, visibility not `hidden`, and `pointer-events: none`. Select it via the `data-print-still` attribute, never `img[alt*="still"]` — alt text is user-facing copy and changes with rewording.
- **A Playwright `locator.screenshot()` of a section paints the sticky header into the clip.** The frosted header at the capture scroll offset appears across headings and text, which vision reports as an overlap bug. Judge header/layout from page-level checks (header alignment geometry, route sweep, a full-page shot), not from an element clip that includes the fixed header.
- **Never create the WebGL context synchronously during first render.** A capability probe (`canvas.getContext('webgl2')`) inside the first render runs before the hero image request and blocks first paint: measured 370-449 ms cold long task (327-412 ms inside the probe), hero image starting at 428-519 ms, LCP 888-992 ms at 1440. Move the probe into an idle mount callback so the first commit paints first, and preload the hero image with `<link rel="preload" as="image">` on the home route only: long task dropped to 52-63 ms, hero request to 10-14 ms, LCP to 776-792 ms at 1440 (520-572 ms at 390). Check long-task entries before blaming React for a residual LCP: on a headless SwiftShader box the rest is raster, and those timings say nothing about a real GPU. Verify with `PerformanceObserver` longtask + LCP + resource entries.
- **Probe the no-WebGL path by force-nulling `getContext`, not by disabling the GPU.** `page.addInitScript` overriding `HTMLCanvasElement.prototype.getContext` to return null for `webgl`/`webgl2` (record the call timestamps), plus a `layout-shift` `PerformanceObserver`. Assert the loading text (`Preparing the 3D view`) never appears, `img[data-print-still]` is complete with `naturalWidth > 0`, visible and has a real box, and CLS stays 0, at both 1440 and 390. A throwaway scratch probe is fine; quote its numbers in the record.

## An interaction that changes off-screen content must bring it into view

On a phone the interactive stage and its parts list cannot be side by side: the stage is one block, the list is stacked **below** it (measured ~230px apart, with the stage 490px tall). Tapping a part then zooms a model that is already scrolled off the top of the screen — the highlight happens exactly where the user cannot see it. The state logic is correct; the viewport is not.

- **Scroll the changed element into view, gated on the layout mode that has the problem.** In the pick handler: return early when `window.innerWidth >= 1024` (desktop shows both, so scrolling there would yank the page for no reason), and skip the scroll when the stage is already fully visible (`rect.top >= 8 && rect.bottom <= innerHeight - 8`). Use `scrollIntoView({ block: 'center' })`, and `behavior: prefersReducedMotion() ? 'auto' : 'smooth'`.
- Apply it in **every** handler that mutates the selection — the click handler *and* the tour prev/next stepper — not just the one the user reported.
- Verify both halves: on a 390px viewport, tap a list item and assert the canvas rect is fully inside the viewport afterwards; on 1440px, tap and assert `scrollY` is unchanged. Asserting only the mobile half lets a regression that scrolls desktop pass.

## Flicker on a WebGL stage: read engine state, not pixels

A "the 3D models flicker wildly" report is easy to misdiagnose because every pixel metric is confounded. The method that actually found it:

1. **Prove the metric before trusting it.** An oscillation metric (a pixel differing from both its neighbours across a frame burst) read ~2.5% with autorotate on and **exactly 0.0000%** with reduced-motion. That is not a measure of instability — it is a measure of the camera moving. Freezing the spin by holding a pointer down *raised* the number, which falsified the metric outright. Do not tune a fix against a metric that cannot separate legitimate motion from a defect.
2. **Expose the live scene graph and read material flags directly.** Attach the mesh list during load (`window.__mgMeshes = list`), then count across every material: total, `transparent`, `depthWrite === false`, `opacity !== 1`. Numbers that read `IDLE 0 transparent` / `SELECTED 270 of 278` / `DESELECTED 0` tell you far more than any screenshot. The r3f store is not reachable from outside the canvas element — a debug hook on load is the reliable route; remove it before committing.
3. **Check for the lerp-never-settles bug (see below) before blaming geometry.**

**Techniques that were tried and made this worst-case no better — do not reach for them first:** `polygonOffset` on bounding-box-coincident meshes (2.4% → 3.7%, worse), `logarithmicDepthBuffer` (worse), tightening `near`/`far` from 0.02/20 to 0.25/6 (marginally better, not worth the clipping risk). Coplanar duplicates in an imported glTF are real (33 bbox groups sharing all six extents, 68 of 278 meshes coincident) but biasing them at runtime does not fix the artefact.

**Also check compositor promotion.** A permanently-applied `will-change: opacity, transform` on a `.reveal` wrapper is permanent layer promotion for the lifetime of the page, and a WebGL canvas inside a promoted layer repaints badly while it animates. Apply `will-change` only to the pre-reveal state (`.reveal:not(.is-in) { will-change: … }`), never to the settled state.

**Be honest about the environment.** Headless Chromium on a GPU-less box reports `SwiftShader` as its renderer, so frame-rate measurements there (4–6fps) say nothing about the user's machine. Check `WEBGL_debug_renderer_info`'s `UNMASKED_RENDERER_WEBGL` before quoting any fps number or concluding a perf regression.

## A lerp toward a target never equals it — never gate a restore on equality

`value += (want - value) * k` approaches `want` asymptotically and **never arrives**. Any sibling condition that tests for arrival — `Math.abs(value - base) < 0.001`, `value === want` — stays false forever, so the state that was supposed to be restored after the animation never is.

- Symptom shape: a per-frame material/state loop that fades opacity toward a target and then decides `restored = |opacity − base| < ε` to put the material back into the opaque pass. The epsilon never trips, so every material is pinned `transparent = true, depthWrite = false` for the life of the page, and hundreds of depth-sorted translucent meshes re-sort as the camera moves.
- **Fix: snap when the approach is visually finished, then compare exactly.**
  ```ts
  mat.opacity += (want - mat.opacity) * k
  if (Math.abs(want - mat.opacity) < 0.004) mat.opacity = want
  const restored = !picked && mat.opacity === baseOpacity
  ```
  Keep the easing for the visible travel and let the final frame land exactly on the target, so downstream equality checks mean what they read.
- Apply the same rule to any lerp that gates state: camera focus, scroll progress, spring settle. Compare against the **target** (which you know), not against a stale base, and snap before the branch.
- Verify by reading the flags, not the picture: after selecting then genuinely deselecting (click empty canvas — clicking the same item twice *re-selects* and will look like a permanent degrade), assert the transparent/depthWrite counts return to their load-time values.

## "Auto scroll continuously like an announcement" means a marquee, not a stepper

When the user asks for continuous auto-scroll on a horizontal strip, an autoplay carousel that jumps one slide every few seconds is the wrong reading. They want an endless ticker: the tiles flow steadily past the edges with no rest state and no visible reset.

- **Build it as a duplicated track translated by exactly one copy**, so the loop seam is invisible:
  ```css
  @keyframes app-marquee {
    from { transform: translate3d(0, 0, 0); }
    to   { transform: translate3d(-50%, 0, 0); }
  }
  ```
  Render the items twice (`[...FRAMES, ...FRAMES]`, keyed by index so React does not collapse them), mark the duplicate `aria-hidden`, and animate the `ul` with `w-max` + `[animation:app-marquee_38s_linear_infinite]`. `translate3d(-50%)` is correct only over a doubled track; on a single track it moves one full track width and the reset shows.
- **Kill the stepper's furniture when converting.** The slide counter, arrow buttons, dot tabs, and the "more to scroll" edge fade all exist to explain discrete slides; left behind they contradict the motion. Delete them and their state, not just the animation.
- **Keep a real pause control.** A moving strip needs an explicit pause (WCAG 2.2.2): a toggle button with `aria-pressed`, plus `animation-play-state: paused` on hover, plus `motion-reduce:[animation:none]`. Verify all three.
- **Do not set `animationPlayState` inline if a hover rule must also pause it.** An inline `style={{ animationPlayState }}` outranks the class-based `group-hover:[animation-play-state:paused]` and the hover pause silently dies. Drive pause through one mechanism or toggle a class.
- **Verify motion numerically, not by eye.** Read the track's transform matrix at three points ~1.2s apart and assert it keeps moving in one direction at a steady delta (`|gap1 - gap2| <= 3px`), then click pause and assert the value is unchanged. A screenshot cannot distinguish a smooth ticker from a stalled one.
- **Prove the DIRECTION with a child's rect, not the transform's sign.** A negative `m41` does not mean "moves left" in every layout — it depends on where the track is anchored and on `direction`. Sample `children[0].getBoundingClientRect().left` at two moments and assert it decreased: that is tiles leaving the left edge and new ones entering from the right, which is what "scrolling like an announcement" means. Keep the assertion in the committed suite so a future sign flip is caught. When the user asks "are you sure it scrolls left?", answer with these numbers, not with a restatement of the keyframes.
- **Reduced motion is a focusable snap scroller, not a frozen clipped strip.** `motion-reduce:[animation:none]` alone leaves the duplicated track parked mid-width with half a control off-screen. Under `prefers-reduced-motion: reduce`: hide the `aria-hidden` duplicate frames (`display: none`), give the wrapper `tabIndex=0`, `role="region"` and an `aria-label`, `overflow-x: auto`, and the list `scroll-snap-type: x mandatory` with `scroll-snap-align: start` on each frame and a visible focus ring. Check the widths: at 1024 and 1440 the four frames still exceed the strip (`scrollWidth 1534` vs `896/1260`), at 1920 all four fit (`1680 = 1680`) and the region is a harmless focusable no-op unless you add a JS overflow gate. Assert the computed `overflow-x`/`scroll-snap-type`, not just the absence of animation, and take a screenshot after a snap to confirm the first frame reads cleanly.

## Counts in tests are assertions, not constants

Any test that hardcodes a content count (FAQ entries, sections, rows) is a tripwire: adding two legitimate questions fails a suite that has nothing to do with the change. Derive the expected number from the source, or assert a range/invariant ("≥ 12 and the new question is present"), so content growth does not masquerade as a regression.

**Duplicated tracks double every node count.** Once a strip renders its items twice for a seamless marquee, `locator('li').count()` and its `figure` equivalents return 2x and a "screens remain" assert fails on correct output. Assert **unique content** instead — collect the captions, split off the repeated suffix, and compare `new Set(...).size`.

**Copy strings in tests are assertions too.** A suite matching the old wording (`/3D unavailable/i`) fails the moment the fallback is improved to better copy ("Static view: this device cannot run the interactive 3D model"), which reads as a regression when nothing is broken. When you reword user-facing text, grep `scripts/` and `tests/` for the old string in the same change. Distinguish the two cases before editing either: a test that fails because behavior changed on purpose is stale and gets updated; a test that fails because behavior is wrong is the spec and gets the code reverted. When you replace an element-selecting gate too, change the selector source (`img[alt*="still"]` → `img[data-print-still]`) rather than papering over it with three different alt matches. Expect the first run after the copy/selector patch to fail legitimately; rewrite the assertion, rerun, and report both numbers (e.g. 190/191 first run, 191/191 final), never only the green. A lint warning in a file you touched that was present at `git show HEAD~1:<file>` is pre-existing: report it as untouched rather than folding an unrelated fix into the round.

## Long copy needs a measure cap wherever it sits in a grid

A `<p>` that is a direct child of a wide grid/flex column has no intrinsic max width, so reassurance/disclaimer copy stretches to the container — measured 95ch at 1440 and 148ch at 1920 in one closing CTA, while every other paragraph on the page was fine. It is invisible at laptop widths and only appears on large monitors.

- Cap it explicitly (`max-w-[58ch]`) rather than relying on the parent's column width.
- Assert it with a line-length probe across widths: a desktop audit reporting `long measure: Nch` catches exactly this, and "clean" at 1440 does not imply clean at 1920 — run the probe at both.

## Section construction: a control belongs with what it changes

When the user says a block looks "weird" or asks how it is "constructed", they are reading relationships — not spacing. Audit these five before touching padding:

- **A control must live in the same container as the thing it changes.** A view toggle (Assembled/Exploded) placed in the section header lands above whichever column the header's `justify-between` pushes it to — often the panel it does *not* affect, hundreds of pixels from the model it does. Put it in the footer or chrome of the card that owns the state. Verify geometrically: walk up from the button until you find the ancestor that contains the canvas, and assert the button's rect is inside that ancestor's rect.
- **A header must name what is actually below it.** A "How it works / 8-step tour" label above a 12-row parts list promises a tour that is not there. Read the label and the child count together; if the header says a number or a noun the content contradicts, rename the header or move the count into the control that owns it.
- **State-dependent labels must track state.** An eyebrow reading "Selected component" above an empty "Pick a component" panel describes a selection that does not exist. Branch the label (`selected ? 'Selected component' : 'Components'`), and leave the instruction to the panel body.
- **One noun per card.** An eyebrow saying `COMPONENTS` above a list header also saying `COMPONENTS` is the same word twice in one card; delete the inner one and let the header row carry only its controls.
- **Do not put an action toggle in a mutual-exclusion group.** Assembled / Exploded are states; Auto-rotate is an independent on/off. Grouping them in one segmented control makes the third button read as a third view. Render the toggle as a separate icon button with `aria-pressed`, and give it `aria-label` + `title` so the meaning survives the loss of text.

**A header block that fills only half its row reads as unfinished**, not as breathing room. When a heading plus a list occupy ~620px of a 1260px row, the empty half is visible at desktop width and the section looks broken. Either widen the content, move a real element up into that column, or constrain the row — do not add padding.

**Measure the section height as a diagnosis.** Before editing, read `section.getBoundingClientRect().height`. A single section several viewports tall (measured 4140px) almost always means dead structure — a toggle floating in a header, an unused column, a wrapper reserving space. After the construction fix the same section measured 2170px. If the number drops by half and nothing was deleted visibly, the old height was the bug.

**Do not chase column-height parity when the content genuinely differs.** A heading plus one lede is ~194px; four stacked stages are ~278px. Clamping the lede's measure changes nothing because it was already one line. In a two-column header that slack is normal typography — say so and move on rather than padding a block to satisfy a number.

## Spacing complaints are measurements, not taste

"Ugly, like the spacing and stuff" names no element. Do not start nudging paddings — probe these four numbers first, because each is a defect that reads to the user as vague ugliness:

- **Dead space at the end of a full-width action bar.** A price/CTA band laid out `flex flex-wrap items-center gap-x-5` places the button immediately after the text and leaves the rest of the bar empty — measured 1076px of white on a 1680px bar at 1920, with the CTA sitting left of centre. Use `justify-between` plus `shrink-0` on the button so the action anchors the far edge, then assert `bar.right - button.right` is a normal gutter (~20px).
- **A header that does not reuse the card grid.** A section header on `grid-cols-[1fr_1fr] gap-12` above cards on `grid-cols-[1.32fr_1fr] gap-6` gives the eye no vertical axis: the headline stops ~56px short of the card edge below and the gap is ~94px against the cards' ~38px. Copy the cards' exact `grid-cols` template and gap into the header block — never re-derive it for the header alone.
- **Sibling card headers of different heights.** One card's header carries a title plus dimensions (39px), the other an eyebrow plus heading (49px), so the two columns' content starts 10px apart and the row looks off. Equalize them — but **not with a fixed `min-h-[Npx]`**. A hard height forces the row taller than its grid track the moment the header copy wraps at a narrow viewport, pushing the whole card past the viewport edge (measured +2px horizontal overflow at 320px, invisible at 1440 and 1920). Pad the shorter header instead, or leave both sizing to content and accept the difference. Either way re-run the responsive sweep after touching header heights: equalizing a desktop height is exactly the class of fix that only breaks at the narrowest width.
- **Sibling columns drawing their data in different shapes.** If two columns of a three-column figure show bordered data panels and the third shows bare list rows, that column reads as unfinished although nothing is broken. Give every sibling the same shape (title → panel → description) and put label/value pairs in a `dl`.

**Never manufacture a filler card for an empty column.** An empty half beside a heading looks broken, and the temptation is to invent a small explanatory card to occupy it. That adds a new defect: the card did not align with the column beneath it (measured 414px off) and left a 386px void under it, and the user reported the section as *more* ugly than before. Reflow real content into the space (move the numbered stages into the right column, widen the measure) or constrain the row. If only invented copy fits, the layout is the wrong shape — not under-filled.

**An explicit break marker beats a character-count heuristic.** Auto-splitting a display headline at ~58% of its character count lands mid-phrase ("See what takes / care of the room"). Support a literal delimiter in the content string (`'See what takes care|of the room.'`) and have `splitTitle` honour it before falling back to the heuristic; then assert the rendered line array and that no `|` survives into the visible text.

## A stage must fill its card, and a state change must not resize the layout

Two defects that only appear on windows shorter than your own, and the second one hides behind the fix for the first.

**1. A `vh`-clamped stage stops short of the card around it.** A 3D stage sized `clamp(400px, 58vh, 560px)` inside a card that `h-full`s against a taller sibling (a 692px components list) fills only part of that card on a short window: the model sat at the top with a measured **252px of empty pale field** beneath it at a 620px viewport, and only 92px of slack at 1080px. The clamp is relative to the viewport while the card is relative to its sibling, so the defect is invisible on a tall monitor — the user's screenshot was the only place it showed.

- Fix by letting the stage take the card's remaining height, which needs the card to be a flex COLUMN: `flex h-full flex-col` on the card, `flex-1` on the stage. Adding `flex-1` to a stage whose parent is not a flex container collapses it to its content (~150px) — the fix is two changes, not one.
- **Verify at several viewport heights, not several widths.** Sweep 1440×620, 1440×900, 1920×700, 1920×1080. A width-only responsive sweep reports this clean because the trigger is `58vh`. Report the dead-space number before and after, not "looks better".

**2. Selecting an item resized the card, and therefore the canvas.** With the stage flexing against its sibling, clicking a part grew the selected-item panel **90px → 259px** (the description is much taller than the empty state), which stretched the whole row and changed the 3D canvas from 490px to 551px tall — a visible aspect-ratio jump on every single click, and the reason a committed gate (`Assembled restores fit distance`) went red.

- Reserve the panel's height (`min-h-[...]`) AND give the list its own `max-h` + `overflow-y-auto` so a taller description scrolls the list instead of growing the row. `overflow-y-auto` without a max height does nothing: the list simply gets taller.
- If reserving is not enough because the description genuinely needs more room, pin the row (`lg:h-[Npx]`) and the card (`lg:h-[Npx]`) so neither can react to content at all.
- **Assert layout identity across every state**: canvas height identical in idle, selected, and after deselect. That single assertion catches the whole class — a canvas that changes size when you click something is a bug the user will describe as "jumpy" or as a rendering fault, and it will also invalidate every screenshot-based comparison you make afterwards.
- Stacked (below-`lg`) layouts have no row to fill, so `h-full`/`flex-1` collapse there: give the stage a real floor in the stacked case and neutralise it at the breakpoint (`min-h-[clamp(380px,62vh,560px)] lg:h-[590px]`). Always re-measure both the desktop and the 390px case after changing a stage height — the two fixes pull in opposite directions.

## Probing layout: position the shot from measured coordinates

- **Never screenshot at an assumed scroll offset.** A card measured at `y=2131` is invisible in a shot taken at `y=2380`, and the vision model will report "the card is not there" — a false negative about your own working layout. Compute the target's `top + scrollY` first, then scroll to `target - desiredMargin`, then shoot.
- **A "missing element" measurement often means the element is above the viewport.** When a probe returns a plausible rect (`w:300, h:125, opacity:1, visibility:visible`) but the screenshot shows nothing, the probe is right and the shot is wrong — check scroll position before editing code.
- **`innerText` returns CSS-uppercased text**, so a case-sensitive `/In this section/` test fails on an `uppercase` element that is rendering correctly. Assert with `/i`, or read `textContent` for the authored casing.
- **A count that is plausible but wrong is a selector collision, not a content bug.** `#section ol li` matched both a four-stage list and a three-region data-flow figure, reporting `7` for a four-item list. Scope the selector to the specific component, or assert per-list, before drawing any conclusion from a count — treat an off-by-a-few total as a selector problem first.
- **A cropped screenshot makes vision report missing and clipped content.** A shot clipped from a computed offset cut the hero headline and step `01`, and the vision pass reported "headline clipped, step 01 missing" about a section that was fully rendered — a probe false negative that sends you editing working CSS. Shoot the section at its own scroll position and assert presence numerically (`querySelectorAll`, per-item `visible` rects) before believing any absence claim.

## Route-transition tests need element waits, not URL waits

`page.waitForURL()` resolves when the URL changes, which is before React renders the target route. Assert on the destination element (`await form.waitFor({ state: 'attached' })`) before reading counts or boxes — a `count() === 0` immediately after navigation is a race, not a missing component.

## Conversion gap: measure CTA position, not CTA presence

A page can have a call to action in the header, the hero, and the footer and still lose the buyer in between. Presence checks pass while the funnel is broken.

- **Probe positions, not counts:** collect every quote/primary link's `getBoundingClientRect().top + scrollY` against `document.documentElement.scrollHeight`, then read the gaps. A long visual section (3D explorer, component list, long evidence rows) with no action inside it produces multi-thousand-pixel dead zones — the buyer who just inspected the product has nothing to click.
- **Fix inside the long section**, as a compact price-plus-button band after the thing the buyer was reading, not by adding another full section or repeating the hero.
- Re-run the probe after the fix and report the new gap numbers; "a CTA exists" is not the acceptance criterion, "no gap exceeds roughly two viewports" is.

## Never disable a submit button as the only validation

A `disabled={!valid}` submit button traps the user: they cannot submit, so the form can never explain what is wrong, and clicking does nothing at all. It reads as a dead form.

- **Keep submit enabled and guard in the handler:** if invalid, focus the first bad field (`document.getElementById(id)?.focus()`) and let the inline error render. The click always produces a visible response.
- Leave `disabled` only for the in-flight state (`state === 'sending'`).
- A committed suite that asserts the button *is* disabled is asserting the bug — update the assert to check the focus/error behaviour instead, and say so, rather than reverting the fix to keep the test green.
- Verify by filling an invalid email, clicking submit, and asserting `document.activeElement.id` plus the error text — not by checking `aria-invalid` alone, which a blur can set.

## Last-line orphans: sweep words, and accept table-cell limits

An orphan is a prose block (paragraph, lede, caption, list item) whose final rendered line holds a single word (with punctuation stripped). Fix prose by rewording; do not try to force table cells.

- **Measure with Range rects, not line counts.** For each candidate block, walk its text nodes with a `Range`, collect `getClientRects()`, group rects by rounded `top` (ignore rects narrower than a space), then test whether the last line contains exactly one word from the block's `innerText`. Run it at every width the site supports (e.g. 1440/1280/1024/768/390/375) across every route, and print the offending block text, not just a count.
- **Fix order:** reword the sentence slightly (cut filler or merge two short clauses) so the last line keeps two words at every width; then optionally leave `text-wrap: pretty` on `p`-like elements as a progressive hint. Do not insert `&nbsp;` between the last two words — it hides the orphan by widening the line and can overflow narrow containers.
- **`text-wrap: pretty` on `td, th` buys nothing measurable.** Table cells size to column tracks, not the text-wrap algorithm; if a before/after sweep shows no change, revert the CSS rule instead of shipping it. Residual single-word last lines inside narrow comparison-table cells are column-width layout, not prose shaping: report them as accepted with the exact cells and widths.
- **Re-run the sweep on the final tree.** After reverting an experiment, rebuild and re-sweep before quoting any number in QA-LOG or the reply; a count from the pre-revert tree is stale.

## Narrow card tracks: mid-word splits, stacked centring, and the fit gate

A side-by-side graphic + metric list inside a narrow card collapses into a tiny list track long before the page itself looks narrow, and the failure reads as broken typography ("Tem / perature") rather than as a breakpoint.

- **Compute the track before choosing the breakpoint.** Track = card inner width − graphic − gap (measured: viewport − 286 for the gauge card → 104px at 390, 134 at 420, 144 at 430, 174 at 460). The row needs longest-word + gap (8px) + widest value: 57 + 8 + 43 = 108px at 390, so 104 split the word. Sweep the worst case across EVERY tab/state — the widest value only appears in a non-default tab, and a default-state check passes at 390 and 430 while two scenarios still wrap. Pick the breakpoint where the longest WORD fits with ~20px headroom, not where the longest LABEL fits; a long label wrapping to two clean lines at the boundary ("Dew-point / margin") is acceptable and not worth another breakpoint.
- **Centre the stacked graphic.** A bare grid row leaves the svg flush left above a full-width list. `mx-auto` on the svg plus `min-[Xpx]:mx-0` restores left alignment when the two-column grid turns on, and step the gap (`gap-4 min-[Xpx]:gap-6`). Confirm with `RISK-GEOM`-style numbers: `off: 0` below the breakpoint means centred.
- **Word-top probe — does any single word span two lines?** Walk text nodes, split each node on whitespace with a global regex (per-match index, safe for repeated words), make a Range per word and collect unique rounded `getClientRects()` tops:
  ```js
  const tops = new Set()
  const tw = document.createTreeWalker(label, NodeFilter.SHOW_TEXT); let nd
  while ((nd = tw.nextNode())) {
    const re = /\S+/g; let m
    while ((m = re.exec(nd.data))) {
      const rg = document.createRange(); rg.setStart(nd, m.index); rg.setEnd(nd, m.index + m[0].length)
      for (const rc of rg.getClientRects()) if (rc.width > 0.5) tops.add(Math.round(rc.top))
    }
  }
  // tops.size > 1 → the word broke across lines (mid-word split)
  ```
- **Geometry assertions for stacked vs side-by-side.** Below the breakpoint: `|graphicCentre − listCentre| <= 2` and `graphic.bottom <= list.top + 1`. At/above it: `graphic.right <= list.left + 1` and the vertical bands OVERLAP as intervals — `!(geo.gb <= geo.uy || geo.gy >= geo.ub)`. Comparing tops (`gy < uy && gb > uy`) false-fails whenever the shorter centred graphic starts below the list's top.
- **Negative-test the gate before trusting a green run.** Back up the fixed component to scratch, `sed -i 's/min-\[420px\]/min-[380px]/g' <Component>.tsx`, rebuild, run the gate and read the failures (expected: split on the specific word in every scenario, geometry failures naming the widths). Restore the backup, rebuild, and confirm the dist asset hashes return to the values from the fixed build. A gate that has never failed is not evidence.
- **Probes that click state tabs need `reducedMotion: 'reduce'`** in the browser context (plus a short settle wait) so animated readouts do not flake the measurement.
- **Tailwind v4 scans raw source text, comments included.** Do not write utility-shaped tokens (`min-[420px]:mx-0`, `grid-cols-[...]`) in `.tsx`/`.ts` comments; keep breakpoint math in prose ("the grid starts at 420px") so the scanner emits nothing extra.

## Paired controls: equal on phones, natural on desktop, parity in the gate

Two side-by-side CTAs that size to their own labels read ragged on a phone (measured 243px vs 212px wide in one button row). Give the button primitive an optional `className`, lay the pair out as a `w-full` grid with `min-h-[56px]` below `sm:` (measured 276x56 at 320, 346x56 at 390, both flush at the same x), and return to `sm:flex` natural widths at the breakpoint so a wide window does not stretch them (242.8 vs 212 wide, same height, still side by side).

- Gate the parity on measured rects, not class names: exactly two CTAs below the breakpoint, `|w1 - w2| <= 1`, `|h1 - h2| <= 1`, each >= 44px tall; at/above the breakpoint assert both share a `y`. A class-name or CSS grep cannot tell you the labels ended up equal width.
- A new gate assertion without a negative test is unproven: if the round ships it without rebuilding against the old layout to see it fail, state that in the QA entry instead of implying the gate caught anything.

## A vision "missing element" claim inside a crop may sit outside the crop

When vision reports an icon or caption missing from a panel/section shot, locate the element's DOM box relative to the cropped element before editing: walk up from the quoted element to find the nearest ancestor that contains both the text and the icon, and check whether the crop included it. One 1440 crop that started at the SENSE panel top excluded the sibling return row above it, so vision correctly saw no loop icon in the image and wrongly called the panel defective; tight crops of the parent row showed the icon inside it (`inRow: true`, 12x12 measured). Re-crop around the parent, then judge. Record that class as a probe false positive in the QA entry and never edit healthy markup to satisfy it. Vision is reliable for "clipped inside the frame" on a canvas-only shot, but only after confirming the clip is the rendered box and not the crop.

## Default video showcase, WebGL on demand

A section whose showcase switches to a 20 s teaser video (or any light media) with the interactive 3D stage kept behind a tab. The invariants:

- **One tab row drives it.** Two plain buttons (`data-*-view="video"` / `"3d"`, `min-h-11`, `aria-pressed`) — not a tablist, since only one media panel exists at a time. Video mode unmounts the viewer component (releases the WebGL context); 3D mode unmounts the `<video>` (stops audio) and is the only import path for the lazy chunk and the GLB. Any part-list click, Next/Previous or arrow key that selects a part switches to 3D on it.
- **Gate the laziness by request count, not by code shape.** `page.on('request')` filter on `/DeviceScene-|moldguard\.glb/` must be empty until the 3D tab is clicked; assert `#meet canvas` count is 0 before; then after the click assert video count 0, canvas 1, `data-model-loaded="true"`, chunk + GLB requested, and the tour strip present; clicking the video tab returns video 1 / canvas 0 and `aria-pressed` flips.
- **Video element recipe:**
  ```tsx
  <video poster="/moldguard-teaser-poster.jpg" muted playsInline loop preload="metadata"
         onPlay={() => setPlaying(true)} onPause={() => setPlaying(false)} onClick={togglePlay}>
    <source src="/moldguard-teaser.mp4" type="video/mp4" />
  </video>
  ```
  Set `v.muted = true; v.defaultMuted = true` directly in the effect — React does not reliably write `muted` to the DOM node, and autoplay policy reads the property. Install the `visibilitychange` pause listener BEFORE the reduced-motion early return: reduced motion never autoplays, but a user can still press Play and then switch tabs, and the pause must still fire. The IntersectionObserver (threshold ~0.35) plays muted on entry and pauses on exit; `userPaused` ref survives re-entry so a deliberate pause is not undone, while an unmute does not (re-entry re-mutes, matching a "muted by default" footer). Every `play()` is `.catch(() => {})` — a rejected autoplay must not become an uncaught console error. Under `prefers-reduced-motion: reduce`, skip the observer entirely and leave the poster with a play control.
- **Reduced-motion proof is the call count.** `page.addInitScript` wraps `HTMLMediaElement.prototype.play` to count calls. In the reduce context assert `playing === false`, `currentTime === 0`, `playCalls === 0`, then click Play and assert it advanced. In motion contexts assert muted autoplay advanced (`t` rises), pause/resume works and the labels flip ("Pause the teaser video" / "Unmute the teaser video"), and unmute flips `muted`.
- **Place overlay controls where the asset has no baked text.** Read the poster and several frames first. In this asset the credit pill sits bottom-centre on the poster, top-left at 3 s, and the end card carries a credit line bottom-left — so both 44x44 controls went bottom-right as a pair (play/pause `right-14`, mute `right-2`), with a bottom scrim (`bg-linear-to-t from-black/55`, Tailwind v4 name; `bg-gradient-to-t` is the v3 alias). Verify with the poster and the end-card frame at 390 and 1440: controls over product art only. A decorative centred play disc (pointer-events none) shows the paused state without duplicating the button's accessible name.
- **Equal heights across the two cards.** `lg:items-stretch` on the card grid is not enough: the grid children are wrapper components (`Reveal`), so the card div inside must also carry `h-full`. Without it the measured pair stayed 542 vs 532 at 1440 and 762 vs 692 in 3D (70-93px rag). Then `mt-auto` on the panel footer pushes it to the bottom when the panel is the shorter one, and the video panel is `flex flex-1 flex-col` with the aspect-video frame inside a `flex flex-1 items-center justify-center bg-[#05080f]` field plus `max-h-full` — at 1024 the components panel is taller (532) than the 16:9 frame (279), and the leftover becomes a dark letterbox rather than a pale gap. Re-measure card rect heights at 1024/1440/1920 in BOTH modes after any change.

### Migrating existing gates to the lazy scene

Every gate written before the tab existed assumed the canvas mounts on scroll. Grep `scripts/` for `[data-device-canvas]`, `#meet canvas` and the viewer's loading/caption strings, then in each one click `#meet [data-*-view="3d"]` after scrolling the section into view and before waiting for the canvas:

- `qa.mjs`: the explorer checks, the blocked-GLB fallback page, and the per-viewport canvas block (768..1920). In that block `locator('… canvas').first().boundingBox()` on an absent element waits its full **30 s** default timeout — 24 poll iterations became a 12-minute hang, and the run was killed by the outer timeout before printing anything. Guard with `if (!(await locator.count())) continue` before `boundingBox()`, and extend the iteration budget (48 x 250 ms).
- `ui_elevation_check.mjs`: the MEET block and the FALLBACK block (click 3D first; replace the fixed wait before reading the fallback copy with `waitForFunction` matching the fallback caption, 15 s timeout + `.catch()`), `focus_check.mjs` (the route interceptor still patches the chunk when it is fetched after the click), `model_check.mjs` (flicker of the chunk request), `check_flicker.mjs` (`waitForSelector('#meet [data-device-canvas] canvas', 25 s)` before the frame burst).
- Watch for a side effect in the fixture: the light media stays mounted on other routes, so a full battery gets slower (software-decoded video in every viewport loop). Budget for it; do not start a second Chromium suite alongside the battery.

### Asset truth pass before wiring a user-supplied clip

- Extract native frames at a handful of timestamps plus a 1 fps contact sheet. The sheet is for motion structure only; its tiles are too small for text. A contact-sheet tile read the end-card price as `PHP 5,999`; the 2x native crop read `PHP 9,994`, which is the price the site actually carries. Zoom crops (2x-4x, lanczos) for every string that matters: price, URL, credit, device LCD text.
- Don't trust the reviewer's list of what the clip "already shows" — read the actual callouts (here only `16×2 BACKLIT LCD` and `ESP32-S3 · DHT11 · RELAY` plus the 38/100 HUD card, not the four spec callouts claimed). Quote nothing that is not on the frames.
- Look for baked credits/watermarks (`MoldGuard · avisala.exe` pill + `by avisala.exe` end-card line). They ship with the asset; report them to the owner as a keep-or-re-export decision and never copy them into site text.
- Check streaming order (top-level `moov` before `mdat`), codec, duration and audio continuity. With no ASR available, do not invent captions: say the track is untranscribed and ships muted (mean volume / silence-gap numbers are fine to report).
- The clip's own callouts are unreadable at 390px; that is the asset, not a layout defect. Carry the same facts in site copy (the strip under the frame) instead.

### Stale assertions after an owner-directed change

- `header-motion` asserted `backdrop-filter: blur(...)`; the owner asked for an opaque header, so the scrolled state is now exactly `rgb(255, 255, 255)` with the shadow as the state cue (the base header is already white). Rewrite the assertion to the new spec — `data-scrolled="true"`, `bg === 'rgb(255, 255, 255)'`, `boxShadow !== 'none'` and different from the top state — and record the legitimate failing first run before the gate update.
- A nav-label rename (`Get the app` -> `Companion app`) touches six surfaces plus a gate selector (`#contact a` hasText). Grep `src scripts` for the old literal in the same change; assert the new label appears in the nav and the old string is 0 in the served bundle.
- `content.ts` FAQ: `scripts/gen-faq-schema.mjs` parses only single-quoted `q: '…'` / `a: '…'` entries. Rewriting an apostrophe-bearing answer into double quotes silently drops it from the regex and the prerender build aborts (`FAQ mismatch: 10 q vs 9 a`). Keep single quotes with `\'` and commit the regenerated `public/faq.json`.
- An element screenshot of a moving marquee frame never stabilises (Playwright retries scrollIntoView on "element is not stable" until timeout). For a ticker frame, scroll with `evaluate`, read `boundingBox()`, and `page.screenshot({ clip })`; or take the shot under `reducedMotion: 'reduce'` where the ticker is a static snap scroller.
