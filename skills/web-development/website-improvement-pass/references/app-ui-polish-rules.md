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

## Pitfalls

- **Page-entrance `animation … both` on a route/page root freezes a containing block for every `fixed` overlay** (sheet footer unreachable, clicks land on the nav behind). Opacity-only page entrances, or fill `backwards`. Diagnosis recipe in `webapp-release-qa` pitfalls.
- **`flex-1 overflow-y-auto` sheet bodies need `min-h-0`** (container `overflow-hidden`) or the pinned footer is clipped below max-height.
- **Fuzzy patching structural JSX silently eats adjacent tags.** Build immediately after each structural patch batch; if the build error moves after each fix, stop patching and rewrite the file (`safe-file-patching`).
- **A committed QA gate that flips red after your change is the spec** unless the user directed that behavior change — restore or ask, never weaken the assert to bless it.
- **grep alternation through the terminal tool needs `grep -E 'a|b'`** — `\|` gets mangled by the shell layer and silently returns nothing.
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

## WebGL stages: fix every instance, and fall back to a real image

- **One page can host several `DeviceViewer`/canvas stages.** Grep the whole tree for the stage wrapper (`radial-gradient`, `DeviceViewer`, `data-device-canvas`) before declaring a background change complete — fixing the hero and missing a placement section further down leaves the old tone on the page.
- Hero/explore/placement stages should share ONE gradient string; assert it by reading `backgroundImage` from each mounted canvas's nearest painted ancestor and comparing the set.
- **A stage is only mounted when scrolled into view**, so a DOM sweep at page top returns one canvas, not three. Scroll each section into view before probing.
- **The no-WebGL path must show the product.** When the context probe returns null, the old fallback drew a grey silhouette and a sentence, which reads as a broken hero. Reuse the still image already reserved for print (`data-print-still`) and reveal it on failure, then keep the explanation to one short line beneath it.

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

## Counts in tests are assertions, not constants

Any test that hardcodes a content count (FAQ entries, sections, rows) is a tripwire: adding two legitimate questions fails a suite that has nothing to do with the change. Derive the expected number from the source, or assert a range/invariant ("≥ 12 and the new question is present"), so content growth does not masquerade as a regression.

**Duplicated tracks double every node count.** Once a strip renders its items twice for a seamless marquee, `locator('li').count()` and its `figure` equivalents return 2x and a "screens remain" assert fails on correct output. Assert **unique content** instead — collect the captions, split off the repeated suffix, and compare `new Set(...).size`.

**Copy strings in tests are assertions too.** A suite matching the old wording (`/3D unavailable/i`) fails the moment the fallback is improved to better copy ("Static view: this device cannot run the interactive 3D model"), which reads as a regression when nothing is broken. When you reword user-facing text, grep `scripts/` for the old string in the same change. Distinguish the two cases before editing either: a test that fails because behavior changed on purpose is stale and gets updated; a test that fails because behavior is wrong is the spec and gets the code reverted.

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

