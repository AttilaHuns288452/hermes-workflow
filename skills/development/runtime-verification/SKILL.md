---
name: runtime-verification
description: 'Use before committing or shipping any nontrivial change that has a runtime
  surface: run the actual app, drive the changed flow end-to-end through its real
  interface, capture evidence, then probe around the change for what the author didn''t
  test. Produces runtime evidence, not green checks. Complements verification-before-completion
  (which gates completion claims with tsc/tests); this skill is about observing the
  running system. Skip for diffs that only touch tests, docs, or config with no behavior
  to observe.'
version: 1.0.0
author: Hermes Agent (distilled from Anthropic Claude Code /verify)
license: MIT
platforms:
- linux
- macos
- windows
metadata:
  hermes:
    tags:
    - verification
    - testing
    - evidence
    - runtime
    - quality-assurance
    related_skills:
    - verification-before-completion
    - test-driven-development
    - debug
    - requesting-code-review
---

# Runtime Verification

**Verification is runtime observation.** Build the app, run it, drive it to
where the changed code executes, and capture what you see. That capture is
your evidence. Nothing else is.

**Don't count tests or typecheck as verification.** Running them proves you
can run CI — not that the change works. Not as a warm-up, not "just to be
sure," not as a regression sweep. The time goes to running the app instead.
(A separate gate — `verification-before-completion` — still applies to
completion *claims*; this skill produces the *evidence*.)

**Don't import-and-call.** `import { foo } from './src/...'` then
`console.log(foo(x))` is a unit test you wrote. The app never ran. Whatever
calls `foo` in the real codebase ends at a CLI, a socket, or a window. Go there.

## 1. Find the change

The scope is the diff — full range, not just HEAD~1. In a git repo:

```bash
git log --oneline @{u}..        # count commits (if upstream set)
git diff @{u}.. --stat          # committed work vs upstream
git diff HEAD --stat            # uncommitted work
```

State the commit count. Repo but no diff → say so, stop. No repo → the scope
is whatever the user named; ask if they didn't.

**The diff is ground truth. Any description is a claim about it.** Read both.
If they disagree, that's a finding.

## 2. Find the surface

The surface is where a user — human or programmatic — meets the change.

| Change reaches | Surface        | You do                                           |
|----------------|----------------|--------------------------------------------------|
| CLI / TUI      | terminal       | type the command, capture the pane               |
| Server / API   | socket         | send the request, capture the response           |
| GUI / web      | pixels         | drive it (Playwright/xvfb), screenshot           |
| Library        | package export | sample code via the public API, not `./src/...`  |
| Prompt / agent | the agent      | run the agent, capture its behavior              |
| CI workflow    | Actions        | dispatch it, read the run                        |

Internal function? Not a surface — follow the caller until it ends at a row
above. No runtime surface at all (docs-only, types-only) → report
**SKIP — no runtime surface: (reason)**. Tests-only diff → SKIP.

Check the repo for existing run/verify helper scripts before cold-starting a
build — and **persist what you learn**: when you got the app running through a
non-obvious recipe, write it into the project's docs or an agent memory so the
next session skips the cold start.

## 3. Drive it

Smallest path that makes the changed code execute:

- Changed a flag? Run with it.
- Changed a handler? Hit that route.
- Changed error handling? Trigger the error.
- Changed a UI flow? Click the buttons — don't curl the API underneath the UI.

**Drive the artifact you just built.** If the running surface still shows the pre-change behavior after a rebuild, first confirm the server is serving *that* build's output directory (a build writing one directory while the dev/QA server serves another shows the previous bundle) and that no CDN/proxy cache sits in front — before rebuilding again or reporting the fix as ineffective. A mismatched artifact makes a working fix read as a no-op. When probing for fresh content with a cache-busting param, append it as `&cb=` on URLs that already carry a query string: a second `?` corrupts the request and the probe false-fails.

**A green build proves the toolchain ran, not that the page renders.** Undefined JSX identifiers — a component moved to another module with its import left behind — compile cleanly, pass every test, and white-screen the app at runtime. Before shipping UI work, load the BUILT output and smoke-render the key routes (nonempty root text, zero pageerrors), and keep a static guard in the suite: every capitalized JSX tag in a file must resolve to an import or local definition there. The guard turns a white-screen deploy into a failing test.

**Never verify success through a pipeline.** `build | tail` exits with the PIPE's status, so a failed build prints one line of noise and reports green. Capture to a file and read the real code (`node build.js > log 2>&1; echo BUILD_EXIT=$?`). A masked exit code is how a broken commit reaches production.

**Measure against the source, not against vision prose.** When the deliverable is a faithful port of a reference (Figma frame, design spec, another site), compare the SOURCE DOM with yours: read the same selectors on both pages and diff bounding boxes, not impressions. That numbers the fidelity — e.g. every card/header/banner within 0.8px after normalising the display scale — and vision cannot do it. If a measured delta is proportional across every dimension (142 vs 173, 123 vs 150, 46 vs 56 — all the same ratio), the layout is correct and you are measuring your own display scale; divide it out before hunting a layout bug.

**Page scroll state and capture method cause false blanks.** Off-screen `opacity:0` reveal animations never fire in a `fullPage` screenshot, so whole sections photograph as empty bands and read as 'the section is missing'; and a smooth-scrolling `scrollTo` animates, so captures catch mid-scroll. Drive the scroll in fixed steps with `scrollBehavior='auto'`, wait, then shoot — and re-check any 'blank section' claim against element `.offsetHeight`/text content before editing code. Screenshot the ELEMENT (`.locator(...).screenshot()`) rather than cropping coordinates from a full-page shot; a hand-cropped region that slices through the subject reads as a broken layout.

**Text assertions catch accessible-name bugs that pixels cannot.** A heading split into per-line `<span>`s concatenates with no separator, so the DOM reads `"Know mold iscoming beforeit shows"` — screen readers and search engines see that, and it renders perfectly. Assert the joined text of every heading, not its presence.

**Rejection-worthy findings look identical to real ones — verify each before acting.** A subagent or vision report that names a defect in a token like `Bearer ${VAR}` or `tel:+639…` may be reading masked output, not the source. Confirm in the source file first. Likewise a suite that fails the moment you make content `visibility:hidden` to fix tab order is testing an element the user would scroll to before clicking — fix the test to scroll, do not revert the accessibility fix.

**Read your plan back before running.** If every step is build / typecheck /
run tests, you've planned a CI rerun, not a verification. Find a step that
reaches the surface or report BLOCKED.

**Destructive path?** If the change deletes, publishes, sends, or writes
outside the workspace and there's no dry-run or safe target, don't drive it
live — verify what you can around it and say which path you didn't exercise.

## 4. Push on it

The claim checking out is the first half, not the job. Probe *around* the
change at the same surface — what the author didn't test:

- **New flag/option** → empty value, passed twice, conflicting flag, typo'd (does the error name it?)
- **New handler/route** → wrong method, malformed body, missing required field, oversized payload
- **Changed error path** → the adjacent errors it didn't touch
- **Interactive** → interrupt mid-op, rapid-fire the key, Esc at the wrong moment, paste garbage
- **State/persistence** → do it twice, do it with stale state, do it in two sessions at once

Not a checklist — pick the ones the change points at. **A probe that finds
nothing is still a step**: "🔍 passed `--from ''` → clean `error: --from
requires a value`, exit 2." At least one 🔍 probe per verification; a report
with none is a happy-path replay.

**Only test through the input path the user has.** A test that sets the state directly — `player.teleport(x)`, `setState({...})`, `db.update(status=>'done')` — proves the target is *valid*, never that a user can *reach* it. Set-up-by-teleport misses holes you fall into, controls you cannot click, and steps you cannot complete; it is the single most common way a green suite hides a broken product. Drive the same sequence a user drives (walk, scroll, tab, type) and assert on the way through, not just at the destination. When a route has a width or a range, sample across all of it, not its centre line.

**Isolate a suite that dies of harness trouble before reading it as a regression.** Browser-driven suites launched back to back exhaust Chromium — page OOM, `Target closed`, `net::ERR_INTERNET_DISCONNECTED` mid-run — and the failure lands on whichever route happened to be next, so a green suite and a dead one describe the same build. Re-run that suite ALONE with a fresh browser before calling it a finding; only report what fails the same way in isolation. The same rule covers a capture that disagrees with your own measurement: re-shoot once before editing code.

**Treat full-page screenshots as composite evidence, not a literal viewport.** Fixed headers, progress bars, sticky navs, and animated reveals can be repositioned, duplicated, or captured mid-transition by full-page stitching. Verify their `position`, bounding rect, scroll behavior, and DOM text at multiple scroll positions; capture the actual element or a fixed viewport before calling it a layout defect.

**Build genuine before/after evidence from separate artifacts.** Capture the before state from the parent commit or an isolated pre-change build, then capture the after state from the exact deployed build with a cache-busting URL. Do not recapture both labels from the live site or reuse a mutable screenshot directory: identical inputs make a visual comparison meaningless. Hash or byte-compare the source captures before composing pairs, and record the commit/build each half represents.

**Resolve disagreement between vision and measurement by checking the page, not by averaging impressions.** Vision can miss a small text change or hallucinate specific strings, while DOM probes can miss paint and clipping. Re-check reported text against `document.body.innerText` and computed styles, then use a fresh element or viewport screenshot for the visual question; edit only when source, runtime measurement, or fresh pixels establish the defect.

**Mutation-check every new assertion.** After fixing a defect, restore the old behaviour and confirm the assertion FAILS, then put the fix back. An assertion that passes both ways is decoration, and a suite full of decoration reads as coverage while guaranteeing nothing. Cheapest honest evidence you can produce in a single command.

## 5. Capture

Stdout, response bodies, screenshots. Captured output is evidence; memory
isn't. Unexpected output? Don't route around it — capture, note, decide
whether it's the change or the environment. Unrelated breakage is a finding,
not noise. Keep evidence inline in the report (pane captures, response
bodies) unless the reader shares your filesystem.

## 6. Report

```
## Verification: <one-line what changed>

**Verdict:** PASS | FAIL | BLOCKED | SKIP
**Claim:** <what it's supposed to do; note any claim/diff mismatch>
**Method:** <how you got a handle; what you launched>

### Steps (each step = one thing done to the RUNNING app → what it showed)
1. ✅/❌/⚠️/🔍 <action> → <observation> (+ evidence)
(🔍 marks a probe; build/install are setup, not steps; test runs don't belong)

### Findings
<Anything that made you pause, work around, or go "huh" — friction and
surprises count, not just bugs. Each probe gets a line even when it held.>
```

**Verdicts:**
- **PASS** — you ran the app; the change did what it should at its surface. Not: tests pass, build clean.
- **FAIL** — you ran it and it doesn't work, breaks something else, or claim and diff disagree. No partial pass.
- **BLOCKED** — couldn't reach an observable state; say exactly where. Not a verdict on the change.
- **SKIP** — no runtime surface exists. One line why.

**When in doubt, FAIL.** A false PASS ships broken code; a false FAIL costs
one more human look. Ambiguous output is FAIL with the raw capture attached.
