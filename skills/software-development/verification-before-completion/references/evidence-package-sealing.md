# Evidence Package Sealing

Use when a QA, audit, or security run has produced screenshots, logs, JSON, and a report that will be committed and cited in a PR. Seal the bundle before staging; re-verify after every correction.

## 1. Freeze the file set

- Decide the required evidence filenames and the manifest path before hashing anything. Every run-scoped file must be explicit; do not let `*` collect stray `snap-*.json` files.
- Keep raw logs as `.txt` when `*.log` is gitignored. If a required file is ignored, fix the packaging or prove an explicit narrow exception; never assume `git add` included it.
- If the manifest pins immutable inputs (tested APK, existing sealed report), record those hashes as separate fields. Keep mutable reports out of the pin set unless you commit to refreshing the pin after every correction.
- Make all report wording corrections BEFORE generating the manifest. If a pinned report is corrected later, update only its pin, then re-validate every evidence hash and every pinned-input hash in the same commit.

## 2. Build the manifest with assertions

Generate the manifest from the exact files on disk and assert against an expected set, never against a glob alone:

```python
from pathlib import Path
import hashlib, json

ev = Path("docs/qa/evidence/<run-id>")
expected = {
    "01-intro.png", "02-home.png", "api-server.txt",
    "probe.json", "result.json", "README.md", "cleanup.txt",
}
manifest = ev / "manifest.json"
files = sorted(p for p in ev.iterdir() if p.is_file() and p != manifest)
assert {p.name for p in files} == expected, sorted({p.name for p in files} ^ expected)
assert not any(p.suffix == ".log" for p in files)
pngs = [p for p in files if p.suffix == ".png"]
assert len({hashlib.sha256(p.read_bytes()).hexdigest() for p in pngs}) == len(pngs)

entries = [
    {"name": p.name, "path": str(p.relative_to(ev.parents[2])),
     "bytes": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
    for p in files
]
meta = {"run_id": "<run-id>", "indexed_files": len(entries), "files": entries}
manifest.write_text(json.dumps(meta, indent=2) + "\n")
assert len(json.loads(manifest.read_text())["files"]) == len(expected)
assert len(list(ev.iterdir())) == len(expected) + 1
```

After writing, reload the manifest and recompute every file hash. If the manifest pins a report, assert `sha256(report)` equals the pin.

## 3. Gates before staging

1. **Expected worktree state.** Check `git status --porcelain=v1` against the exact paths you are about to stage. Any extra modified or untracked file is a stop-and-inspect item.
2. **Real ignore check.** Use `git check-ignore -v` with every evidence path; assert return code `1` and empty stdout/stderr means no ignore rule matched. Do NOT use `git status --ignored --short` as a boolean: it lists ordinary untracked directories as `??`. Treat any return code other than `1`, or nonempty stderr, as a scan error, not clean.

```python
import subprocess
proc = subprocess.run(["git", "check-ignore", "-v", *map(str, files)],
                      capture_output=True, text=True)
assert proc.returncode == 1 and not proc.stdout.strip() and not proc.stderr.strip(), (
    proc.returncode, proc.stdout, proc.stderr)
```

3. **Secret and PII screen.** Screen text files (`.md`, `.txt`, `.json`) with broad patterns (`postgresql://`, `redis://`, `eyJ`, `Bearer `, `sk-`, `ghp_`, private-key markers, real email domains). Allow synthetic addresses only on reserved domains such as `example.com`. Scan compressed screenshots only for exact test-credential literals; a short token such as `sk-` matches random PNG bytes and produces false failures. Print the filename and rule name on failure, never the matched value.
4. **Prior evidence unchanged.** When sealing a new run beside previously sealed evidence, run `git diff --quiet <old-head> -- <old-evidence-paths> <sealed-report>` before staging; nonzero means you altered an earlier deliverable.
5. **Stage explicitly and inspect the index.** `git add` each authored path or the evidence directory by name. Assert `git diff --cached --name-only` has the expected count and paths. A directory `git add` hides extra files.
6. **Whitespace gate.** Run `git diff --cached --check -- <authored markdown and text>` only; raw captured logs can legitimately contain trailing spaces and would block the commit. Do not drop whitespace checking on authored docs.
7. **Commit and re-read from the commit.** After committing, check `git show HEAD:<manifest>` hashes against `git show HEAD:<report>` and assert `git status --porcelain=v1 --branch` shows a clean branch.

## 4. Push and verify the PR contains the files

- Save remote heads before push, dry-run, then push explicit refspecs. A fork often needs both the QA branch and the PR head branch fast-forwarded:
  `git push fork refs/heads/qa:refs/heads/qa refs/heads/qa:refs/heads/pr-branch`.
- Compare `git rev-parse HEAD` to full SHAs from `git ls-remote fork refs/heads/qa refs/heads/pr-branch`; both must match.
- Check the PR object: `gh pr view <n> --repo OWNER/REPO --json state,headRefOid,changedFiles,mergeable,mergeStateStatus`. Assert `state == OPEN` and `headRefOid == local HEAD`. `mergeable` can be `UNKNOWN` immediately after a push; poll briefly until it settles. `changedFiles` can lag too; print it, do not gate on an exact total.
- Assert required filenames with the paginated files endpoint, not the default first page:
  `gh api --paginate repos/OWNER/REPO/pulls/<n>/files --jq '.[].filename'`.
  The first page can cap at 100 files and make new evidence look absent.
- Push success is not CI success. If hosted runs fail before any step with an account billing annotation, record that as a blocked external platform issue; do not call the workflow green.

## 5. Claim discipline and cleanup

- Before a report says a feature or path is absent, grep the source for the branch AND check dependencies separately. A missing dependency (for example, no camera package) does not prove the UI path does not exist: a screen may render bundled sample artwork and advance with demo data. Write "not exercised" or "simulated screen, not tested", not "does not exist".
- Keep coverage rows honest: do not put a device-exercised flow in a "server-covered only" list; if a UI rejection can come from rate limiting or a DB lock, state both observations and which probe isolated which.
- After sealing, remove scratch env files and helper scripts that contain test credential literals; scan scratch and run-state directories for those exact literals and delete only those files. Do not delete the sealed evidence or raw results.
- Confirm teardown separately (no emulator, API listener, containers, or failed unit left active) and mention what remains.

## Pitfalls that wasted a round

- Using `git status --ignored --short` as an ignore assertion; it prints `??` for untracked directories.
- Grepping PNGs for a short token like `sk-`; compressed bytes false-positive. Use exact credential literals for binary files.
- Asserting `changedFiles` equals a computed total after push; wait for the PR object to settle and verify required paths via `--paginate`.
- Writing "no QR path exists" from `package.json` alone; source had a simulated scanner screen.
- Editing a report after its hash was pinned in the manifest without refreshing the pin and rehashing the bundle.
- Letting a global `git diff --cached --check` fail on raw log files and then dropping the gate; scope it to authored docs instead.
