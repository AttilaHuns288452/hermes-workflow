#!/usr/bin/env node
/** WebGL stage diagnosis: frame stability + live material flags.
 *
 * The point of this probe is that PIXELS CANNOT DIAGNOSE A FLICKER. Any
 * frame-difference metric is confounded by the camera moving, so the same
 * artefact reads differently depending on whether autoresize/autorotate is on.
 * Report BOTH numbers side by side (motion on vs reduced-motion) and read the
 * material flags separately — the flags are the ground truth.
 *
 * Usage: node scripts/check_flicker.mjs [url] [canvasSelector]
 *
 * Requires the app to expose its mesh list while loading, e.g.:
 *     ;(window as unknown as { __mgMeshes?: THREE.Mesh[] }).__mgMeshes = list
 * Remove that hook before committing when it was added only for diagnosis.
 */
import { chromium } from 'playwright'
import { createRequire } from 'node:module'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
const require = createRequire(import.meta.url)

const url = process.argv[2] || 'http://127.0.0.1:4173/'
const sel = process.argv[3] || 'canvas'
const outDir = fs.mkdtempSync(path.join(os.tmpdir(), 'flicker-'))

function launch() {
  // Reuse the repo's chromium resolver when present so the probe works on
  // machines without a system Chrome.
  let executablePath
  try {
    const f = require(path.resolve(process.cwd(), 'scripts/find-chromium.cjs'))
    executablePath = f.findChromium()
  } catch { /* fall back to playwright's bundled browser */ }
  return chromium.launch({ executablePath })
}

/** Capture a burst and count oscillating pixels: a pixel that differs hard from
 *  BOTH its temporal neighbours is reversing, which smooth motion does not do. */
async function burst(frames, w, h) {
  const { PNG } = await import('pngjs').catch(() => ({}))
  if (!PNG) return null
  const imgs = frames.map((b) => PNG.sync.read(b))
  let osc = 0
  let tot = 0
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      const at = (i) => {
        const o = (y * imgs[i].width + x) * 4
        return [imgs[i].data[o], imgs[i].data[o + 1], imgs[i].data[o + 2]]
      }
      const v0 = at(0)
      if (v0[0] + v0[1] + v0[2] < 40) continue
      tot++
      let hits = 0
      for (let k = 1; k < imgs.length - 1; k++) {
        const a = at(k)
        const p = at(k - 1)
        const n = at(k + 1)
        const d = (u, v) => Math.abs(u[0] - v[0]) + Math.abs(u[1] - v[1]) + Math.abs(u[2] - v[2])
        if (d(a, p) > 60 && d(a, n) > 60) hits++
      }
      if (hits >= 2) osc++
    }
  }
  return { osc, tot, rate: (100 * osc) / Math.max(tot, 1) }
}

const readFlags = (page) =>
  page.evaluate(() => {
    const meshes = window.__mgMeshes || []
    let mats = 0, transparent = 0, noDepthWrite = 0, partial = 0
    for (const o of meshes) {
      const list = Array.isArray(o.material) ? o.material : [o.material]
      for (const m of list) {
        if (!m) continue
        mats++
        if (m.transparent) transparent++
        if (m.depthWrite === false) noDepthWrite++
        if (m.opacity !== 1) partial++
      }
    }
    if (!meshes.length) return { hookMissing: true }
    return { meshes: meshes.length, mats, transparent, noDepthWrite, partial }
  })

const b = await launch()
const report = {}

for (const mode of ['no-preference', 'reduce']) {
  const p = await b.newPage({ viewport: { width: 1200, height: 900 }, reducedMotion: mode })
  await p.goto(url, { waitUntil: 'load' })
  await p.waitForTimeout(3000)
  const frames = []
  const n = 6
  for (let i = 0; i < n; i++) {
    frames.push(await p.locator(sel).first().screenshot())
    if (mode === 'no-preference') await p.waitForTimeout(90)
  }
  const size = await p.locator(sel).first().evaluate((c) => ({ w: c.width, h: c.height }))
  frames.forEach((f, i) => fs.writeFileSync(path.join(outDir, `${mode === 'reduce' ? 'still' : 'moving'}${i}.png`), f))
  report[mode === 'reduce' ? 'still' : 'moving'] = await burst(frames, size.w, size.h)
  if (mode === 'no-preference') {
    report.glRenderer = await p.evaluate(() => {
      const c = document.createElement('canvas')
      const gl = c.getContext('webgl2') || c.getContext('webgl')
      const d = gl && gl.getExtension('WEBGL_debug_renderer_info')
      return d ? gl.getParameter(d.UNMASKED_RENDERER_WEBGL) : 'unknown'
    })
    report.idleFlags = await readFlags(p)
  }
  await p.close()
}

console.log(JSON.stringify({ ...report, frames: outDir }, null, 1))
console.log(`
Read this as follows:
  still.rate ~0 and moving.rate >0  -> the metric is measuring CAMERA MOTION, not a bug.
  idleFlags.transparent > 0        -> the real defect: materials stuck translucent.
  glRenderer contains SwiftShader  -> software rendering; do not quote fps figures.
`)
await b.close()
