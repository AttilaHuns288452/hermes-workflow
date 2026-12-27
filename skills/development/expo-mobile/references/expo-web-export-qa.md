# Responsive + validation QA on the Expo web export

Use when an Expo/React Native app must be judged for layout, touch targets, form
validation or accessibility and no device is available (or before spending a device
cycle). It is also the fastest way to catch RN Web layout breakage that a phone
run hides.

Not valid for: native modules, permissions, deep links, secure storage, gestures,
keyboard behaviour. Those need `npx expo run:android` / a dev client.

## Build and serve

```bash
cd app
CI=1 EXPO_NO_TELEMETRY=1 npx expo export --platform web --output-dir /tmp/qa-web
python3 -m http.server 4180 --directory /tmp/qa-web   # background, not nohup-in-foreground
curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:4180   # expect 200
```

Serve the EXPORT, not the Metro dev server: the export is the artifact a release
would carry, it is stable under concurrent QA, and HMR restarts do not move it.

## Sweep

For each width 320 / 360 / 390 / 430 / 768 / 1024:

```js
// browser_exec: cdp('Emulation.setDeviceMetricsOverride', width=W, height=900, deviceScaleFactor=1, mobile=False)
const overflow = document.documentElement.scrollWidth > window.innerWidth
const small = [...document.querySelectorAll('input,button,a,[role=button]')]
  .map(e => ({ label: e.getAttribute('aria-label') || e.innerText,
               h: Math.round(e.getBoundingClientRect().height) }))
  .filter(x => x.h < 40)
```

Assertions that caught real defects:

- `scrollWidth <= innerWidth` at every width (the 320px case is where card paddings
  and fixed widths escape).
- Interactive height >= 44 (48 for primary buttons); icon-only buttons get 44x44.
- Submit an invalid form by clicking the real submit control, then assert together:
  `[aria-invalid=true]` on the offending field, a `[role=alert]` message present, and
  its rect does not overlap the next field's rect.
- Scroll the last control into view and assert its `bottom` is above any fixed nav,
  or that the page can scroll it clear.
- Clear device metrics afterwards (`cdp('Emulation.clearDeviceMetricsOverride')`) or
  the next session inherits 320px.

## Reaching gated screens without a backend

Most defect-prone screens (verification codes, reset flows, empty states) sit behind a
successful API call, and the export usually has no backend. Mock the fetch inside the
served page before touching the UI — no rebuild, no real email sent:

```js
js(`(() => { const real = window.fetch.bind(window);
  window.fetch = async (url, options = {}) => {
    if (String(url).includes('/api/auth/signup/request'))
      return new Response(JSON.stringify({ ok: true }), { status: 202, headers: { 'content-type': 'application/json' } });
    return real(url, options);
  }; return 'mock-installed'; })()`)
```

Rules: install the override immediately after `wait_for_load()` and re-install after any
full page reload (it does not survive navigation). Return the exact status and body shape
the screen's code branches on — the happy path only, since the goal is to reach the screen,
not to test the API. Then drive the real controls (`fill_input` by `aria-label`, click the
actual submit button) so the screen's own validation and layout run. Mocking fetch proves
layout and interaction; it never proves auth works — never report a mocked pass as a
successful sign-up.

Onboarding carousels are usually the first gate: click the real "Next"/"Sign In" controls
in a loop rather than guessing a route, so the app's own state machine navigates.

For signed-in screens, do not hand-craft a session object from guessed storage keys unless
you have read the app's persistence module. Intercept the real sign-in/profile endpoints
with server-shaped responses and a syntactically valid JWT whose `exp` is in the future,
then drive the actual sign-in form and real tab/back controls. On web, a token with a past
`exp` immediately bounces you back to sign-in, and some apps deliberately omit the refresh
token from persistent web storage; do not "fix" that by writing it to localStorage. Verify
you reached the target by its heading and visible state, not by URL alone. A fetch override
installed after load is lost on reload; for a headless Playwright harness install a page
route or init script before navigation.

## Route provenance before naming screenshots

Record the navigation path and verify each screenshot's visible heading or unique
section marker against the screen you intend to prove. Filenames are hypotheses: a
tab labeled Devices may open SensorDetails, not DeviceDetails, so going through that
tab and naming the result `device-details-...png` produces false visual evidence.
Never cite a screenshot for a screen it did not open. If the needed screen was not
captured, label the claim source-verified only, or add a probe branch that opens the
actual screen (for example a Home card for DeviceDetails), asserts a screen-unique
string, then screenshots it.

## Layered-input checks (OTP / PIN / hidden fields)

A styled code field is one real input plus N decorative cells. Assert the real input is
invisible rather than assuming transparent styling works:

```js
[...document.querySelectorAll('input')].map(e => { const r = e.getBoundingClientRect();
  return { aria: e.getAttribute('aria-label'), w: Math.round(r.width), h: Math.round(r.height),
           opacity: getComputedStyle(e).opacity, position: getComputedStyle(e).position } })
```

Pass = the hidden input is 1x1 with `opacity: 0`, and every visible cell is a separate
element. Fail = an input with a full-row rect and `color` relying on transparency; RN Web
can paint its value beside the decorative boxes.

## RN Web accessibility state needs DOM assertions

`accessibilityState={{ checked }}` may render `role="radio"` without `aria-checked` on
RN Web in some builds; visual selection is not accessible state. For controls whose ARIA
role supports checked or pressed state, add an explicit `aria-checked` / `aria-pressed`
alias alongside the native prop, then assert the actual DOM attribute on the chosen
control. Also inspect `[role="alert"]` or live-region text for validation feedback. An
iOS `AccessibilityInfo.announceForAccessibility` call is not exercised by web export and
remains code-evidence until tested on a device.

## Geometry diagnostics must assert and exit nonzero

A diagnostic that only prints JSON and screenshots is not a gate. Parameterize it by
export root and viewport, compute the specific element rects, print an
`ASSERT PASS|FAIL ...` line, and set `process.exitCode = 1` on failure. Re-run it at the
tightest supported widths after every export that includes the fix (for example 320 and
390), not once before the last edit.

- **Pinned bottom-sheet footer:** after submitting invalid input, assert the inline error
  and Cancel button both have `top >= 0` and `bottom <= innerHeight` at tall and short
  viewports. Finding Cancel by role or test id proves only that it exists; it can sit
  below the fold while that check passes. Fix with a bounded sheet height and a fixed
  footer containing error, help, and Cancel together.
- **Side-anchored card image:** at the narrowest card width assert
  `title.right <= image.x - gap` and `image.right <= card.right + 1`. An image sized from
  viewport percentages can look balanced at 390px and cover the title at 320px; compute
  the image box from the measured card width and verify both widths. Trust the measured
  rects over the screenshot filename.

## Reading the result

RN Web renders any `<Text>` as a div and applies `flex` everywhere, so overflow is
usually one unsized horizontal row inside a `ScrollView`. Fix by letting the row
wrap/`minWidth: 0` rather than by shrinking the parent.

Auth screens are the highest-yield target: they carry the tallest stack of
illustration + heading + fields + errors + buttons, so they overflow first and are
also where inline-validation and focus-order defects live.

Screenshot each width once, then confirm any suspicion against DOM rects — a vision
pass on these small frames is reliable for "is it clipped", not for reading exact
values.
