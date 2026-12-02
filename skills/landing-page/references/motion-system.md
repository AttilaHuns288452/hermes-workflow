# Motion System for a Promotional Page

A promotional product page has one motion job: keep the visitor scrolling because
each step rewards attention. The failure mode is scattered effects that make the
page tiring rather than impressive.

## The governing rule

Motion cannot rescue a page with no hierarchy. Establish one dominant headline,
one obvious action, and a readable path BEFORE animating anything. Then every
animation must have a job: **orient, reveal, confirm, or focus**. If it does none
of those, delete it.

Second rule: **design the pause.** Alternate animated sequences with still bands
where the visitor can actually read and decide. Constant motion is exhausting and
reads as cheap, not premium.

## The spec to write down first

Pick a tiny vocabulary and reuse it everywhere. One table, in the stylesheet:

```css
:root {
  --ease-out:   cubic-bezier(.22,1,.36,1);   /* entrances: decelerate, no bounce */
  --ease-state: cubic-bezier(.4,0,.2,1);     /* state changes: hover, press     */
  --dur-micro:  180ms;                       /* hover / press                   */
  --dur-reveal: 420ms;                       /* blocks entering the viewport    */
  --dur-media:  700ms;                       /* headline lines, photo settle    */
}
```

Distances are also part of the language: ~2px for hover lift, ~16px for a reveal
rise, 1.02–1.045 for a photo scale. Repeating three numbers creates a consistent
personality even as layouts change.

**Only animate `transform` and `opacity`.** Anything that triggers layout
(`top`, `height`, `margin`) janks on a mid-range phone and shows up as a CLS hit.

## The pattern set that earns its place

| Pattern | Spec | Job |
|---|---|---|
| **Line reveal** on section headings | each line inside an `overflow:hidden` wrapper, inner span `translateY(105%) rotate(1.2deg)` → none; 700ms `--ease-out`; stagger `calc(var(--d) + var(--i) * 90ms)` | reveal |
| **Magnetic CTA** | `:hover { translateY(-1px) }`, `:active { scale(.985) }`; nested icon island travels `translateX(3px) translateY(-1px) scale(1.06)`; 180ms `--ease-state` | confirm |
| **Card lift** | `:hover { translateY(-2px) }` + a tinted shadow keyed to the brand navy/ink, never neutral black; also brighten the border | focus |
| **Photo zoom** | image only, `scale(1.045)` over 900ms; the frame stays put so layout never shifts | focus |
| **Nav underline** | `::after` scaleX(0) → 1 with `transform-origin: left`; doubles as the active-page indicator | orient |
| **Scroll hairline** | one 2px bar, `scaleX(progress)` — the ONLY scroll-linked element on the page | orient |
| **3D/hero settle** | camera eases from ~1.3× the final distance over the first ~1.1s so the product *arrives* rather than simply being there | reveal |

Deliberately omitted on a promotional page: scroll-jacked flythroughs (fight
reading), per-section parallax (nauseating over long pages), and looping ambient
motion in every band (destroys the pause).

## Implementation notes

- **Bind entrance animations to viewport entry, never to mount time.** Anything
  below the fold animates off-screen on mount and reads as an abrupt pop when
  scrolled to — and a full-page screenshot shows blank bands. Use one
  `IntersectionObserver` per element that adds `is-in` once, with a per-visible-
  batch delay index (`--i`) rather than a global stagger.
- **Do not fight the CSS with inline styles.** A scroll-progress bar whose
  `transform` is written via `el.style.transform` loses to any class rule that
  also sets `transform`. Drive it through a custom property the CSS owns:
  `el.style.setProperty('--p', progress)` + `transform: scaleX(var(--p, 0))`.
  One source of truth.
- **`prefers-reduced-motion` collapses everything to the END state**, not to
  `transition: none` mid-way. Any reveal that starts at `opacity: 0` must be
  forced to `opacity: 1; transform: none` inside that media query, or the content
  is invisible for users who asked for less motion. Also skip the scroll-linked
  listener entirely under reduced motion.
- **Lazy-load heavy 3D after first paint**, not on mount: an eagerly-fetched model
  competes with the LCP image for the same bandwidth. Gate on the hero being in
  view *and* `requestIdleCallback`.

## Proving it runs

A `getComputedStyle(el).transitionProperty` read only proves the CSS was
shipped. To prove motion:

```js
const a = await btn.boundingBox()
await btn.hover(); await page.waitForTimeout(320)
const b = await btn.boundingBox()
console.log('lift', (b.y - a.y).toFixed(2))                       // expect ~-1
console.log('icon', await page.evaluate(() =>
  getComputedStyle(document.querySelector('.btn-mag .ico')).transform))  // matrix(1.06,…,3,-1)
```

Then open a second context with `reducedMotion: 'reduce'` and assert every
animated element is already at its end state on load. Read scroll-linked values
only after hydration (a scroll in the same tick as navigation reads the
pre-mount value and looks broken).
