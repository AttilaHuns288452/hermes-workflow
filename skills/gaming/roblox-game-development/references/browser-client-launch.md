# Launching and attaching the browser client for QA

Three things break before any game code is judged: wrong binary, wrong GPU path, wrong page. Each has a
cheap mechanical check.

## 1. Launch the browser that WROTE the profile

Cookies live in the profile, but a Chromium-family profile only opens in a build sharing its key material.
Playwright's bundled Chromium pointed at a Brave `--user-data-dir` shows `Login to Roblox` over the
homepage and 403s every request, which reads exactly like a broken capture path rather than an auth problem.

Find the real binary from the running process, not from PATH: `pgrep -af brave` prints the full command
line (`/opt/brave.com/brave-origin/brave` here), while `command -v brave` can return nothing.

```
export DISPLAY=:99                       # the private Xvfb display, never the user's screen
rm -f <profile>/SingletonLock <profile>/SingletonCookie <profile>/SingletonSocket
/opt/brave.com/brave-origin/brave \
  --remote-debugging-port=9336 --user-data-dir=<profile> \
  --no-first-run --no-default-browser-check \
  --enable-unsafe-webgpu --use-angle=vulkan --enable-features=Vulkan \
  --ignore-gpu-blocklist --disable-vulkan-surface \
  --window-size=1600,900 about:blank
```

Launch it with the terminal tool's `background=true`; shell-level `nohup`/`setsid`/`disown` wrappers are
rejected. A killed instance leaves `Singleton*` files behind and the next launch on the same profile
silently exits, so clear them first.

## 2. Native GPU, not the software ICD

`ls /usr/share/vulkan/icd.d/` — a vendor ICD json there means the native path exists. An exported
`VK_ICD_FILENAMES=.../vk_swiftshader_icd.json` from an earlier session OVERRIDES it for every run of that
shell, and nothing in the browser UI says so.

Health check before taking any screenshot:

```
ps -eo pid,pcpu,etime,comm --sort=-pcpu | head -6
```

A browser `gpu-process` above ~100% CPU is a software renderer even when the page loads fine. Fix the
launch, do not tune the game's lighting.

Software rendering is only ever valid for proving the game BOOTS. The moment a capture is used to judge how
it LOOKS, the session must be on the native adapter.

## 3. Confirm you are on the GAME, not the shop front

A console bleeding 403s may be entirely an auth problem. Screenshot first and look for the 3D render or the
canvas: a Roblox homepage behind a `Login to Roblox` modal is a login wall, and chasing resource errors
against it wastes the pass.

## 4. Draining console events from a buffered CDP helper

Project CDP helpers often buffer events into an attribute (e.g. `c.events`) instead of exposing a blocking
`recv()`. Read the helper's source before writing a probe: inside the wait loop, copy `list(c.events)`,
parse the `Runtime.consoleAPICalled` / `Runtime.exceptionThrown` / `Log.entryAdded` entries, then
`c.events.clear()` so the buffer does not grow across a two-minute load. An `AttributeError: recv` means
the helper's API, not a broken browser.

## 5. Server state is never in this console

`print`/`warn` from a server script never reaches the browser console, so grepping it for a boot-stage or
map-build marker returns empty whether or not the server ran. Either mirror the value onto a `Workspace`
attribute and print it from a temporary `*.client.luau` probe, or read whatever the in-game UI renders
(boot stage is typically in the panel's status line) from the screenshot.

## 6. Input after launch

Click or focus the canvas before dispatching keys, and size the viewport with
`Emulation.setDeviceMetricsOverride` first — see the parent skill's playtest steps for the key-dispatch
shape and the function-key limitation.
