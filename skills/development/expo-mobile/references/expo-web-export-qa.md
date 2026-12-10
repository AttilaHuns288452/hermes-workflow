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
