---
name: safe-process-kill
description: Use when killing a dev server or background process.
---

# Killing processes by pattern without killing the caller

## The bug

`pkill -f "vite preview"` matches **its own command line**, because that line
contains the words `vite preview`. pkill signals the first match it finds, which
is the shell running it. The caller dies with **exit -15 (SIGTERM)** and every
command after the kill in that same shell never runs.

Symptom that gets misdiagnosed: background jobs "always fail". They are not
failing, they are being shot before they can report. Any tool result showing
`exit_code: -15` on a command containing `pkill` is showing this bug.

Reproduce in one line:

```bash
bash -c 'pkill -f "sleep 999"; echo REACHED'   # prints nothing, exit -15
```

## The fix

Use `~/.hermes/scripts/safe-kill.sh "<pattern>" [signal]`. It defends in three
independent ways, because each alone has a hole:

1. The pattern cannot match its own text: `vite` becomes `[v]ite` (a bracket
expression matching one character), so no command line containing the literal
word matches.
2. PIDs in the script's ancestry are excluded by PID, which covers the common
case where the *caller's* command line also contains the pattern word.
3. Non-interactive shells (`bash`, `sh`, `dash`, `zsh`) are skipped entirely —
they are wrappers, and killing one takes the caller with it.

```bash
~/.hermes/scripts/safe-kill.sh "vite preview"      # TERM, then KILL if needed
~/.hermes/scripts/safe-kill.sh "chrome --headless" 9
```

Verified end to end: server up (HTTP 200) -> safe-kill reports and kills it ->
**exit 0** -> the next command in the same shell runs -> server gone.

## Why not pkill -o / --older / -n

`-o` (oldest) kills the server but not its children; `-n` (newest) is usually the
caller itself. Neither is reliable because match order is by pid, not by role.
The bracket trick plus the ancestry check is the only version that is correct
regardless of ordering.

## Prefer a pidfile when one exists

`kill "$(cat pidfile)"` cannot self-match. Prefer it for systemd units, vite and
most dev servers.

## Second trap: long test suites under a tool timeout

A suite that takes 330s+ against a 420s tool ceiling is a background "failure"
waiting to happen: a slow run gets killed mid-flight and looks like a broken job.
Measure it (`/usr/bin/time -f "TOTAL=%e" node scripts/qa.mjs`), then reduce the
poll intervals rather than raising the ceiling. 334s -> 242s in one change.
