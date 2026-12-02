# Reading a Figma PDF export as a product spec

The PDF export is a design prototype dump — pages include junk, duplicates, and state captures. Extract the SPEC, not a page-by-page copy.

## Extraction

- Text layer first: `pdftotext -layout "<file>.pdf" out.txt`, then split on `\f` into per-page text files. Cheap page thumbnails: `pdftoppm -r 50 -png pdf pg`. Detail crops/measurement: `-r 300`. (Screen-asset extraction and callout-rect measurement → `product-demo-film` skill — do not duplicate that machinery here.)
- Skip leading pages that are Figma canvas junk (boards, cover art, wide multi-panel boards); phone screens start where consistent device widths appear.

## Proportional measurements

**`pdftotext -bbox` is the fastest exact-geometry source and should be the FIRST measurement, not the fallback.** It emits every word with `xMin/yMin/xMax/yMax` in PDF points, which gives you the real content inset, the column split, and the section order in one command — no rendering, no vision, no pixel histograms:

```bash
pdftotext -f 1 -l 1 -bbox "<file>.pdf" -      # one artboard
```

From the word boxes: content left = `min(xMin)`, right margin = `page_width − max(xMax)`. A 1280pt artboard with words spanning `80 → 1199.9` is a **6.25% inset per side with 87.5% content** — an exact, defensible number, versus a fixed `max-width` + padding guess that renders ~13% and reads as "the margins are off". Group words into lines by `yMin` and left/right of the page centre to recover the two-column split (e.g. app panel starting at 79.5% across).

Two traps this avoids:
- A **pixel histogram of dominant colours is not a layout measurement.** It gave the right palette (`#eaf2fc` ground, `#15385e` ink, `#2563eb` accent) but told nothing about gutters, and chasing "where is the app card" by scanning for its colour burned many crops on the wrong band. Locate elements from the TEXT layer and use pixels only for colour.
- A **PDF page can be 2560px wide in raster but 1280pt in points**, and the artboard is not the assumed 1440 — always print `page.rect` before deriving any ratio.

When the task is type/spacing calibration (not flows), also pull the frame's proportions from the same PDF with pymupdf: `page.rect` = artboard width, text-span `size` = body/heading font px, span `bbox` x-offsets = gutters. These three numbers bracket the type-multiplier and gutter candidates for the target viewport (workflow: `product-site-design` → 'Proportional type system'). The artboard width is often NOT the assumed 1440 (e.g. 1280pt) — measure before deriving ratios.

## Page inventory

One row per page: `page → role → screen → state`. Classify ROLE by the visible bottom-navbar item set (e.g. patient 5-tab / doctor 4-tab / owner 6-tab) — content alone misleads: the same screen (calendar, patients list, messages) is usually exported in several role variants, and the navbar is part of the screen's identity.

Flag unusable pages:

- **Modal/scrim states** (>50% mid-gray pixels: logout confirmations, edit dialogs with overlay) are ONE interaction state, not a screen — find the clean sibling state instead.
- **Outdated/superseded flows** — a page family present in the export but removed from later flows (and absent from the newest video/exports) is a rejected design; record it as banned, don't implement it.
- **Multi-screen boards** (one wide page holding several phones): treat each panel as its own screen.

## Flow chains

Map each major workflow as an ordered page chain (e.g. book: service list → date → time → payment summary → QR → success). The chain IS the behavioral contract for that feature: implement the transitions, not just the pages. Note entry points (which tab/button leads in) and terminal states (success, empty, error) per chain.

Cross-check chains against the demo video when both exist — video behavior wins on transitions; Figma wins on the pixels of each step.

## Identify the artifact's KIND before porting anything from it

The same project can ship two completely different reference sets, and porting the wrong one is the most expensive mistake available:

- **A Figma file of 390×844 frames is the MOBILE APP UI** — splash, login, pod pairing steps, dashboard, room detail, analytics, notifications, profile, settings. It is not the promo page.
- **The promo website lives in its own multi-page PDF** (or a page-shaped Figma file) — hero, problem, meet, capabilities, ownership, placement, contact, app-download, footer.

Both may be handed over together as "the design". Read `pdftotext -layout` **page by page** to name each artifact in one pass: five pages whose first lines are hero/problem/section headings is a promo site; one page of phone chrome is app screens. Then write the artifact name into the implementation plan ("mobile app screens" vs "promo page artboards") so no later step drifts into the other.

Symptom of getting this wrong: a phone mockup rendered inside a section that should hold a QR download block, and a user asking whether you ever actually looked at the reference.

## Page count is a structural claim: an N-artboard PDF is N pages, not one long scroll

An artboard set with five pages of hero / capabilities / how-it-works / contact / app-download is a FIVE-PAGE site. Building it as one continuous scroll compiles, passes every visual check, and is still wrong at the architecture level - the user reads it as "why are these all in one page, aren't they supposed to be separate".

- Confirm the page count from `pdftotext -layout` per page before choosing a layout: each page whose first lines are that page's own hero heading is a separate route.
- Implement with path routing, not anchors. Five static paths need no router library - a ~35-line `route.ts` (a `PAGES` tuple, a `pathFor()`, a `pageFromLocation()` over `location.pathname`, and a `navigate()` that `pushState`s + dispatches a `routechange` event) plus a `popstate` listener is the whole system, and a `vercel.json` rewrite `{"source": "/(.*)", "destination": "/index.html"}` makes deep links work on static hosting.

### Splitting a one-pager into routes breaks every internal anchor - fix it at the SOURCE mapping

`href="#contact"` silently becomes a dead link the moment the contact section lives on another route. The failure is invisible in the app (a click does nothing) and obvious in QA (`dead=#contact,#how,#contact,...`).

- Do not patch the links one caller at a time. Find where the hrefs are DEFINED - a content/constants file plus the footer/nav - and map anchors to routes in one place: `{'#contact': '/contact', '#how': '/how-it-works', '#features': '/features', '#top': '/'}`.
- Then convert the QA suite from "every `#` target exists" to "every internal route returns 200" (`await page.request.get(base + href)`), and make per-section assertions route-aware: sections now live on their owner route, so a single `SECTIONS` list must become `{ '/': [...], '/features': [...] }` or the suite times out waiting for `#how` on a page that does not have it.
- Shell pitfalls while wiring routes in a test file: a `const URL = process.argv[2]` in the script shadows the global `URL` constructor (`new URL()` throws `TypeError: URL is not a constructor`), and a helper `const base` used above its declaration throws "Cannot access before initialization". Hoist `base` to the top and build paths with string concatenation, not `new URL()`.