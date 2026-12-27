// Before/after evidence capture for a website improvement pass.
// Usage (from the project dir, production preview already running):
//   node <skill>/scripts/baseline_capture.mjs <baseUrl> <outDir> [routesCsv]
// Example:
//   node ~/.hermes/skills/web-development/website-improvement-pass/scripts/baseline_capture.mjs \
//        http://127.0.0.1:4173 .qa/baseline /,/features,/how-it-works,/contact,/download
// Writes: <outDir>/<key>-<vp>.png full-page at 1440/768/390 and fold-only at 320/360/430/1024/1920,
//         plus <outDir>/report.json with overflow offenders, console errors, failed requests,
//         heading innerText vs textContent, <12px text, <44px targets, CLS/LCP/long tasks.
// Notes:
//  - ESM imports resolve from this script's dir, so playwright is loaded from process.cwd() via createRequire.
//  - Chromium: PW_CHROMIUM env > playwright's own executablePath() > newest ~/.cache/ms-playwright/chromium-*.
//  - Set HERO_READOUT_SELECTOR to also dump a specific element's text (e.g. a sample readout).
import { createRequire } from 'node:module'
import { mkdirSync, writeFileSync, readdirSync, existsSync } from 'node:fs'
import { join } from 'node:path'

const BASE = (process.argv[2] || 'http://127.0.0.1:4173').replace(/\/$/, '')
const OUT = process.argv[3] || '.qa/baseline'
const ROUTES = (process.argv[4] || '/').split(',').map((s) => s.trim()).filter(Boolean)
const HERO_SEL = process.env.HERO_READOUT_SELECTOR || ''
mkdirSync(OUT, { recursive: true })

const projRequire = createRequire(join(process.cwd(), 'package.json'))
const { chromium } = projRequire('playwright')

function findChromium() {
  if (process.env.PW_CHROMIUM) return process.env.PW_CHROMIUM
  try {
    const own = chromium.executablePath()
    if (own && existsSync(own)) return undefined
  } catch {}
  const cache = join(process.env.HOME || '', '.cache/ms-playwright')
  if (existsSync(cache)) {
    const builds = readdirSync(cache).filter((d) => /^chromium-\d+$/.test(d)).sort().reverse()
    for (const d of builds) {
      for (const sub of ['chrome-linux64/chrome', 'chrome-linux/chrome']) {
        const p = join(cache, d, sub)
        if (existsSync(p)) return p
      }
    }
  }
  return undefined
}

const FULL_VP = [{ w: 1440, h: 900, name: '1440' }, { w: 768, h: 1024, name: '768' }, { w: 390, h: 844, name: '390' }]
const FOLD_VP = [{ w: 320, h: 700, name: '320' }, { w: 360, h: 780, name: '360' }, { w: 430, h: 932, name: '430' }, { w: 1024, h: 768, name: '1024' }, { w: 1920, h: 1080, name: '1920' }]

const b = await chromium.launch({
  executablePath: findChromium(),
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'],
})
const report = { base: BASE, at: new Date().toISOString(), pages: {} }

async function settle(page) {
  await page.evaluate(async () => {
    await document.fonts.ready
    const h = document.body.scrollHeight
    for (let y = 0; y < h; y += 400) { window.scrollTo(0, y); await new Promise((r) => setTimeout(r, 60)) }
    window.scrollTo(0, 0)
  })
  await page.waitForTimeout(900)
}

for (const r of ROUTES) {
  const key = r === '/' ? 'home' : r.replace(/^\//, '').replace(/\//g, '-') || 'home'
  const entry = { route: r, console: [], failed: [], vp: {} }
  for (const vp of [...FULL_VP, ...FOLD_VP]) {
    const isFull = FULL_VP.some((v) => v.name === vp.name)
    const ctx = await b.newContext({
      viewport: { width: vp.w, height: vp.h },
      isMobile: vp.w < 500, hasTouch: vp.w < 500, deviceScaleFactor: 1,
    })
    const page = await ctx.newPage()
    page.on('console', (m) => { if (m.type() === 'error') entry.console.push(`${vp.name}:${m.text().slice(0, 200)}`) })
    page.on('pageerror', (e) => entry.console.push(`${vp.name}:PAGEERROR:${String(e).slice(0, 200)}`))
    page.on('requestfailed', (req) => entry.failed.push(`${vp.name}:${req.url()}`))
    await page.addInitScript(() => {
      window.__cls = 0; window.__lcp = 0; window.__long = []
      try {
        new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__cls += e.value }).observe({ type: 'layout-shift', buffered: true })
        new PerformanceObserver((l) => { const es = l.getEntries(); window.__lcp = es[es.length - 1]?.startTime || 0 }).observe({ type: 'largest-contentful-paint', buffered: true })
        new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__long.push(Math.round(e.duration)) }).observe({ type: 'longtask', buffered: true })
      } catch {}
    })
    const t0 = Date.now()
    await page.goto(BASE + r, { waitUntil: 'load', timeout: 60000 })
    await settle(page)
    const m = await page.evaluate((heroSel) => {
      const de = document.documentElement
      const docW = Math.max(de.scrollWidth, document.body.scrollWidth)
      const overflow = docW > window.innerWidth + 1
      const wide = [...document.querySelectorAll('body *')].filter((el) => {
        const b = el.getBoundingClientRect()
        return b.width > 0 && (b.right > window.innerWidth + 1 || b.left < -1) && getComputedStyle(el).position !== 'fixed'
      }).slice(0, 8).map((el) => `${el.tagName.toLowerCase()}.${String(el.className).split(' ').slice(0, 2).join('.')} @${Math.round(el.getBoundingClientRect().left)}..${Math.round(el.getBoundingClientRect().right)}`)
      const heads = [...document.querySelectorAll('h1,h2,h3')].map((h) => ({
        tag: h.tagName,
        text: (h.innerText || '').trim().replace(/\s+/g, ' '),
        tc: (h.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 80),
        al: h.getAttribute('aria-label'),
        vis: getComputedStyle(h).visibility,
        fs: getComputedStyle(h).fontSize,
      }))
      const small = [...document.querySelectorAll('p,span,a,li,button,label,td,th,small,div')].filter((el) =>
        el.children.length === 0 && el.textContent.trim() && parseFloat(getComputedStyle(el).fontSize) < 12 &&
        getComputedStyle(el).visibility !== 'hidden' && el.getBoundingClientRect().width > 0,
      ).slice(0, 10).map((el) => `${el.tagName}.${String(el.className).slice(0, 30)}=${getComputedStyle(el).fontSize}`)
      const ctas = [...document.querySelectorAll('a,button')].filter((el) => {
        const b = el.getBoundingClientRect()
        return b.width > 0 && b.height > 0 && getComputedStyle(el).visibility !== 'hidden' &&
          !el.closest('[aria-hidden="true"]') && b.height < 44 && !String(el.className).includes('skip')
      }).slice(0, 12).map((el) => `${el.tagName}:"${(el.innerText || '').trim().slice(0, 30)}" ${Math.round(el.getBoundingClientRect().width)}x${Math.round(el.getBoundingClientRect().height)}`)
      const imgs = [...document.querySelectorAll('img')].filter((i) => !i.complete || i.naturalWidth === 0).map((i) => i.src)
      return {
        docH: de.scrollHeight, docW, overflow, wide, heads: heads.slice(0, 40), small, ctas, imgs,
        heroReadout: heroSel ? document.querySelector(heroSel)?.innerText.replace(/\s+/g, ' ').trim() : undefined,
        cls: +(window.__cls || 0).toFixed(4), lcp: Math.round(window.__lcp || 0), long: window.__long,
      }
    }, HERO_SEL)
    m.loadMs = Date.now() - t0
    entry.vp[vp.name] = m
    await page.screenshot({ path: join(OUT, `${key}-${vp.name}.png`), fullPage: isFull })
    await ctx.close()
  }
  report.pages[key] = entry
  console.log(key, 'done', Object.keys(entry.vp).join(','))
}
await b.close()
writeFileSync(join(OUT, 'report.json'), JSON.stringify(report, null, 2))
console.log('wrote', join(OUT, 'report.json'))
