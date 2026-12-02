# Scroll-reveal and entrance animations: the contract

Entrance animations are the highest-risk decorative feature on a marketing site. They
look free, and they quietly break keyboard access, accessible names, and QA harnesses.
Implement them against this contract, then verify with the probes below.

## 1. The reveal must not create focusable-invisible content

`opacity: 0` is a paint change only. The element stays in the tab order, stays
hit-testable, and a keyboard or switch user walks into controls they cannot see.

```css
.reveal {
  opacity: 0;
  pointer-events: none;        /* clears hit-testing; text stays findable */
  transform: translateY(14px);
  transition: opacity .72s var(--ease-out), transform .72s var(--ease-out);
}
.reveal.is-in { opacity: 1; pointer-events: auto; transform: none; }

/* interactive rows must not carry the translate at all: it moves the hit
   target between pointerdown and pointerup and swallows the first real click */
.reveal.is-interactive { transform: none; }

@media (prefers-reduced-motion: reduce) {
  .reveal { opacity: 1; pointer-events: auto; transform: none; transition: none; }
}
```

`visibility: hidden` also clears the tab order, and it is the wrong tool: it blanks
`innerText` and the ink of every descendant, so below-the-fold sections report 0
characters and 0% ink, print as blank bands, and full-page screenshots capture empty
strips (measured on a live page: a 1762px section empty, five sections empty). Keep
`opacity: 0` + `pointer-events: none` and solve tab order with reveal timing instead.

Two more requirements fall out of the same rule:

- **Fire the observer before arrival.** A negative top margin (`'-12% 0px -8% 0px'`)
  reveals late; use a positive bottom margin (`'0px 0px 18% 0px'`) so content is
  already visible by the time the user reaches it. Reveal-then-arrive, not arrive-then-wait.
- **`<details>`, tabs, and anything interactive inherit the wrapper's state.** A wrapper
  that never received `.is-in` makes its descendants unclickable while they still
  render, so the QA click times out with `waiting for element to be visible, enabled and
  stable` while the element is present in the DOM. The same wrapper must not animate a
  `transform` if it contains clickable rows: `pointerdown` lands on the row,
  `pointerup` on a shifted row, and the browser fires `click` on the inert common
  ancestor, so the first real click is silently lost.

Probe (clean load, no scroll):

```js
let invisible = 0
for (let i = 0; i < 45; i++) {
  await page.keyboard.press('Tab')
  const bad = await page.evaluate(() => {
    let e = document.activeElement
    if (!e || e === document.body) return false
    while (e && e !== document.body) {
      if (getComputedStyle(e).visibility === 'hidden') return true
      if (parseFloat(getComputedStyle(e).opacity) === 0) return true
      e = e.parentElement
    }
    return false
  })
  if (bad) invisible++
}
// target: 0
```

## 2. Per-line reveals need a spoken space

Splitting a heading across `<span>`s for a mask-lift gives the accessible name (and the
crawler text) no whitespace between lines: `"Know mold is" + "coming before"` announces
as **"iscoming"**. This is invisible in screenshots and passes every visual check.

```jsx
{lines.map((l, i) => (
  <span className="line" key={l}>
    <span style={{ '--i': i }}>{l}</span>
    {/* spans concatenate with no separator */}
    <span className="sr-only"> </span>
  </span>
))}
```

Assert `document.querySelector('h1').textContent` and compare against the intended
sentence — a `\s`-collapsed comparison catches it, a visual diff never will.

## 3. The QA harness must cooperate with the animation

Animated pages break naive Playwright scripts in three specific ways:

- **`html { scroll-behavior: smooth }` makes `scrollTo` animate**, so a capture taken
  right after it lands on a mid-scroll frame and a full-page shot renders blank bands.
  Set `document.documentElement.style.scrollBehavior = 'auto'` at the top of the probe.
- **Scroll in steps, then settle.** `for (let y = 0; y < H; y += 400) { scrollTo(y); wait 50-70ms }`
  then one 1200-1500ms settle. Stepping too coarsely on a tall mobile page leaves late
  sections unrevealed and a `46/50 reveals` count looks like a site bug.
- **Scroll before any interaction.** A `click()` on below-the-fold content times out while
  it is still in its unrevealed state (`pointer-events: none`). `await page.evaluate(() =>
  document.getElementById(id).scrollIntoView())` followed by a short wait is the user's
  real path, and makes the test honest. For a clickable element inside a reveal wave,
  keep one assertion that acts like a human — `page.mouse.move` → `down` → hold ~200ms →
  `up` → assert the outcome — because a DOM-dispatched `el.click()` passes even when the
  product swallows real clicks.

For a pure visual capture of an animated page, force the end state instead of chasing
timers: add `.is-in` to every `.reveal` and `.lines` before the screenshot, then confirm
`getComputedStyle(el).opacity === '1'` on all of them.

## 4. Reduced motion must be a real end state

The `prefers-reduced-motion` block has to set the revealed values (`opacity: 1;
pointer-events: auto; transform: none`), not merely shorten durations. A block that only
zeroes `animation-duration` leaves content stranded at its initial hidden state and the
page reads as broken for exactly the users who asked for less motion. Also force
`animation-play-state: running` on any paused wave, or a paused reveal keeps content
invisible indefinitely.

## 5. Motion language: one spec, documented once

Keep a single block of tokens so every section shares a personality, and only ever
animate `transform` / `opacity` — never layout properties. A working set:

| Role | Value |
|---|---|
| micro (hover, press) | 180ms |
| reveal (entrance) | 420-720ms |
| media (mask lift, image scale) | 700-900ms |
| entrance easing | `cubic-bezier(.22,1,.36,1)` (decelerating, no bounce) |
| state easing | `cubic-bezier(.4,0,.2,1)` |
| distance | 14-16px |

Design the pause: constant motion is exhausting. Alternate animated sections with still
blocks the visitor can actually read, and reserve expressive movement for one or two
moments that deserve it. Every animation must have a job — orient, reveal, confirm, or
focus. Movement with no job is the thing that makes a page feel like a template.
