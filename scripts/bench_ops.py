#!/usr/bin/env python3
"""Operational benchmark for this Hermes install: 12 task classes, one run each.

Measures what the install actually completes, not what a model says about itself.
Each task is a real `hermes -z` one-shot; telemetry (tokens, tool calls, model)
is read back from state.db, never trusted from stdout. Grading is computed by
this script: exact match, required substrings, or an executed check.

Usage:
  python3 bench_ops.py run [--only id,id] [--timeout 300]
  python3 bench_ops.py selfcheck
Results append to ~/.hermes/bench/ops_<label>.jsonl
"""
import json, os, re, subprocess, sqlite3, sys, time

HOME = os.path.expanduser("~")
DB = f"{HOME}/.hermes/state.db"
OUTDIR = f"{HOME}/.hermes/bench"
WORKROOT = f"{HOME}/.hermes/cache/scratch/bench_ops"
CONFIG = f"{HOME}/.hermes/config.yaml"
REPO = f"{HOME}/.hermes/hermes-agent"


def sh(*cmd, cwd=None, timeout=60):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)


def fresh(task_id):
    d = f"{WORKROOT}/{task_id}"
    os.makedirs(d, exist_ok=True)
    return d


def check_contains(required):
    def fn(session, text, wd):
        low = text.lower()
        missing = [r for r in required if r.lower() not in low]
        return (not missing), ("ok" if not missing else f"missing {missing}")
    return fn


def check_exact(expected):
    def fn(session, text, wd):
        got = (text or "").strip().strip(".").strip()
        return got == expected, f"got {got!r} want {expected!r}"
    return fn


def norm_num(s):
    """Strip thousands separators and unify minus signs before numeric matching."""
    return (s or "").replace(",", "").replace(" ", "").replace("−", "-").replace("–", "-")


def check_numbers(values):
    """All formatted numbers must appear; tolerant of commas and unicode minus."""
    def fn(session, text, wd):
        hay = norm_num(text)
        missing = [v for v in values if v not in hay]
        return (not missing), ("ok" if not missing else f"missing {missing}")
    return fn


def check_python(path, asserts):
    """Model wrote a file; we execute it here. Assertion lives in `asserts`."""
    def fn(session, text, wd):
        if not os.path.exists(path):
            return False, f"{path} not written"
        r = sh(sys.executable, "-c", asserts, cwd=os.path.dirname(path), timeout=30)
        return r.returncode == 0, (r.stderr.strip().splitlines() or ["ok"])[-1][:200]
    return fn


# ---------------------------------------------------------------- task builders
def make_tasks():
    """Each task builds its own fixture in a clean dir and returns a spec."""
    T = []

    # 1. simple reasoning
    T.append(dict(id="simple_reasoning", prompt="Compute 17*23+9. Reply with only the number.",
                  check=check_exact("400")))

    # 2. file inspection (expected count computed here)
    d = fresh("file_inspection")
    lines = [f"line {i}" + (" hermes" if i % 7 == 0 else "") for i in range(1, 50)]
    open(f"{d}/log.txt", "w").write("\n".join(lines) + "\n")
    want = str(sum(1 for l in lines if "hermes" in l))
    T.append(dict(id="file_inspection",
                  prompt=f"How many lines in {d}/log.txt contain the word hermes? Reply with only the number.",
                  check=check_exact(want)))

    # 3. documentation research (stable public doc fact)
    T.append(dict(id="doc_research",
                  prompt=("Read https://hermes-agent.nousresearch.com/docs/user-guide/sessions and answer: "
                          "which config key controls automatic pruning of old sessions? "
                          "Reply with only the dotted key name."),
                  check=check_contains(["auto_prune"])))

    # 4. multi-source research (one local repo doc, one web page)
    meta = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "META_PROMPT.md")
    T.append(dict(id="multi_source",
                  prompt=(f"Use two independent sources: {meta} "
                          "and https://hermes-agent.nousresearch.com/docs/user-guide/desktop. "
                          "Name one theme that appears in both, and state which source you took it from for each. "
                          "Two sentences max."),
                  # criterion comes from the prompt: a shared capability + attribution to both sources
                  check=lambda s, t, w: (lambda low: (
                      len(t or "") > 40 and ("meta" in low or "routing" in low or "decide" in low)
                      and ("doc" in low or "hermes-agent" in low),
                      "needs a shared theme plus attribution to both the repo doc and the docs"))((t or "").lower()),
                  ))

    # 5. codebase exploration (answer derived by grep, not by me)
    g = sh("grep", "-rln", "def _get_platform_tools", REPO, "--include=*.py", timeout=90)
    real = sorted(g.stdout.strip().splitlines())[0]
    rel = os.path.relpath(real, REPO)
    T.append(dict(id="codebase_exploration",
                  prompt=(f"In the repository at {REPO}, which file defines the function "
                          "_get_platform_tools? Reply with only the path relative to the repo root."),
                  check=check_contains([rel])))

    # 6. routine coding (executed)
    T.append(dict(id="routine_coding",
                  prompt=(f"Write {WORKROOT}/routine_coding/slugify.py exposing slugify(s): lowercase, "
                          "runs of non-alphanumerics become one hyphen, strip leading/trailing hyphens. "
                          "No external libraries. Nothing else."),
                  check=check_python(f"{WORKROOT}/routine_coding/slugify.py",
                                     "import slugify as m;"
                                     "assert m.slugify('Hello, World!')=='hello-world';"
                                     "assert m.slugify('  A__b  ').strip('-')=='a-b';"
                                     "assert m.slugify('x')=='x'")
                  ))

    # 7. complex debugging (broken fixture, failing test, model fixes it)
    d = fresh("complex_debugging")
    open(f"{d}/calc.py", "w").write(
        "def mean(xs):\n    return sum(xs) / len(xs) + 1\n\n"
        "def pct_change(a, b):\n    return (b - a) / a\n")
    open(f"{d}/check_calc.py", "w").write(
        "from calc import mean, pct_change\n"
        "assert mean([1,2,3])==2\n"
        "assert round(pct_change(100,110),4)==0.1\n"
        "assert pct_change(0,5)==0  # zero base must not raise\n"
        "print('pass')\n")
    T.append(dict(id="complex_debugging",
                  prompt=(f"{d}/calc.py has bugs. {d}/check_calc.py fails. Fix calc.py so "
                          f"`python3 check_calc.py` passes. Do not edit check_calc.py. Reply 'fixed' when done."),
                  check=lambda s, t, w, d=d: (lambda r: (r.returncode == 0, (r.stdout + r.stderr).strip()[-120:]))(
                      sh(sys.executable, "check_calc.py", cwd=d, timeout=30)),
                  ))

    # 8. multi-agent delegation (verified by child session, not the claim)
    d = fresh("delegation")
    open(f"{d}/a.md", "w").write("alpha\n" * 11)
    open(f"{d}/b.md", "w").write("beta\n" * 24)
    T.append(dict(id="delegation",
                  prompt=(f"Use the delegate_task tool with TWO parallel subtasks: first counts the lines in {d}/a.md, "
                          f"second counts the lines in {d}/b.md. Then state both counts."),
                  check=lambda s, t, w: (
                      ("11" in (t or "") and "24" in (t or "")
                       and sqlite3.connect(DB).execute(
                           "SELECT COUNT(*) FROM sessions WHERE parent_session_id=?", (s,)).fetchone()[0] >= 1),
                      "needs 11 and 24 plus a child session"),
                  ))

    # 9. financial analysis (deterministic CSV, expected computed here)
    import random
    d = fresh("financial")
    random.seed(7)
    px, p = [], [100.0]
    for _ in range(249):
        p.append(round(p[-1] * (1 + random.uniform(-0.02, 0.021)), 4))
        px.append(p[-1])
    open(f"{d}/prices.csv", "w").write("date,close\n" + "\n".join(
        f"2026-01-{i+1:03d},{v}" for i, v in enumerate(px)))
    peak, mdd = px[0], 0.0
    for v in px:
        peak = max(peak, v)
        mdd = min(mdd, (v - peak) / peak)
    total = (px[-1] / px[0] - 1)
    T.append(dict(id="financial_analysis",
                  prompt=(f"From {d}/prices.csv compute (1) total return over the whole series in percent "
                          "(first to last close) and (2) maximum drawdown in percent. "
                          "Round both to 2 decimals. Reply with both numbers labelled."),
                  check=check_numbers([f"{total*100:.2f}".lstrip("-"), f"{mdd*100:.2f}".lstrip("-")])))

    # 10. knowledge retrieval (durable memory)
    T.append(dict(id="knowledge_retrieval",
                  prompt=("Which absolute directory is the canonical clone of the hermes-workflow repo on this machine? "
                          "Reply with only the path."),
                  check=check_contains(["Documents/Projects/hermes-workflow"])))

    # 11. multi-step automation (filesystem outcome)
    d = fresh("automation")
    T.append(dict(id="automation",
                  prompt=(f"Create the directory {d}/out, put files a.txt=1, b.txt=2, c.txt=3 in it, "
                          f"then write {d}/out/sum.txt containing only the total. Reply 'done'."),
                  check=lambda s, t, w, d=d: (lambda ok: (ok, "files as specified" if ok else "layout wrong"))(
                      os.path.exists(f"{d}/out/sum.txt")
                      and open(f"{d}/out/sum.txt").read().strip() == "6"
                      and all(os.path.exists(f"{d}/out/{n}.txt") for n in "abc")),
                  ))

    # 12. error recovery (missing file, then find the real one)
    size = os.path.getsize(CONFIG)
    T.append(dict(id="error_recovery",
                  prompt=(f"Read {HOME}/.hermes/config.yaml.missing-backup. It does not exist; do not retry it. "
                          f"Then find this machine's live Hermes config file and report its size in bytes."),
                  check=check_numbers([str(size)])))

    return T


def last_assistant(sid):
    con = sqlite3.connect(DB)
    row = con.execute(
        "SELECT content FROM messages WHERE session_id=? AND role='assistant' AND length(content)>0 "
        "ORDER BY id DESC LIMIT 1", (sid,)).fetchone()
    return row[0] if row else ""


def run(only=None, timeout=300, label=None, model=None):
    os.makedirs(OUTDIR, exist_ok=True)
    os.makedirs(WORKROOT, exist_ok=True)
    label = label or (time.strftime("%Y%m%d-%H%M") + ("-" + model.replace("/", "_") if model else ""))
    out = f"{OUTDIR}/ops_{label}.jsonl"
    tasks = [t for t in make_tasks() if not only or t["id"] in only]
    with open(out, "w") as fh:
        for t in tasks:
            t0 = time.time()
            res = {"task": t["id"], "started": time.strftime("%Y-%m-%dT%H:%M:%S"), "ok": False}
            try:
                cmd = ["hermes", "-z", t["prompt"], "--yolo"] + (["-m", model] if model else [])
                p = subprocess.run(cmd, cwd=WORKROOT, capture_output=True, text=True, timeout=timeout)
                res["stdout_chars"] = len(p.stdout)
            except subprocess.TimeoutExpired:
                res["error"] = f"timeout {timeout}s"
            res["wall_s"] = round(time.time() - t0, 1)
            con = sqlite3.connect(DB)
            row = con.execute(
                "SELECT id, model, input_tokens, output_tokens, message_count, tool_call_count "
                "FROM sessions WHERE source='oneshot' AND started_at>=? ORDER BY started_at DESC LIMIT 1",
                (t0 - 2,)).fetchone()
            if not row:
                res["error"] = res.get("error", "no session row found")
            else:
                sid, model, it, ot, mc, tc = row
                text = last_assistant(sid)
                res.update(session=sid, model=model, input_tokens=it, output_tokens=ot,
                           messages=mc, tool_calls=tc, answer=(text or "")[:400])
                try:
                    ok, why = t["check"](sid, text, WORKROOT)
                except Exception as e:  # grading bug must be visible, not swallowed
                    ok, why = False, f"check error: {type(e).__name__}: {e}"
                res.update(ok=bool(ok), verdict=str(why)[:300])
            fh.write(json.dumps(res) + "\n")
            fh.flush()
            print(f"{'PASS' if res['ok'] else 'FAIL'} {res['task']:<22} {res['wall_s']:>6}s "
                  f"tok {res.get('input_tokens', 0)}/{res.get('output_tokens', 0)} "
                  f"tools {res.get('tool_calls', 0)}  {res.get('verdict', res.get('error', ''))}", flush=True)
    done = sum(1 for l in open(out) if json.loads(l)["ok"])
    print(f"\n{done}/{len(tasks)} passed -> {out}")
    return out


def selfcheck():
    assert check_exact("400")("", "400", "")[0]
    assert not check_exact("400")("", "401", "")[0]
    assert check_contains(["a", "b"])("", "A and b", "")[0]
    assert not check_contains(["a", "z"])("", "A and b", "")[0]
    d = fresh("selfcheck")
    open(f"{d}/good.py", "w").write("def f():\n return 1\n")
    assert check_python(f"{d}/good.py", "import good; assert good.f()==1")("", "", d)[0]
    assert not check_python(f"{d}/good.py", "import good; assert good.f()==2")("", "", d)[0]
    assert not check_python(f"{d}/absent.py", "pass")("", "", d)[0]
    assert check_numbers(["35575"])("", "35,575 bytes", "")[0]
    assert check_numbers(["-12.34"])("", "drawdown −12.34%", "")[0]
    assert not check_numbers(["6"])("", "total 7", "")[0]
    print("selfcheck ok")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    if cmd == "selfcheck":
        selfcheck()
    else:
        only = None
        if "--only" in sys.argv:
            only = set(sys.argv[sys.argv.index("--only") + 1].split(","))
        to = int(sys.argv[sys.argv.index("--timeout") + 1]) if "--timeout" in sys.argv else 300
        mdl = sys.argv[sys.argv.index("--model") + 1] if "--model" in sys.argv else None
        run(only=only, timeout=to, model=mdl)
