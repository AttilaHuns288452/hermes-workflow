# Responsive website capture recipe

Use this for a live-site visual inventory when the user asks for every part of a website in desktop and mobile views.

## Procedure

1. Identify the live origin and route set. Include the home route plus every linked or known top-level route. Inspect the DOM for semantic sections (`header`, `main section`, `footer`) and stable IDs before writing selectors.
2. Create a user-requested output directory. Use a descriptive prefix and keep all captures together. Do not silently scatter artifacts across the repository.
3. Launch Chromium through the project's existing Playwright/browser helper. Prefer a known working executable path and GPU fallback flags when the environment needs software rendering.
4. Use two contexts at minimum:
   - desktop: 1440×900, device scale factor 1
   - mobile: 390×844, device scale factor 2
5. Navigate each route with a fresh cache-busting query value. Wait for `load`, then run a reveal walk: scroll in increments of roughly 0.6 viewport heights, pause for animation frames, visit the bottom, repeat up to three passes, and return to the top. Check that reveal wrappers are no longer hidden.
6. Wait for interactive media to settle before the shot. For a 3D viewer, this means allowing its initial render/rotation to stabilize rather than treating a transient loading frame as evidence.
7. Capture one full-page screenshot per route. On the home route, also capture the header, each major section, and the footer using element-bounded screenshots. Name files with viewport, sequence, and route/section so the set is sortable.
8. For element-bounded shots under a sticky header, hide the header with temporary page CSS before scrolling and capturing each section. Restore visibility after every section and before navigating; otherwise the sticky bar paints over the section's top edge.
9. Verify mechanically: count the expected files, inspect PNG dimensions, reject zero-byte or suspiciously tiny images, and compute a total size. Open representative desktop hero, desktop interactive-model, mobile section, and footer shots for visual inspection. Verify claims from visual inspection against DOM text when a model reports exact strings or counts.
10. Report the output directory, exact number of captures, viewport dimensions, routes covered, and any genuine limitations. Do not claim that a subagent improved throughput when a single browser run was sufficient.

## Minimal capture outline

```js
for (const viewport of viewports) {
  const context = await browser.newContext({ viewport, deviceScaleFactor: viewport.dpr })
  const page = await context.newPage()
  for (const route of routes) {
    await page.goto(`${origin}${route}?cb=${Date.now()}`, { waitUntil: 'load' })
    await revealWalk(page)
    await page.waitForTimeout(mediaSettleMs)
    await page.screenshot({ path: fullPagePath, fullPage: true })
    if (route === '/') {
      for (const selector of sectionSelectors) {
        await temporarilyHideStickyHeader(page)
        await page.locator(selector).screenshot({ path: sectionPath })
        await restoreStickyHeader(page)
      }
    }
  }
  await context.close()
}
```

The exact route list, selectors, settle delay, and Chromium launch options are site-specific. Keep the reusable behavior above, not a site-specific script or incident log.