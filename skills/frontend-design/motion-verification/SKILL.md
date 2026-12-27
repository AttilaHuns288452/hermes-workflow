---
name: motion-verification
description: Use when proving UI animations run visibly in a browser.
---

# Motion verification

A screenshot after an animation finished proves nothing. The mission is evidence that motion happened WHERE THE USER LOOKS, at the time they look. Covers entrance animations, stagger waves, skeleton handoffs, scroll reveals.

## Instrument first, look second

1. `addInitScript` before navigation logging `animationstart` / `animationend` / `transitionrun` with `performance.now()`, `e.animationName`, truncated `target.className`, and `effect.getTiming().delay/duration` into `window.__anims`.
2. `animationstart` fires AFTER the delay phase: `event_t - delay = element mount time`. This distinguishes 'mounted late' from 'delayed' from 'never animated'.
3. Dump the full event array to JSON per route; aggregate by name and by delay sequence in Python, never by eyeballing logs.
4. Record video (`recordVideo`) alongside; extract frames with ffmpeg seek AFTER `-i` (accurate), never fast-seek on VP8.

## Assert wave state, not just events

For viewport-driven systems (items marked `.is-live` / similar), report at end of run: `total`, `played`, `still-pending` counts. The signature of a healthy system on a 240-card grid is `played == number the reader actually scrolled past`, `pending == rest`. A run where all 240 'played' at mount means the animations fired off-screen.

Use step-scrolling (viewport-sized jumps with MARK log entries) so waves can be attributed to the scroll step that caused them; each step should produce one wave with delays 0, d, 2d, ... (the piano-key signature).

## Capture mid-wave frames deliberately

Fixed-offset screenshots (e.g. +800ms) almost always miss a 560ms wave. Trigger the wave (scroll into pending items), then shoot at +110 / +230 / +360ms. Growth in PNG file sizes across the burst is a cheap pre-sign of progressive appearance. Vision-check ONE mid-wave frame for mixed states (some cards 100%, some ~50% opacity with residual translate).

## Interacting with elements under motion

- Coordinate clicks on elements riding entrance waves fail actionability ("element is not stable", then "detached" once the wave re-keys), and a fixed tray/toast can sit over the target mid-test. For deterministic interaction, dispatch the DOM event: `locator.evaluate((el) => el.click())` — framework delegated handlers still receive it. Reserve coordinate clicks for hover-state tests. The DOM dispatch only helps once the target has STOPPED MOVING: a dispatched click on a node whose row is mid-transform still lands, but a physical click one moment later may not (next section).
- Match controls EXACTLY: `getByLabel("Compare")` is a substring match, so it also matches a nav icon's `aria-label="Compare gadgets"` — clicking it silently navigates away and the probe reports an app bug. Use `getByLabel(name, { exact: true })`; when a click "did something impossible", print the matched `outerHTML` before suspecting app behavior.
- Parse prices/money with the decimal separator kept (`[^\d.]`, never `[^\d]`): "₱2,856.36" becomes 285636 under digit-stripping and every filter-cap assertion false-fails on decimals.

## Mid-click layout shift swallows the click

A reveal that ends in `translateY(0)` (or any entrance that finishes its transform after the element became "visible") moves the hit target BETWEEN `pointerdown` and `pointerup`. The browser then fires `click` on the nearest common ancestor of the two targets — usually the wrapping `<ul>`/`<div>` that has no handler — so the row's `onClick` never runs and nothing reports an error. Playwright does not fail it either: actionability was satisfied at click time.

- Symptom: `click()` resolves, the assertion still reads the pre-click state, and a SECOND identical click works. That reads like a flaky selector or an app bug; it is neither.
- Diagnose before touching the app: log `pointerdown` / `pointerup` / `click` in the capture phase with `e.target.outerHTML.slice(0,120)`, `e.clientY`, `window.scrollY`. Differing targets plus a changed `clientY` at constant `scrollY` = the content moved under a resting pointer, not a scroll.
- Fix the probe: after `scrollIntoViewIfNeeded()`, wait for box stability (same `boundingBox()` across two samples ~150ms apart, or two consecutive rAF ticks) before clicking, and dispatch via `evaluate(el => el.click())`. Then assert the OUTCOME with `waitForFunction` on the visible state (panel heading text, `aria-pressed`, row highlight) — never a fixed `waitForTimeout`, which is both too early on a slow shard and blind to a swallowed click.
- Fix the app only when a real user can hit it: an entrance transform long enough to be interrupted by a click means real fast clicks are swallowed too. The durable fix is to REMOVE THE TRANSFORM from interactive reveal targets — controls fade in place (opacity only), passive content keeps its translate/stagger. A `pointer-events: none` gate that flips on reveal is timing-dependent (`pointerdown` can land before the flip and `pointerup` after, still retargeting the click to an ancestor), and gating activation on 'reveal finished' likewise stabilises the test without stabilising the click.
- Once a harness's PHYSICAL click passes only after the product fix, keep it as a permanent regression check: `mouse.move` → `down` → hold ~200ms across the reveal window → `up` → assert the outcome changed. A DOM-dispatch click must never be the only coverage of an interactive reveal target, or the next regression ships green.
- Scope the fade-only rule to what is actually clickable. Wrapper `opacity` and canvas material opacity are separate mechanisms: a 3D selection can look dimmed on screen while its meshes are still full opacity, so verify canvas state (objects by opacity bucket, camera distance) rather than inferring from a screenshot's tone.
- **A probe-side workaround is a TEST fix, never a product fix, and it hides the defect from every later run.** Dispatching the DOM click, waiting out the wave, or retrying the action turns RED green while user-facing behaviour is unchanged — the next session cannot tell "fixed" from "worked around", and the commit log ("stabilise the QA selector") reads as if the app were healthy. Once a wave is known to swallow a physical click, keep at least one assertion that acts the way a human does: `page.mouse.move` → `down` → hold ~200ms across the reveal → `up`, then assert the outcome changed. If that physical click still misses, you have a product defect, not a flaky test.
- Same rule for keyboard: a component whose hit area only settles after the wave finishes must still respond to `Enter`/`Space` at the focused element, since focus is not affected by the transform.

## Common false diagnoses (verify before 'fixing')

- 'Cards never animate' in a local dev that lacks the serverless /api = catalog error state, zero cards rendered. Stand up a static server + /api proxy to production before concluding anything about card animation.
- Empty container at t=250ms = entrance sequence not started yet (delays), not 'content missing'. Check the t=800-1200 frame.
- The reveal/hidden-state gate (e.g. `html.reveal-ready`) may be set by ONE page's hook only — if the gate is page-scoped, other routes silently run the old behavior. Move the driver to the app shell.
- Changing `animation-delay` REPLAYS a CSS animation. If a React re-render can rewrite the delay var, keep the wave index in a separate var the framework never touches.
- `prefers-reduced-motion` blocks that zero durations but not `animation-play-state` strand paused items invisible.
- Re-analyzing a screenshot while another process rewrites it returns stale vision results; shoot, wait, analyze in a later call.
- A control that works on the second click, or works by DOM dispatch but not by pointer, is a mid-click layout shift (see above). It is not a bad selector, and it is not "a test race" either: reproduce it with a physical pointer click, and if that fails the app is broken for fast real clicks too.
- A click assertion that fails only in the long combined run (page+axe+mobile in one process) is usually browser exhaustion or a shared-page state leak, not the feature: rerun that check alone against the same URL before editing code.
- Very tall full-page screenshots (mobile at 2x) can fail vision ingest as "not a recognized image"; capture viewport-sized scrolled segments instead.
- A vision-reported "element is 5-6px off" is measurement noise until DOM rects say so: compare `el.getBoundingClientRect().right` to the content edge and the nav padding at 375/768/1024/1440. The common real cause on a mobile header is a flex sibling's `ml-auto` CTA that is `hidden lg:inline-flex` at phone width, so the auto margin does nothing and the control sits flush beside the logo — move `ml-auto` onto the visible control (`lg:hidden`) and assert gap 0 at every breakpoint.
- A repo QA script that fails IDENTICALLY against the PREVIOUS production deploy (dead component selector, `faq: null`) is pre-existing selector rot, not a regression from this pass. Record it as out-of-scope with the earlier-deploy evidence and gate only on the checks you proved ran on the new build; never patch unrelated components to satisfy a stale script.

## When the user reports "I can't see the animations"

Walk the elimination ladder in order; each rung is a cheap probe, and the last one is a question, not a guess:

1. Fresh cache-busted URL in a NEW tab (a SPA tab keeps running its old bundle forever; a phone with a cold cache sees the new build first).
2. Ask that exact browser what it reports: a trivial page evaluating `matchMedia('(prefers-reduced-motion: reduce)').matches` is the ground truth for that engine/profile, regardless of OS settings. Get the answer from the user's ACTUAL long-lived browser, not a headless or freshly launched one — the engine caches this state, and a stale desktop broadcast (XSETTINGS sending `gtk-enable-animations=false` while gsettings/settings.ini all read "enabled") sticks to running browsers until they restart. Probe the open browser itself (drive its DevTools console with xdotool + clipboard paste — pasted text survives autocomplete where typed text does not — and read the answer back through `copy(...)` or `document.title`, which `getwindowname` can read), and compare against a fresh headed browser on the same desktop: fresh `false` + user's `true` means restart their browser and the app is fine. OS config files claiming animations are enabled are NOT evidence; the browser's `matchMedia` is the only ground truth.
3. Extensions and per-browser prefs can zero animations globally; check the profile's extension list and reduced-motion pref — and the DevTools "Rendering → Emulate CSS media feature prefers-reduced-motion" toggle, which persists per profile and silently applies to every page until set back to "No emulation".
4. Prove the ENGINE renders the entrance: capture the live page in that engine at controlled times. `firefox --headless --screenshot` fires at load, which can be before the first delay elapses (looks "empty"), so wrap the page in an iframe plus a slow subresource (`/delay/5`) to force a late capture, and compare early-vs-late frames: late-rendered content means the engine is fine, late-EMPTY means content is stranded.
5. Entrances that finish in ~1s are invisible to anyone who looks after load (slow devices make users watch the same entrance). The distinguisher is scroll behavior: ask whether new rows fade in as they enter the screen.

The file-size delta of sequential captures is a cheap content-presence signal before spending a vision call.

## Entrance animations are an accessibility surface

An entrance implemented as `opacity: 0` on a wrapper leaves every descendant focusable while visually absent: a keyboard user tabs into buttons they cannot see, and a screen reader announces them. On one page this produced **25** focusable-but-invisible elements, including a 3D viewer's controls.

- The obvious fix — `visibility: hidden` on the unrevealed state, flip to `visible` on reveal — **also blanks the text**, and that is a worse bug than the one it solves. `innerText` returns empty for hidden subtrees, so a section below the fold has **no text at all**: Ctrl+F misses it, print prints a blank band, and a full-page screenshot captures an empty strip. Measured on a live page: a 1762px section reported 0 characters and 0.0% ink, five sections reported empty, and the whole mode read as "broken page".
- Use `opacity: 0` **plus `pointer-events: none`** for the unrevealed state, and restore both on reveal. Text stays findable and renderable at every scroll position, controls stay unclickable, and the transition still works. Handle tab order with the reveal firing on first scroll plus a fold check in the observer hook (below), not by making the content unreadable.
- Whether or not you use `visibility`, a reveal system needs a safety net against observers that never fire. IntersectionObserver can miss an element that is already scrolled past when the effect attaches (restored scroll position, fast scroll, anchor jump), leaving it unrevealed **forever**. Add a post-mount timer plus a one-shot scroll listener that reveals anything at or above the fold.
- Verify with BOTH probes: a tab-walk (press Tab N times from a clean load and, for each `document.activeElement`, walk ancestors asserting no `opacity: 0` / `pointer-events: none`), and a text-reachability check — for every section, `innerText.trim().length > 0` at load without scrolling. The second is the one that catches the blank-band regression.
- Expect the fix to surface test failures that were previously masked: Playwright clicks on a not-yet-revealed element time out. Scroll the section into view and wait for the reveal before interacting — as a real user would — rather than reverting the rule.

## Layout stability and shared-page gates

- A first-load CLS failure on a landing page is usually the webfont swap, not the motion pass: `layout-shift` entries carry `sources` (node class/text plus previous and current rects) that show headings and paragraphs reflowing, and routes with less above-fold text measure 0. Attribute it before touching CSS, then fix at the font layer (preload the latin woff2 files, self-host, size-adjusted fallback, or `display=optional`) and rerun — or scope the assertion to post-`document.fonts.ready` and report the residual raw number. Never silently raise the threshold to get green.
- A motion gate inside a shared QA script must exercise the real route DOM and an emulated reduced-motion context: read route-scoped controls on the routes that render them (a null `.input` on `/` reads as a fake 0s), confirm pseudo-elements exist via `getComputedStyle(el, '::before').content`, and assert both `animationName === 'none'` on the pseudo-element and final states landing immediately. Copy-ready blocks for header frost/routechange, reduced-motion context, FAQ/risk state checks and a buffered CLS observer with `sources`: `references/playwright-motion-cls-gates.md`.

## Done criteria

- Event log proves each entrance started (and with what delay sequence).
- Wave-state counts prove off-screen items did NOT play early.
- One mid-wave frame visually shows mixed animation states.
- Hover/interaction still works after entrance (fill `backwards`, not `both` — `both` pins transform and kills hover-lift).
- Every interaction assertion waits on the resulting visible state, and a click is only counted when the state changed — a resolved `click()` proves the event was sent, not that a handler ran.
- Re-run every check against the DEPLOYED URL, not only localhost.
- A committed QA note promising "live probe appended after deploy" is an open obligation: once the deploy serves the build, run the live probe, replace the promise with the served asset hashes, marker counts, route/preload/header results, and push the docs-only follow-up. Never close a round while the record ends in a promise.