---
name: android-qa
description: Run evidence-driven Android QA on an approved emulator.
version: 0.3.0
author: Attila, Hermes Agent
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [Android, QA, Emulator, ADB, agent-device]
    related_skills: [artemis-mobile-testing]
---

# Android QA

Use an approved local Android emulator as a per-serial single-writer test device (one writer per serial, ever). Prefer the deterministic `agent-device` layer for direct inspection, interaction, and evidence. Use ARTEMIS only for an explicitly approved exploratory or diagnostic run. This skill does not authorize untrusted APKs, real credentials, financial apps, destructive resets, or concurrent automation stacks on ONE serial. Two emulators on distinct serials may run concurrently only through the two-emulator procedure below.

## When to Use

- When the user asks Hermes to test an Android APK or Android project.
- When an Android UI needs exploratory QA, evidence capture, or regression replay.
- Do not use for real banking, trading, payment, or credential-bearing apps.

## Prerequisites

- Use only an allowlisted emulator serial, normally `emulator-5554`; for concurrency use a second allowlisted clone AVD (`Pixel_8_API_34_qa2`, ~1.4 GiB disk) on `emulator-5556`.
- Verify `agent-device --version`, `agent-device doctor --platform android --json`, and `agent-device capabilities --platform android --json` before a run.
- Use the AVD and SDK already installed on this host; do not install another AVD by default. A QA clone AVD is created only when a scenario needs two emulators at once.
- A previous run's AVD data persists unless wiped or uninstalled. Before relying on that state (signed-in session, seeded objects), verify the on-device base.apk SHA-256 and the package's firstInstallTime/lastUpdateTime, and record whether the AVD was left un-wiped and what test state it retains.
- Do not boot the emulator when host memory is unsafe. Require at least 4 GiB `MemAvailable`; this host's 1.9G swap partition reads 100% used at rest, so judge memory by `MemAvailable` and memory PSI, not swap.
- Launch each emulator inside its own transient `systemd-run --user --scope --property=MemoryMax=<size>` unit. A plain background emulator launch is OOM-killed (exit 137) by the hermes-worker cgroup. Treat 4G per emulator as the floor for a bare run; use 6G when a build or heavy tooling runs alongside on a host with at least 8 GiB `MemAvailable`, and put every heavy process in its own scope. Before installing, compare `memory.current` with `memory.max`; a 4G scope near 3.9G is one allocation away from an OOM kill.
- Treat APKs as untrusted until the caller supplies provenance and a SHA-256 hash.
- For auth-gated previews, set up a disposable local backend and seed account as described in `references/local-backend-fixture.md`; never point a QA build at hosted production data.
- Store runs under `$HERMES_HOME/team/projects/ai-infrastructure-audit/android-qa/runs`.

## Procedure

1. Identify the APK/project, package name, version, source, and expected test scope. Refuse missing provenance. If the app is auth-gated, establish the test-session path before booting: a seeded local test account, a reachable OTP inbox, or a valid existing session. A preview/demo mode may not exist; never bypass a seed script that refuses production or non-local databases. If no real path exists, report authenticated screens blocked rather than substituting source inspection.
2. Check the host, KVM, ADB, memory, disk, emulator, and agent-device doctor output. Record facts before mutation.
3. Acquire the per-device QA lease. One emulator may have one active writer. Do not run agent-device, ARTEMIS, Maestro, Appium, or raw ADB writers against the same serial concurrently.
4. Boot only the approved AVD, if the current run owns boot. Record the resulting serial.
5. Record the APK SHA-256 and install it. Never install an unknown APK or pass credentials through command arguments. If building the QA APK locally, follow `references/local-apk-build.md`, record any QA-only generated-manifest change in the report, and after installing confirm the device's `base.apk` SHA-256 matches the host APK. When the build changes manifest-level config (`versionCode`, `blockedPermissions`), verify the merged manifest and installed package dumpsys; Expo config introspection alone is not removal proof because it can still show a `uses-permission` node carrying `tools:node="remove"`. State explicitly when a clean prebuild was not run.
6. Open the app, inspect an accessibility snapshot, interact using refs/selectors, and verify visible state with an assertion or wait. Prefer semantic selectors over coordinates.
7. Capture screenshots, UI snapshots, app logs, logcat, and crash/ANR evidence after meaningful steps.
8. Test the requested navigation, forms, validation, error/empty states, lifecycle, persistence, permissions, orientation, and network-failure paths. Test every state variant that can expose a layout bug (off, disabled, pending, error), and for modal settings test every close route: Cancel discards all staged edits, back/backdrop/sheet-close commits or explicitly cancels, and invalid input blocks close with a visible error. Mark untested cases unverified. For color or muted-state fixes, capture the active state plus a still-on control from the same build, count pixels within a stated tolerance of the expected colour, and pair those counts with vision; report which state was driven. Never collapse a tested state with an untested sibling branch into one "device-verified" label: name the exercised branch and explicitly mark the other unverified. For a timed pending state, capture during the window and again after expiry, then reconcile visible values against labels and status rows on every screen showing the object; seeded demo values can reappear after the deadline while the feed label still says No data. Treat branch proof as state-first: a colour count corroborates state, it does not establish a pending branch, because fallback and muted colours can look alike and a shared icon expression must not be counted unless exercised. For timed states, set the emulator teardown timer beyond the longest wait plus capture and verification buffer; validate the capture elapsed time against the deadline before sealing and discard early frames even if the final state looks similar. After opening a detail view from a card, assert the detail header names the intended object: a stale selector can land on another object, so a frame whose title does not match is invalid evidence.
9. Generate `manifest.json`, append `events.ndjson`, hash every artifact, and write `report.md` from the sealed manifest. See `references/evidence-bundle.md` for the manifest schema and sealing checks: hash every screenshot, reject duplicate captures passed off as different states, index every evidence file except the manifest itself, and record the report hash and cleanup record. A missing artifact, unresolved report reference, lock violation, redaction failure, or runner error is not a pass.
10. Clean up under the lease. Stop only an emulator booted by this run; do not clear shared state or shut down a pre-existing device without approval. Revert any QA-only edit to the gitignored generated manifest, stop fixture services and containers, remove scratch credential files, record the cleanup result in the evidence dir, release the lease, and verify no active task remains.
11. Delegate confirmed defects to engineering with exact reproduction steps and evidence paths. Retest only after the fix is built.

## Two emulators at once (concurrency QA)

Use when the scenario itself is two devices acting simultaneously (parallel installs, cross-device isolation, two-process lifecycles).

1. Never share one AVD's userdata between two live instances. Multi-instance of the SAME AVD requires `-read-only` on ALL instances, so the working route is a cloned AVD: copy the AVD dir + `config.ini` to `<name>_qa2` and boot it on port 5556. Assert the original `config.ini` md5 is unchanged afterwards.
2. Give each emulator its own scope so the worker cgroup cannot reap it:
   `systemd-run --user --scope --property=MemoryMax=4G --unit=qa-emu-5554 <sdk>/emulator/emulator -avd Pixel_8_API_34 -port 5554 -no-window ...` and the same for `-avd Pixel_8_API_34_qa2 -port 5556`. Never boot two emulators in one scope.
3. Arm a teardown timer before starting instance 2: `systemd-run --user --on-active=<n>min --unit=qa-teardown ...` running `adb -s 5554 emu kill; adb -s 5556 emu kill`, so a dead session cannot leak emulators.
4. Per-serial leases: separate lock files with `flock -n` on each serial; a second writer on the SAME serial must fail to acquire. Every adb command carries `-s <serial>`; assert the log holds zero adb calls without `-s`.
5. Launch selector is the short `.MainActivity` form, never `com.pkg.MainActivity`; agent-device double-prefixes the package and the activity lookup fails.
6. Run distinct-package installs in parallel with shell background jobs (`adb -s 5554 install -r a.apk & adb -s 5556 install -r b.apk & wait`), then assert cross-device isolation: `adb -s 5556 shell pm list packages | grep <pkg_a>` is empty and the reverse also.
7. Service-only APKs (accessibility helpers, no launcher activity) cannot be validated via a launcher activity. Verify with `adb -s <serial> shell settings put secure enabled_accessibility_services <pkg>/<service>`, then `pidof <pkg>` and `dumpsys` ServiceRecord; anything you cannot prove stays `unverified`.
8. Teardown: kill both emulators, assert `adb devices` shows 0 devices and `pgrep -c qemu-system` is 0, and record the final `du` of both AVD dirs. State the scope honestly: same-host emulator concurrency is NOT physical devices and NOT two writers on one serial.

## Safety

- Keep device tools in the QA profile. Do not add them to finance, trading, sales, or unrelated profiles.
- Keep ARTEMIS MCP disabled by default. If ARTEMIS is approved, use it as the sole automation owner for that device during the run.
- `trust: untrusted` and tool include filters are defense-in-depth; they are not a shell sandbox.
- Redact passwords, tokens, account identifiers, and sensitive screen content before sharing evidence.
- Never report a pass from a successful command alone. The real app behavior and evidence bundle must pass.

## Verification

A run passes only when all required scenarios pass, no blocker/critical finding remains, cleanup is recorded, the lock is released, and the sealed manifest's event hash matches `events.ndjson`. Any unexecuted gate is `unverified`, never passed by inference.

## Pitfalls

- `agent-device` and ARTEMIS use separate locks; Hermes must serialize them externally.
- `open` in agent-device 0.22 returns an initial snapshot; avoid redundant snapshot calls unless the next target is missing.
- Refs become stale after UI mutation. Prefer the newest settled diff.
- `snapshot -i` exposes interactive nodes only. A modal's static validation error TextView can be absent from it even while the screen shows the error; assert the validation copy from a full snapshot or UI dump before reworking the modal or calling it an app defect.
- Maestro is optional and must come from its official release, not the unrelated npm package named `maestro`.
- Appium is deferred unless an existing WebDriver requirement justifies its extra server and device instrumentation.
- The emulator is OOM-killed inside the Hermes worker cgroup; boot it in a `systemd-run --user --scope` unit. Two emulators on distinct serials work fine in separate scopes; do not conclude that concurrency is impossible.
- A fully qualified launch activity makes agent-device fail with activity-not-found; pass `.MainActivity` only.
- A service-only APK (no launcher activity) checked via a launcher-activity probe is a harness artifact, not an app failure; re-verify via `enabled_accessibility_services` + `pidof` and label the launcher sub-check inapplicable rather than failing the gate.
- Release manifest cleartext permission is separate from debug. A debug manifest with `android:usesCleartextTraffic="true"` does not make a release APK allow local HTTP; inspect the merged release manifest or network security config, not the source debug manifest.
- Generated `android/` directories are often gitignored. A QA-only manifest or API-URL change there is acceptable when recorded in the run report; it is not a repo change. Verify the rebuilt bundle actually contains the intended API URL, and check installed package metadata, because a stale prebuilt APK can point at another host or omit the URL entirely.
- A new APK timestamp is not proof of a JS rebuild. Delete stale generated `index.android.bundle` files under the gitignored Android tree, rebuild, and confirm the bundle SHA-256 changed before reinstalling.
- Screenshots taken during a transition can be byte-identical to the next screen, and a scroll that does nothing duplicates the previous frame. Hash every PNG before sealing; if two filenames share a SHA-256, delete one and fix the label instead of reporting it as evidence for another state.
- When a 4G emulator scope is near its ceiling, stop the emulator while a release build runs in its own scope and boot it again after; restarting a large AVD is cheaper than recovering from an OOM kill.
- agent-device refs from a full accessibility snapshot are outside the interactive ref namespace; resolve controls such as Skip tour or Done from a fresh interactive snapshot before tapping.
- React Native tab bars can expose a tab as a plain View rather than a Button; a role=button selector will not match. Resolve the tab by visible label from the latest interactive snapshot.
- Treat a pre-classification frame name as a hypothesis: confirm the state's branch from live labels and the source predicate, then rename any frame whose name claims a different state before sealing.
- A teardown timer shorter than a timed wait cuts the emulator off before the deadline; the resulting frame is discarded, never relabelled as post-deadline evidence. Budget the timer from the deadline itself.
- A detail screen opened from a stale card ref can show the wrong object; verify the header, reopen from a fresh interactive snapshot, and discard misattributed frames.
- Expo config introspection showing a permission under `blockedPermissions` is not manifest proof: check the merged manifest and `dumpsys package`. A `tools:node="remove"` node can remain, and an untracked generated Android tree may mean no clean prebuild was run.
