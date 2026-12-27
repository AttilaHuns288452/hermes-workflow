#!/usr/bin/env python3
"""Screenshot a page for visual QA: capture at multiple viewports, report real measurements.

Used by the `visual-qa` subagent. Writes PNGs and prints a JSON block with measured facts
(page height, horizontal overflow, element bounding boxes, text clipping) so the reviewer judges
pixels AND numbers instead of trusting prose.

Usage:
  python3 qa_screenshot.py <url> [outdir] [--full]
  python3 qa_screenshot.py <url> --probe '[{"name":"hero","sel":"h1"},{"name":"cta","sel":".btn"}]'

Env: CHROMIUM (default ~/.local/bin/chromium), PW_PKG (default resolves the Hermes playwright).
Deliberately NOT named test_*.py: the disk-cleanup sweeper deletes test_* files in this directory.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

VIEWPORTS = [("desktop", 1440, 900), ("mobile", 390, 844)]
CHROMIUM = os.environ.get("CHROMIUM", str(Path.home() / ".local/bin/chromium"))


def _node_script(url: str, outdir: str, probes: list, full: bool) -> str:
    return f"""
const {{ chromium }} = require('playwright');
(async () => {{
  const out = {{ url: {json.dumps(url)}, viewports: [], consoleErrors: [], failedRequests: [] }};
  const browser = await chromium.launch({{
    executablePath: {json.dumps(CHROMIUM)},
    args: ['--no-sandbox', '--disable-dev-shm-usage'],
  }});
  for (const [name, w, h] of {json.dumps(VIEWPORTS)}) {{
    const ctx = await browser.newContext({{ viewport: {{ width: w, height: h }},
      deviceScaleFactor: 1, timezoneId: 'Asia/Manila' }});
    const page = await ctx.newPage();
    page.on('console', m => {{ if (m.type() === 'error') out.consoleErrors.push(m.text().slice(0,200)); }});
    page.on('requestfailed', r => out.failedRequests.push(r.url().slice(0,150)));
    await page.goto({json.dumps(url)}, {{ waitUntil: 'load', timeout: 45000 }});
    await page.waitForTimeout(1200);
    const path = {json.dumps(outdir)} + `/qa-${{name}}.png`;
    await page.screenshot({{ path, fullPage: {str(full).lower()} }});
    const metrics = await page.evaluate(() => {{
      const de = document.documentElement;
      const overflowX = de.scrollWidth - de.clientWidth;
      // elements wider than the viewport = horizontal overflow culprits
      const wide = [...document.querySelectorAll('*')].filter(el => {{
        const r = el.getBoundingClientRect();
        return r.width > window.innerWidth + 2 && r.height > 0;
      }}).slice(0, 8).map(el => ({{
        tag: el.tagName.toLowerCase(),
        cls: (el.className || '').toString().slice(0, 60),
        w: Math.round(el.getBoundingClientRect().width),
      }}));
      // text clipped by a fixed-height box (scrollHeight > clientHeight on a non-scrollable element)
      const clipped = [...document.querySelectorAll('h1,h2,h3,p,span,button,a,li')].filter(el => {{
        const cs = getComputedStyle(el);
        return cs.overflow !== 'visible' && el.scrollHeight > el.clientHeight + 2
               && cs.overflowY !== 'auto' && cs.overflowY !== 'scroll';
      }}).slice(0, 8).map(el => ({{
        tag: el.tagName.toLowerCase(),
        text: (el.textContent || '').trim().slice(0, 50),
        scrollH: el.scrollHeight, clientH: el.clientHeight,
      }}));
      // focus-visible styling check on the first interactive element
      return {{
        pageHeight: de.scrollHeight,
        viewportW: window.innerWidth,
        overflowX,
        wideElements: wide,
        clippedText: clipped,
        imagesBroken: [...document.images].filter(i => i.complete && i.naturalWidth === 0)
          .map(i => i.src.slice(-60)).slice(0, 6),
        imagesTotal: document.images.length,
        fontsLoaded: document.fonts ? document.fonts.status : 'unknown',
        bodyBg: getComputedStyle(document.body).backgroundColor,
      }};
    }});
    let probeResults = [];
    if ({json.dumps(probes)}.length) {{
      for (const p of {json.dumps(probes)}) {{
        const el = await page.$(p.sel);
        if (!el) {{ probeResults.push({{ name: p.name, sel: p.sel, found: false }}); continue; }}
        const box = await el.boundingBox();
        const vis = await el.isVisible();
        probeResults.push({{ name: p.name, sel: p.sel, found: true, visible: vis,
          x: box ? Math.round(box.x) : null, y: box ? Math.round(box.y) : null,
          w: box ? Math.round(box.width) : null, h: box ? Math.round(box.height) : null }});
      }}
    }}
    out.viewports.push({{ name, width: w, height: h, screenshot: path, ...metrics, probes: probeResults }});
    await ctx.close();
  }}
  await browser.close();
  console.log(JSON.stringify(out, null, 1));
}})().catch(e => {{ console.error('FATAL', e.message); process.exit(1); }});
"""


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 2
    url = args[0]
    outdir = args[1] if len(args) > 1 else "/tmp/qa-shots"
    Path(outdir).mkdir(parents=True, exist_ok=True)
    full = "--full" in sys.argv
    probes = []
    if "--probe" in sys.argv:
        probes = json.loads(sys.argv[sys.argv.index("--probe") + 1])

    # playwright lives under the Hermes install or motion-runtime; resolve cleanly
    pkg = os.environ.get("PW_PKG")
    if not pkg:
        cands = [
            Path.home() / ".hermes/hermes-agent/node_modules",
            Path.home() / ".hermes/motion-runtime/node_modules",
            *sorted(Path.home().glob(".npm/_npx/*/node_modules")),
        ]
        for c in cands:
            if (c / "playwright").is_dir():
                pkg = str(c)
                break
    if not pkg or not Path(pkg).is_dir():
        print(json.dumps({"error": "playwright node_modules not found; set PW_PKG"}))
        return 1

    script = _node_script(url, outdir, probes, full)
    sp = Path(outdir) / "_probe.js"
    sp.write_text(script)
    env = {**os.environ, "NODE_PATH": pkg, "PYTHONPATH": "", "PYTHONHOME": "", "VIRTUAL_ENV": ""}
    r = subprocess.run(["node", str(sp)], capture_output=True, text=True, timeout=240, env=env)
    out = (r.stdout or "").strip()
    if r.returncode != 0 or not out:
        print(json.dumps({"error": "capture failed", "stderr": (r.stderr or "")[-700:]}))
        return 1
    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
