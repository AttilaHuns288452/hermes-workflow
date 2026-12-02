---
name: pdf-fidelity-audit
description: Use when a site must reproduce a supplied PDF faithfully.
---

# Auditing prose fidelity against a source PDF

## Measure, do not eyeball

`pdftotext -layout` then compare word n-grams. Report the number, not an
impression:

```python
def shingles(words, n=5):
    return {tuple(words[i:i+n]) for i in range(len(words)-n+1)}
coverage = len(pdf5 & site5) / len(pdf5)
```

Track three numbers: n-gram coverage, site word count vs PDF word count, and the
share of PDF sentence-like lines present. A port that "felt complete" measured
4.5% coverage at the start and 21% after a genuine verbatim pass.

## The measurement bug that wasted the most time

`innerText` skips content hidden by `visibility: hidden` or `display: none`.
Scroll-reveal animations set exactly that. Two thirds of the page was invisible
to the audit, so sections that existed looked missing and I "fixed" things that
were never broken.

Always scroll the full page before reading text:

```js
const H = await page.evaluate(() => document.documentElement.scrollHeight)
for (let y = 0; y < H; y += 450) {
  await page.evaluate(v => window.scrollTo(0, v), y)
  await page.waitForTimeout(40)
}
```

## pdftotext damages text in predictable ways

- Ligatures vanish: "Built for" reads `Built or`, "We'll" reads `e'll`.
- Without `-layout`, kerning explodes into `fu ll data low f`.
- Short-token lines are usually kerning debris; drop lines where >45% of tokens
  are 2 characters or fewer before comparing.

Normalise those before concluding a string is missing, or you will "add" copy
that is already there.

## Fidelity is not only wording

Verify *structure* separately, because a page can hit every phrase and still miss
whole sections. Assert on one distinctive string per PDF section and print the
pass count. Missing `Loop`, `Setup`, `Capabilities` and the quote steps were only
found this way: each existed in `content.ts` and was never rendered by any page.

```bash
# which content exports are actually referenced by a section?
grep -c "CONTACT_PAGE.steps" src/sections/Contact.tsx   # 0 means never rendered
```

A content constant with no renderer is the most common fidelity gap: the copy was
ported, the section was not. Same for state that hides content: a four-stage
PDF panel built as tabs renders one quarter of the copy, so stack them.

## Margins come from the artboard

Measure the content edges in the rendered artboard, not a design doc. Express the
inset as a percentage of artboard width so it scales; a fixed `max-width` in px
produces a wildly different inset at 1440 than at 2560.

## The band map: composition, not just wording

A page can hit every sentence and still be the wrong design, because the vertical
rhythm and the section backgrounds ARE the composition. Derive them from pixels
before writing any code:

```python
# sample a vertical line at the decorative edge (outside every content column)
# and record colour runs -> section order, band colour, share of page height
for y in range(0, H, 3):
    c = im.getpixel((x_edge, y))
    if changed(c, prev): print(band_start, y, prev)
```

That one pass gives the whole structural spec: which sections exist, in what
order, on which background, and what fraction of the page each occupies. Build
the band map first, then verify each section's rendered height against
`pdf_pt * (viewport_px / page_pt)`. Treat a band off by more than ~45px as a
content gap, not a spacing tweak — the usual cause is a missing or extra
sub-block, and padding alone will not close it.

Symptom of an inverted band map: the page "feels like a different design" even
though every component is individually correct. Sections that should alternate
white / pale / navy read as a different rhythm, and no amount of typography work
fixes it.

## Type sizes come from the PDF too

`pdftotext -bbox` reports per-word glyph heights, which is the real font size.
Use it before "improving" the type scale: a source that uses ONE heading size for
every section makes uniformity fidelity, not laziness, and bumping a heading
"for hierarchy" is then a deviation to justify, not a fix. Check what the
artboard varies before varying it yourself.

## One route per artboard, and a route must contain its namesake

A multi-artboard PDF maps to one route per artboard. Enforce the mapping: a route
named `/features` has to contain the features section. A route that renders
different sections while omitting the one it is named after reads as broken no
matter how good those sections are — and the sections that DO belong there are
usually sitting on another route, which is how "three pages look wrong" is one
bug, not three.

Cross-check both directions: every PDF section appears on exactly one route, and
no section appears on two (`grep -c "<Section" src/App.tsx` per route). A section
used twice is duplication; a section used nowhere is a fidelity gap.

## Confirm WHICH reference file you are building against

Before the first measurement, hash the artboard and write down the filename:

```bash
md5sum "$PDF"
```

Near-identical filenames can hold different artboards — a browser re-download
produces `Name (1).pdf`, and building against the wrong one produces a page that
is faithful to a document the user is not looking at. When your build disagrees
with the reference in ways that do not make sense, or a page "feels" like a
different design while every component passes, re-check the hash before
re-auditing anything. Re-derive the spec from the file the user actually named.

## Delete invented sections

If a section is not in the source, remove it rather than adapting it. Two
invented components kept passing local review while diluting fidelity, and the
compiler flagged them as orphaned the moment `content.ts` became a verbatim
port.
