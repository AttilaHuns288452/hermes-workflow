# Playwright motion + CLS gate blocks

Fold these into the repo's existing elevation/QA Playwright script instead of one-off probes. Each is a small `block(name, fn)` slice that logs its readings and pushes an issue string when wrong.

## Header frost + routechange

```js
const at = () => p.evaluate(() => {
  const h = document.querySelector('header.site-header')
  const cs = h && getComputedStyle(h)
  return { scrolled: h?.getAttribute('data-scrolled'), h: h?.offsetHeight, bg: cs?.backgroundColor, bf: cs?.backdropFilter || '' }
})
const top = await at()
await p.evaluate(() => window.scrollTo(0, 500)); await p.waitForTimeout(350)
const down = await at()                      // expect data-scrolled="true", backdropFilter blur(...), rgba background
await p.evaluate(() => window.scrollTo(0, 0)); await p.waitForTimeout(350)
const back = await at()                      // expect attribute absent again
// scroll, then navigate via a header route link: the header handler must read the
// NEW page's scroll offset (0), which only happens if it defers to rAF after routechange.
await p.evaluate(() => window.scrollTo(0, 500)); await p.waitForTimeout(250)
await p.locator('header nav a[href="/features"]').first().click(); await p.waitForTimeout(650)
const afterRoute = await p.evaluate(() => ({ path: location.pathname, y: Math.round(scrollY), scrolled: document.querySelector('header.site-header')?.getAttribute('data-scrolled') }))
```

Assert `down.h === top.h` (boolean state only, height fixed), `afterRoute.y === 0`, `afterRoute.scrolled === null`. At 375px, scroll first, open the mobile menu, and require every link rect inside `innerHeight` with `getComputedStyle(nav).position === 'static'`; Escape must remove it.

## Reduced-motion context

```js
const ctx = await browser.newContext({ viewport: { width: 375, height: 812 }, reducedMotion: 'reduce' })
```

Readings to log and assert:

- Carousel/ticker: `getComputedStyle(ticker).animationName === 'none'`.
- Breathing dot: `const el = document.querySelector('.hero-readout .fx-tag'); const ::before = getComputedStyle(el, '::before')` → `content` not `'none'`/`'normal'`, `animationName === 'none'`.
- Zeroed transitions: `parseFloat(getComputedStyle(node).transitionDuration) <= 0.002` (computed can be `'1e-06s'`). Check button, header, input, ring, meter.
- FAQ opens immediately: `aria-expanded === 'true'`, answer `hidden === false`, `opacity === '1'`, icon `getComputedStyle(span).rotate === '45deg'` (Tailwind v4 sets the `rotate` property); closing gives `'none'` or `'0deg'`.
- Tab/risk switches jump to final values: the SVG metric text already contains the final number (`87`) and ring `stroke` is the final colour (`#bf2d2a`) ~100ms after click, with zero transitionDuration.
- Query route-scoped controls on routes that have them: `.input` lives on `/contact`, not `/`. A `null` lookup logged as `0s` is a false pass. Confirm the element exists before reading it.

## First-load CLS with shift sources

```js
await p.addInitScript(() => {
  window.__shifts = []
  new PerformanceObserver((list) => {
    for (const e of list.getEntries()) {
      if (e.hadRecentInput) continue
      window.__shifts.push({ v: +e.value.toFixed(4), t: Math.round(e.startTime),
        src: (e.sources || []).map((s) => ({
          n: s.node ? `${s.node.nodeName}.${String(s.node.className?.baseVal ?? s.node.className).slice(0, 60)}` : null,
          txt: s.node ? (s.node.textContent || '').trim().slice(0, 40) : null,
          prev: s.previousRect && [Math.round(s.previousRect.y), Math.round(s.previousRect.height), Math.round(s.previousRect.width)],
          cur: s.currentRect && [Math.round(s.currentRect.y), Math.round(s.currentRect.height), Math.round(s.currentRect.width)],
        })) })
    }
  }).observe({ type: 'layout-shift', buffered: true })
})
```

Run per route at desktop and phone widths; read the sum after load, then again after step-scrolling. `DIV.hero-ambient`, the hero copy block and the hero readout appearing as sources ~600–900ms after navigation = Google Fonts swap reflow (the latin woff2s arrive after first paint and change wrap heights). Routes without heavy above-fold text measure 0.

Fix direction in order:

1. Self-host the woff2 files in `public/fonts/` and delete the Google `<link>`/preconnect/noscript tags completely — one third-party stylesheet with `media="print" onload` buys a 600–900ms swap window you can never preload past. Keep the OFL license text beside the binaries (`OFL-<Family>.txt`); `git diff --check` flags trailing whitespace inside upstream license text, so exclude those paths from the whitespace gate (`git diff --cached --check -- . ':!public/fonts/OFL-*.txt'`) rather than editing the license.
2. Write local `@font-face` rules for latin + latin-ext per family (drop subsets the copy never uses, e.g. Vietnamese; latin-ext covers `₱` U+20B1 via `U+20AD-20C4` — verify the price glyph loads from the latin-ext face, not a fallback). Preload only the above-fold faces with same-origin `<link rel="preload" as="font" crossorigin>`. Serve one year `immutable` for `/fonts/*.woff2` and put a version query (`?v=1`) on the preload/font URLs so a future file swap has a cache-bust path; assert the built CSS carries the expected family × subset URLs, every prerendered HTML carries the same 5 preloads, and HTML+JS+CSS contain zero `fonts.gstatic`/`fonts.googleapis` strings.
3. Derive metric-matched fallback faces instead of guessing. In headless Chromium render a mixed-case sample at `font-size: 100px` in the webfont and in the local fallback (Liberation Sans on Linux = Arial metrics; Liberation Mono for mono), read the measured widths, then `size-adjust = width(fallback) / width(webfont)`, with `ascent-override`/`descent-override` from the target's ascent/descent ratios. Declare `@font-face { font-family: "<Family> Fallback"; src: local("Liberation Sans"); size-adjust: …%; ascent-override: …%; descent-override: …%; }` and list it second in the font stack. Real derivation: Bricolage 650 2405.47→2468.16 (97.46%, 95.42%/27.70%), 700 2422.48→98.15%; Figtree 400 2465.88→99.91%; Spline Mono 450 2995.61→3000.49 (99.84%).
4. Caveat that survives a correct size-adjust: caps sized in `ch` do not move (zero-advance ratios differ between faces; Bricolage digits run wider), so a cold swap can still wrap a line before the face lands — preloads normally land it before paint. If a residual remains on a real cold load, `font-display: optional` on secondary families is the next rung.

Verify cold with a fresh browser context per route × viewport (no warm cache): buffered layout-shift sum `0` on every combo (routes × 1440/1280/375), the `FONTS` block proving all families + latin-ext loaded, 5 preloads, 0 third-party requests, and the peso sample width within a few px of the local-metrics reference.

If the residual is not fixed in this pass, scope the assertion to state after `document.fonts.ready` (and filter/ignore earlier entries), log the raw first-load CLS per route, and report it as a pre-existing font-swap metric with the proposed fix. Never lower the threshold and call the page clean.
