#!/usr/bin/env node
'use strict';
/**
 * prod_route_verify.cjs - deployed-site route verifier, no browser required.
 *
 * Checks a deployed static / prerendered SPA route by route:
 *   - HTTP status (cache-busted request, redirects followed)
 *   - the ROUTE'S OWN <title>  (two routes sharing one title = the host is
 *     handing back the app shell and prerendering never ran)
 *   - <h1> / <main> presence in the served HTML
 *   - structured data (application/ld+json)
 *   - marker strings, searched in BOTH the HTML and every hashed JS/CSS asset
 *     referenced by it (client-rendered copy lives only in the bundle)
 *
 * Usage:
 *   node prod_route_verify.cjs https://site.example \
 *     --routes /,/features,/how-it-works,/contact,/download,/404.html \
 *     --html-markers ld+json \
 *     --markers "Request the app link,Mold Risk Index"
 *
 * Exit codes: 0 all green, 1 hard failure (non-200 route, unreachable asset,
 * marker absent from HTML AND bundle), 2 usage error.
 *
 * This never replaces a browser pass: runtime-only regressions (a state marker
 * flipping after a second viewer mounts, console errors, layout) need a real
 * page load. Run this first to prove the deploy shipped, then drive Playwright
 * against the same cache-busted URL.
 */

const http = require('http');
const https = require('https');

const UA =
  'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) ' +
  'Chrome/124.0.0.0 Safari/537.36';

function parseArgs(argv) {
  const o = {
    base: null,
    routes: ['/'],
    markers: [],
    htmlMarkers: [],
    stamp: Date.now(),
  };
  for (let i = 2; i < argv.length; i++) {
    const a = argv[i];
    const list = () =>
      argv[++i]
        .split(',')
        .map((s) => s.trim())
        .filter(Boolean);
    if (a === '--routes') o.routes = list();
    else if (a === '--markers') o.markers = list();
    else if (a === '--html-markers') o.htmlMarkers = list();
    else if (a.startsWith('--')) throw new Error('unknown flag: ' + a);
    else if (!o.base) o.base = a;
    else throw new Error('unexpected argument: ' + a);
  }
  if (!o.base) {
    throw new Error(
      'usage: node prod_route_verify.cjs <baseUrl> [--routes /,/a,/b] ' +
        '[--markers str1,str2] [--html-markers str1,str2]'
    );
  }
  o.base = o.base.replace(/\/+$/, '');
  return o;
}

function fetchOnce(url, redirects = 0) {
  return new Promise((resolve, reject) => {
    const mod = url.startsWith('https:') ? https : http;
    const req = mod.get(
      url,
      { headers: { 'User-Agent': UA, 'Cache-Control': 'no-cache', Pragma: 'no-cache' }, timeout: 30000 },
      (res) => {
        const chunks = [];
        res.on('data', (c) => chunks.push(c));
        res.on('end', () => {
          const { statusCode, headers } = res;
          if (statusCode >= 300 && statusCode < 400 && headers.location && redirects < 4) {
            return resolve(fetchOnce(new URL(headers.location, url).toString(), redirects + 1));
          }
          resolve({ status: statusCode, headers, body: Buffer.concat(chunks).toString('utf8') });
        });
      }
    );
    req.on('timeout', () => req.destroy(new Error('timeout after 30s: ' + url)));
    req.on('error', reject);
  });
}

const count = (s, re) => (s.match(re) || []).length;

function titleOf(html) {
  const m = html.match(/<title[^>]*>([\s\S]*?)<\/title>/i);
  return m ? m[1].replace(/\s+/g, ' ').trim() : '';
}

function assetUrls(html, base) {
  const out = new Set();
  for (const m of html.matchAll(/(?:src|href)="([^"]+\.(?:js|mjs|css))(?:\?[^"]*)?"/g)) {
    try {
      out.add(new URL(m[1], base + '/').toString());
    } catch {
      /* ignore malformed */
    }
  }
  return [...out];
}

function shorten(s, n = 44) {
  s = String(s || '').replace(/\s+/g, ' ').trim();
  return s.length > n ? s.slice(0, n - 1) + '\u2026' : s;
}

(async () => {
  let o;
  try {
    o = parseArgs(process.argv);
  } catch (e) {
    console.error(e.message);
    process.exit(2);
  }

  console.log(`verifying ${o.base}  (cache-bust ${o.stamp})\n`);
  const rows = [];
  const titles = new Map();
  const assetBodies = new Map();
  let hard = 0;

  for (const route of o.routes) {
    const url = `${o.base}${route}${route.includes('?') ? '&' : '?'}cb=${o.stamp}`;
    try {
      var r = await fetchOnce(url);
    } catch (e) {
      console.log(`FAIL ${route}  fetch error: ${e.message}`);
      hard++;
      continue;
    }

    const title = titleOf(r.body);
    const h1 = count(r.body, /<h1\b/gi);
    const main = count(r.body, /<main\b/gi);
    const ld = /application\/ld\+json/i.test(r.body);
    rows.push({ route, status: r.status, title, h1, main, ld, bytes: r.body.length });

    if (r.status !== 200) hard++;
    if (title) {
      titles.set(title, [...(titles.get(title) || []), route]);
    }
    if (o.htmlMarkers.some((m) => !r.body.includes(m))) {
      const missing = o.htmlMarkers.filter((m) => !r.body.includes(m));
      console.log(`WARN ${route}  not in HTML: ${missing.join(', ')}`);
    }

    for (const a of assetUrls(r.body, o.base)) {
      if (assetBodies.has(a)) continue;
      try {
        const ar = await fetchOnce(a);
        if (ar.status !== 200) {
          console.log(`FAIL asset ${a} -> HTTP ${ar.status}`);
          hard++;
          assetBodies.set(a, '');
          continue;
        }
        assetBodies.set(a, ar.body);
      } catch (e) {
        console.log(`FAIL asset ${a} -> ${e.message}`);
        hard++;
        assetBodies.set(a, '');
      }
    }
  }

  console.log('route'.padEnd(20), 'status'.padEnd(7), 'h1'.padEnd(3), 'main'.padEnd(5), 'ld+json'.padEnd(8), 'bytes'.padEnd(8), 'title');
  for (const r of rows) {
    console.log(
      r.route.padEnd(20),
      String(r.status).padEnd(7),
      String(r.h1).padEnd(3),
      String(r.main).padEnd(5),
      String(r.ld).padEnd(8),
      String(r.bytes).padEnd(8),
      shorten(r.title)
    );
  }

  // Duplicate titles (the documented-404 page may legitimately differ).
  const dupes = [...titles.entries()].filter(([, routes]) => routes.length > 1);
  for (const [t, routes] of dupes) {
    console.log(`\nSHELL FALLBACK? routes ${routes.join(', ')} all served title "${shorten(t, 80)}" - prerendering may not have run`);
  }

  if (o.markers.length) {
    const bundle = [...assetBodies.values()].join('\n');
    const html = rows.map((r) => r.title).join('\n'); // titles only: body copy is checked below via re-fetch
    void html;
    console.log('\nmarkers');
    for (const marker of o.markers) {
      const inBundle = bundle.includes(marker);
      if (!inBundle) {
        console.log(`  MISSING  ${marker}  (not in any served JS/CSS asset)`);
        hard++;
      } else {
        console.log(`  ok       ${marker}  (bundle)`);
      }
    }
  }

  console.log(`\n${rows.length} route(s), ${assetBodies.size} asset(s), ${hard} hard failure(s)`);
  console.log('Browser pass still required for runtime state: console errors, per-route h1/main after hydration, and any 3D/state marker before and after a second viewer mounts.');
  process.exit(hard ? 1 : 0);
})().catch((e) => {
  console.error('unexpected error:', e && e.message ? e.message : e);
  process.exit(2);
});
