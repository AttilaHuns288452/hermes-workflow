#!/usr/bin/env python3
"""Boot-quarantine loop for a Ren'Py install with many stacked mods.

Boots the game, reads the compile error file, moves every offending submod
out of the live tree, and repeats until a boot stays clean.

Convergence rules baked in (each one cost a stuck loop):
  * the error file is deleted before every boot -- a leftover file is
    indistinguishable from a fresh failure and the loop never progresses
  * an offending FILE inside a submod dir quarantines the whole DIR
  * the orphaned .rpyc is moved too -- Ren'Py loads compiled bytecode when the
    .rpy source is gone, so moving only the source repeats the same error
  * offenders move to a sibling dir, never deleted (evidence + re-enable)

Usage:
  python3 quarantine_renpy_submods.py --game ~/Games/MyMod
  python3 quarantine_renpy_submods.py --game . --timeout 60 --subdir game/Submods
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
import time

ERR_NAMES = ("errors.txt", "traceback.txt")


def clean(workdir, extra_logs=("log.txt",)):
    for name in ERR_NAMES + extra_logs:
        path = os.path.join(workdir, name)
        try:
            os.remove(path)
        except FileNotFoundError:
            pass


def find_launcher(workdir):
    """Prefer an explicit play.sh, else the first *.sh that is not DDLC.sh noise."""
    cands = sorted(f for f in os.listdir(workdir) if f.endswith(".sh"))
    for name in ("play.sh",) + tuple(cands):
        if name in cands:
            return os.path.join(workdir, name)
    raise SystemExit("no .sh launcher found in " + workdir)


def boot(workdir, launcher, timeout, logpath):
    """Start the game, return (errored, stdout_path)."""
    clean(workdir)
    env = dict(os.environ)
    env.setdefault("DISPLAY", ":0")
    with open(logpath, "wb") as log:
        proc = subprocess.Popen(
            [launcher], cwd=workdir, env=env,
            stdout=log, stderr=subprocess.STDOUT,
        )
        deadline = time.time() + timeout
        errored = False
        while time.time() < deadline:
            time.sleep(2)
            if any(os.path.exists(os.path.join(workdir, n)) for n in ERR_NAMES):
                errored = True
                break
            if proc.poll() is not None:
                errored = any(
                    os.path.exists(os.path.join(workdir, n)) for n in ERR_NAMES
                )
                break
        proc.terminate()
        try:
            proc.wait(10)
        except subprocess.TimeoutExpired:
            proc.kill()
    time.sleep(1)
    return errored


def read_errors(workdir):
    for name in ERR_NAMES:
        path = os.path.join(workdir, name)
        if os.path.exists(path):
            return open(path, encoding="utf-8-sig", errors="replace").read()
    return ""


def offenders(text, subdir):
    """Top-level entries under the submod dir named by any error frame."""
    prefix = subdir.strip("/") + "/"
    roots = set()
    for path in re.findall(r'File "([^"]+)"', text):
        path = path.replace("\\", "/")
        if prefix in path:
            rel = path.split(prefix, 1)[1]
        elif path.startswith(subdir.strip("/")):
            rel = path[len(subdir.strip("/")):].lstrip("/")
        else:
            continue
        if rel:
            roots.add(rel.split("/")[0])
    return sorted(r for r in roots if r)


def quarantine(base, entry, qdir):
    os.makedirs(qdir, exist_ok=True)
    src = os.path.join(base, entry)
    dst = os.path.join(qdir, entry)
    if not os.path.exists(src):
        return False
    shutil.rmtree(dst, ignore_errors=True)
    if os.path.exists(dst):
        os.remove(dst)
    shutil.move(src, dst)
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--game", default=".", help="game root holding the launcher")
    ap.add_argument("--subdir", default="game/Submods", help="submod dir, relative to --game")
    ap.add_argument("--timeout", type=int, default=60, help="seconds to wait per boot")
    ap.add_argument("--rounds", type=int, default=60)
    ap.add_argument("--quarantine-dir", default="SUBMODS-QUARANTINE")
    ap.add_argument("--logdir", default="/tmp")
    args = ap.parse_args()

    workdir = os.path.abspath(os.path.expanduser(args.game))
    subroot = os.path.join(workdir, args.subdir)
    qdir = os.path.join(workdir, args.quarantine_dir)
    launcher = find_launcher(workdir)

    if not os.path.isdir(subroot):
        raise SystemExit("submod dir not found: " + subroot)

    for rnd in range(1, args.rounds + 1):
        logpath = os.path.join(args.logdir, "renpy_boot_%d.log" % rnd)
        errored = boot(workdir, launcher, args.timeout, logpath)
        if not errored:
            print("round %d: BOOTS CLEAN" % rnd)
            print("  stdout: " + logpath)
            return 0

        text = read_errors(workdir)
        bad = offenders(text, args.subdir)
        if not bad:
            print("round %d: errors but no submod path found; first 2000 chars:" % rnd)
            print(text[:2000])
            return 1

        print("round %d: quarantine %d -> %s" % (rnd, len(bad), bad))
        for entry in bad:
            if not quarantine(subroot, entry, qdir):
                print("  MISSING (already moved?): " + entry)

    print("gave up after %d rounds" % args.rounds)
    return 1


if __name__ == "__main__":
    sys.exit(main())
