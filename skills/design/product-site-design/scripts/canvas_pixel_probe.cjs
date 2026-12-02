/**
 * canvas_pixel_probe.cjs — prove a canvas actually PAINTS, and that it survives
 * a second viewer mounting elsewhere on the page.
 *
 * A canvas check that only asserts `getContext('webgl') !== null` passes on a
 * blank stage and on a model that was silently un-mounted by a sibling viewer.
 * This probe measures mid-band ink on real composited pixels instead.
 *
 * Usage:
 *   node canvas_pixel_probe.cjs <url> <canvasSelector> [--second <selector>]
 *        [--out <dir>] [--width 1440] [--height 900] [--wait 4000]
 *
 * --second  a selector to scroll into view between the two shots (the other
 *           viewer / below-fold section). Its mount is what breaks shared
 *           three.js scenes, so the BEFORE/AFTER ink comparison is the test.
 *
 * Env: CHROME_PATH overrides the Chromium binary (default: playwright's own,
 *      then the usual system paths).
 *
 * Exit code 1 when ink is near zero on either shot, or when the AFTER shot
 * loses a large share of the BEFORE shot's ink (the vanishing-model signature).
 */
const fs = require('fs')
const path = require('path')

function argv(name, fallback) {
  const i = process.argv.indexOf('--' + name)
  return i > -1 ? process.argv[i + 1] : fallback
}

function chromiumPath() {
  if (process.env.CHROME_PATH) return process.env.CHROME_PATH
  const candidates = [
    'scripts/find-chromium.cjs',
    '/usr/bin/chromium',
    '/usr/bin/chromium-browser',
    '/usr/bin/google-chrome',
  ]
  for (const c of candidates) {
    if (c.endsWith('.cjs') && fs.existsSync(path.resolve(c))) {
      try { return require(path.resolve(c)).findChromium() } catch {}
    } else if (fs.existsSync(c)) return c
  }
  return undefined // let playwright resolve its bundled build
}

// Mid-band only: a contact shadow or vignette along the canvas edge reads as
// ~8-10% "ink" on a COMPLETELY EMPTY stage if you measure the whole rect.
async function midBandInk(page, selector) {
  const el = await page.$(selector)
  if (!el) return { error: 'selector not found: ' + selector }
  const buf = await el.screenshot()
  const tmp = path.join(process.env.TMPDIR || '/tmp', `ink-${Date.now()}.png`)
  fs.writeFileSync(tmp, buf)
  // Decode without extra deps: use Playwright's page to read pixels back.
  const data = buf.toString('base64')
  const ink = await page.evaluate(async ({ b64 }) => {
    const img = new Image()
    img.src = 'data:image/png;base64,' + b64
    await img.decode()
    const c = document.createElement('canvas')
    c.width = img.width; c.height = img.height
    const g = c.getContext('2d')
    g.drawImage(img, 0, 0)
    const y0 = Math.floor(img.height * 0.15)
    const y1 = Math.floor(img.height * 0.80)
    const d = g.getImageData(0, y0, img.width, y1 - y0).data
    let dark = 0, total = 0
    for (let i = 0; i < d.length; i += 4) {
      const lum = 0.2126 * d[i] + 0.7152 * d[i + 1] + 0.0722 * d[i + 2]
      if (lum < 190) dark++
      total++
    }
    return { pct: (100 * dark) / total, w: img.width, h: img.height }
  }, { b64: data })
  fs.unlinkSync(tmp)
  return ink
}

;(async () => {
  const url = process.argv[2]
  const selector = process.argv[3]
  if (!url || !selector) {
    console.error('usage: node canvas_pixel_probe.cjs <url> <canvasSelector> [--second <sel>] [--out <dir>]')
    process.exit(2)
  }
  const second = argv('second')
  const outDir = argv('out', '.')
  const width = Number(argv('width', 1440))
  const height = Number(argv('height', 900))
  const wait = Number(argv('wait', 4000))

  const { chromium } = require('playwright')
  const browser = await chromium.launch({
    executablePath: chromiumPath(),
    args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'],
  })
  const page = await browser.newPage({ viewport: { width, height }, reducedMotion: 'reduce' })
  const problems = []
  try {
    await page.goto(url, { waitUntil: 'load' })
    await page.waitForTimeout(wait)

    const before = await midBandInk(page, selector)
    if (before.error) problems.push(before.error)
    else {
      fs.mkdirSync(outDir, { recursive: true })
      await (await page.$(selector)).screenshot({ path: path.join(outDir, 'canvas-before.png') })
    }

    let after = null
    if (second) {
      await page.locator(second).scrollIntoViewIfNeeded()
      await page.waitForTimeout(Math.max(2500, wait / 2))
      await page.evaluate(() => scrollTo(0, 0))
      await page.waitForTimeout(1600)
      after = await midBandInk(page, selector)
      await (await page.$(selector)).screenshot({ path: path.join(outDir, 'canvas-after-second-viewer.png') })
    }

    console.log(JSON.stringify({ selector, second, before, after }, null, 2))

    if (before && !before.error && before.pct < 1.0) {
      problems.push(`canvas paints nothing at load (mid-band ink ${before.pct.toFixed(2)}%)`)
    }
    if (after && !after.error && before && !before.error) {
      if (after.pct < 1.0) problems.push(`canvas EMPTY after the second viewer mounted (${after.pct.toFixed(2)}%)`)
      else if (after.pct < before.pct * 0.5) {
        problems.push(`canvas lost >50% of its ink after the second viewer mounted (${before.pct.toFixed(2)}% -> ${after.pct.toFixed(2)}%) — suspect a shared scene being re-parented/disposed`)
      }
    }
  } finally {
    await browser.close()
  }

  if (problems.length) {
    console.error('\nPROBLEMS:\n- ' + problems.join('\n- '))
    process.exit(1)
  }
  console.log('\nPASS: canvas paints and survives the second viewer.')
})().catch((e) => { console.error(e); process.exit(1) })
