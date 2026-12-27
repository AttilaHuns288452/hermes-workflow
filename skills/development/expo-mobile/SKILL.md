---
name: expo-mobile
description: Use when building an Expo or React Native app.
triggers:
  - react native
  - expo
  - expo router
  - native app
  - mobile app
  - android app
  - ios app
  - list performance
  - reanimated
  - nativewind
  - expo go
  - dev client
version: 1.0.0
metadata:
  source: https://github.com/expo/skills
  upstream_license: MIT
  imported: "2026-11-16"
  note: reference bodies are verbatim upstream minus YAML frontmatter; nested files under references/<skill>/
---

# Expo mobile

Expo is the React Native path: one JS/TS codebase to iOS and Android with the native
project generated for you. Reach for it when the app is React-native-first (native
navigation, native lists, native gestures) rather than an existing web build in a
wrapper, which is `capacitor-mobile`.

## Why this exists here

Mobile tooling on this box (set up and build-verified 2026-11-16): `node v26.8.1`,
`openjdk 21.0.13`, `adb`, and an Android SDK at `~/Android/Sdk` with `platform-tools`,
`emulator`, `system-images`, `platforms;android-34/35/37`,
`build-tools;34/35/36/37`, `ndk;27.1.12297006`, `cmake`.

`ANDROID_HOME`, `ANDROID_SDK_ROOT` and PATH are exported in BOTH `~/.bashrc` and
`~/.profile` (bashrc returns early for non-interactive shells, so profile is the one that
matters for scripts). Verify before a build:

```bash
echo $ANDROID_HOME                       # ~/Android/Sdk
command -v sdkmanager adb                # both resolve
npx expo run:android                     # gradle comes from the wrapper; no system gradle
```

Proven end to end: a fresh `create-expo-app` template passed `expo-doctor` 20/20,
`expo prebuild --platform android` generated the native project, and
`./gradlew assembleDebug` produced a working `app-debug.apk` (137 MB debug, minSdk 24,
targetSdk 36) in 6m29s on a cold `~/.gradle`. The first build is the slow one (gradle
pulls ~3.8 GB of cache once); after that builds are incremental.

Only AVD present: `Pixel_8_API_34` (android-34 google_apis x86_64). `npx expo start`
plus Expo Go on a phone needs none of the native toolchain.

## Workflow

1. **Establish the SDK contract first.** Read `package.json` for the `expo` version and
   run `npx expo-doctor` before writing code. Version skew between `expo`, `react-native`
   and native modules is the dominant failure mode.
2. **Route to the owning reference** (load one, not all):

| Situation | Reference |
|---|---|
| First contact with a codebase, or "what am I looking at" | `references/expo-overview.md` |
| Folder layout, entry point, app config, monorepo shape | `references/expo-project-structure.md` |
| Routes, tabs, stacks, typed params, deep links | `references/expo-router.md` |
| Building screens with native UI primitives | `references/expo-native-ui.md` |
| Design tokens, theming, dark mode, component library | `references/expo-design-system.md`, `references/expo-ui.md` |
| Fetching, caching, offline, auth-gated calls | `references/expo-data-fetching.md` |
| Animation, gestures, Reanimated, haptics | `references/expo-animation.md` |
| DOM components, sharing components with the web app | `references/expo-dom.md` |
| Porting an existing web app to native | `references/expo-web-to-native.md` |
| Writing a native module or config plugin | `references/expo-module.md` (+ `references/expo-module/`) |
| Native code inside an existing native app | `references/expo-brownfield.md` (+ `references/expo-brownfield/`) |
| Dev builds on a real device | `references/expo-dev-client.md` |
| Native OAuth (Google), standalone APK, phone-to-local-API | `references/expo-native-auth-apk.md` |
| iOS App Clip | `references/expo-app-clip.md`, `references/expo-app-clip/` |
| SDK upgrade | `references/expo-upgrade.md` (+ `references/expo-upgrade/`) |
| Copy-paste starting points | `references/expo-examples.md`, `references/expo-examples/` |
| Component/list/render performance rules, one file per rule | `references/react-native-performance/README.md`, then the matching rule file |

3. **Verify behaviour on a device or emulator; verify layout and accessibility on the web
   export.** Metro green plus the app running via `npx expo run:android` (or a dev client) is
   the bar for anything native: modules, permissions, deep links, storage, gestures.
   `npx expo start --web` proves nothing about native behaviour, but the EXPORTED bundle is
   the cheap reliable surface for responsive layout, hit targets and form-validation states:
   `npx expo export --platform web --output-dir /tmp/qa-web`, serve it statically, then drive
   Playwright/CDP at 320/360/390/430/768/1024 asserting per width —
   `document.documentElement.scrollWidth <= innerWidth`, every interactive control's
   `getBoundingClientRect()` height >= 44, `[aria-invalid=true]` present with its
   `[role=alert]` message rendered inline (not overlapping the next field), and nothing
   pushed under a fixed tab bar. RN Web's flex/absolute layouts break in exactly this sweep
   and a device run rarely surfaces it. Recipe: `references/expo-web-export-qa.md`.
   The Android emulator on a software-GL box SEGVs after a few input taps, so the web export
   is often the only interactive surface available — say so instead of skipping QA.

## Hard rules

- `expo-doctor` clean before debugging anything else. A version mismatch presents as a
  random runtime crash, not a version error.
- Anything requiring custom native code needs a **dev build**; Expo Go cannot load it.
  Do not spend time trying to make an incompatible package work in Expo Go.
- Native OAuth needs a dev build too: Expo Go cannot receive a custom-scheme redirect, and a
  Web OAuth client rejects custom schemes outright. Register an Android client (package +
  signing SHA-1) and use the native SDK with the Web client id as `webClientId`.
- `EXPO_PUBLIC_*` values are inlined per bundle. Point them at a host the device can reach
  (LAN IP), never `localhost`; a default-deny host firewall makes Expo Go hang on load.
- A **release** APK blocks plain `http://` (Android targetSdk ≥ 28) while the same code works
  in Expo Go and on the web: the app reports "cannot reach server" even though the host is
  reachable. Set `expo-build-properties` → `android.usesCleartextTraffic: true`, or serve the
  API over HTTPS. A hand-edited manifest is dropped by the next prebuild.
- **A generated `android/`/`ios/` directory outlives the config that produced it.** `app.json`
  is the source of truth, but a release build from an EXISTING native dir ships whatever that
  dir was prebuilt with — change `usesCleartextTraffic`, the package name or a plugin and the
  old `android/app/src/main/AndroidManifest.xml` still wins, so the fix "did not land".
  Regenerate before any release build: `npx expo prebuild --platform android --clean`, then
  grep the manifest for the value. A scratch `--output-dir` prebuild proves what the config
  WOULD produce; only the regenerated in-tree dir proves what the next APK builds.
- **Label every simulated value in a demo build.** A prototype that runs on a simulator must
  say so where the value renders ("Demo data"), and must never present fabricated history as
  live: no invented trend line, no hardcoded "88% outdoor humidity" or "online now" unless
  the number comes from the payload. When real history does not exist yet, show the
  first-reading / limited-data state instead of a chart. A demo whose copy implies real
  telemetry is the defect a reviewer finds first.
- **Keep simulation behind a provider boundary.** Derive simulated sensor fields from one
  stateful provider that respects the documented payload contract (ranges, cross-field
  relationships, history timestamps) rather than scattering constants through screens.
  Replacing that provider with the real hardware/API provider must not require screen edits.
- **Timed pending states need a timer, not a render-time clock.** A component that computes
  `Date.now() < deadline` during render never re-renders when the deadline passes and stays
  stuck on "Waiting...". Schedule a state update for the remaining delay, clear it on unmount
  and when the deadline changes, and test the pure `pending(now)` boundary separately.
- **Run persisted-state migrations once, idempotently, at hydration.** Map legacy IDs before
  normalising saved records, dedupe the result (first entry wins), leave unknown IDs alone,
  and never mutate the parsed storage object in place. A migration that runs on every render
  or silently drops unknown entries makes support impossible.
- **Verify protected lockfile pins after an Expo bump.** Snapshot `package-lock.json` before
  `npx expo install --fix`; then assert `npx expo-doctor` is clean, `npm ls --depth=0` exits
  0, and every project `overrides` entry still resolves to its pinned version. A lockfile
  rewrite can drop or re-order those pins without failing the install.
- **Custom code/OTP fields: one real input, N visual cells, and the real input must not paint.**
  The standard pattern (a `TextInput` over six styled boxes) breaks when the input is
  stretched with `StyleSheet.absoluteFillObject` and hidden only with `color: 'transparent'`:
  RN Web can still paint the typed value at the input's origin, so users see the code twice,
  small, beside the boxes. Style the real input `position: 'absolute', left: 0, top: 0,
  width: 1, height: 1, opacity: 0, color: 'transparent', borderWidth: 0, padding: 0,
  outlineStyle: 'none'` — it stays focusable for keyboard and `textContentType="oneTimeCode"`
  autofill while rendering nothing. Verify by asserting the input's rect is 1x1 with computed
  opacity 0, not by trusting transparent text colour.
- Prefer Expo Router file-based routes for new apps; don't mix in a second navigation
  library.
- Every native module added needs a rebuild of the dev client; reloading JS is not enough.
- Never put secrets in `app.json` `extra` or any `EXPO_PUBLIC_*` variable: they ship in the
  bundle.
- `app.json`'s `newArchEnabled` and the Android `compileSdk`/`targetSdk` come from the
  template; don't hand-edit the generated `android/` folder if you plan to keep using
  prebuild, because the next prebuild overwrites it.

## Reference: React Native performance rules

`references/react-native-performance/` holds 38 single-topic rule files from
vercel-labs/agent-skills (MIT), each with an incorrect/correct code pair: list
virtualization, item memoization, inline objects in lists, image loading, animation on the
UI thread, monorepo dependency rules, safe-area and Pressable patterns. Read the matching
file, not the whole folder.

## Skipped on import

The 7 EAS skills (`eas-app-stores`, `eas-hosting`, `eas-workflows`, `eas-observe`,
`eas-update`, `eas-update-insights`, `eas-simulator`) were left out: they exist to sell
Expo Application Services, and this box builds locally. Add them only if a project actually
pays for EAS. `expo-migrate-module` was skipped as upstream-experimental.
