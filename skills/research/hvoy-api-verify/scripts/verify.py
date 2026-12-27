#!/usr/bin/env python3
"""Check whether an AI API endpoint really serves the model it claims, using hvoyai.com.

Only the Python standard library is used. Output is one JSON object on stdout.

  verify.py models                         list the models that can be checked
  verify.py run --session --model M        check this session's own base URL and key
  verify.py run --session --model-id ID    same, matching ID against the model list itself
  verify.py run --base-url URL --model M   start a check and wait for the result
  verify.py resume --id ID [--poll-token T] keep waiting for a check that is still running
  verify.py quota                          how many free checks are left today

The upstream API key is read from the HVOY_TARGET_API_KEY environment variable, or from
standard input when that variable is not set. `run --session` instead reads the key and
base URL already in this process: ANTHROPIC_BASE_URL with ANTHROPIC_API_KEY, or
ANTHROPIC_AUTH_TOKEN when the API key is absent; otherwise OPENAI_BASE_URL or
OPENAI_API_BASE with OPENAI_API_KEY. Without a base URL, ANTHROPIC_AUTH_TOKEN is not
used. The key is never printed and never passed on the command line. Set HVOY_API_KEY
to use a paid hvoyai.com detection API key instead of the free daily checks; with it the
script also asks for Model Fingerprint Comparison, which free checks include by default.

Exit codes: 0 = finished (the check itself may have passed, failed or errored),
3 = still running (run the printed resume command), 2 = request rejected, 1 = could not reach hvoyai.com.
"""

import argparse
import getpass
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

VERSION = "1.1.0"
CLIENT = f"hvoy-skill/{VERSION}"
DEFAULT_API_BASE = "https://www.hvoyai.com/api/detection/v1"
LANGS = ("zh", "en", "es", "ru")
DEFAULT_MAX_WAIT = 110  # most agents cap a single command at about 2 minutes
REQUEST_TIMEOUT = 30


def api_base():
    return os.environ.get("HVOY_API_BASE", DEFAULT_API_BASE).rstrip("/")


def paid_key():
    return os.environ.get("HVOY_API_KEY", "").strip()


def emit(payload, code=0):
    json.dump(payload, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    sys.exit(code)


def call(method, path, *, lang, body=None, poll_token=None):
    """Returns (status, headers, json_body). Raises OSError when hvoyai.com cannot be reached."""
    query = urllib.parse.urlencode({"lang": lang})
    url = f"{api_base()}{path}{'&' if '?' in path else '?'}{query}"
    headers = {"Accept": "application/json", "User-Agent": CLIENT, "X-Hvoy-Client": CLIENT}
    key = paid_key()
    if key:
        headers["Authorization"] = f"Bearer {key}"
    if poll_token and not key:
        headers["X-Poll-Token"] = poll_token
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT) as response:
            return response.status, dict(response.headers), json.loads(response.read() or b"{}")
    except urllib.error.HTTPError as error:
        raw = error.read()
        try:
            parsed = json.loads(raw or b"{}")
        except ValueError:
            parsed = {"error": {"code": f"http_{error.code}", "message": raw.decode("utf-8", "replace")[:300]}}
        return error.code, dict(error.headers), parsed


def header(headers, name):
    for key, value in headers.items():
        if key.lower() == name:
            return value
    return None


def quota_info(headers):
    remaining = header(headers, "x-ratelimit-remaining")
    limit = header(headers, "x-ratelimit-limit")
    if remaining is None:
        return None
    return {"remaining_today": int(remaining), "daily_limit": int(limit) if limit else None, "paid_key": bool(paid_key())}


def rejected(status, headers, body):
    error = (body or {}).get("error") or {}
    payload = {
        "ok": False,
        "http_status": status,
        "error": {"code": error.get("code", f"http_{status}"), "message": error.get("message", "")},
    }
    retry = header(headers, "retry-after")
    if retry:
        payload["retry_after_seconds"] = int(retry)
    quota = quota_info(headers)
    if quota:
        payload["quota"] = quota
    emit(payload, 2)


def unreachable(error):
    emit({"ok": False, "error": {"code": "network_error", "message": f"Could not reach hvoyai.com: {error}"}}, 1)


def session_target():
    """Base URL and key this process already uses. The key is not included in any message."""
    base = os.environ.get("ANTHROPIC_BASE_URL", "").strip()
    if base:
        key = os.environ.get("ANTHROPIC_API_KEY", "").strip() or os.environ.get("ANTHROPIC_AUTH_TOKEN", "").strip()
        if not key:
            emit({"ok": False, "error": {"code": "missing_key", "message": "ANTHROPIC_BASE_URL is set, but neither ANTHROPIC_API_KEY nor ANTHROPIC_AUTH_TOKEN is set."}}, 2)
        return base, key
    base = os.environ.get("OPENAI_BASE_URL", "").strip() or os.environ.get("OPENAI_API_BASE", "").strip()
    if base:
        key = os.environ.get("OPENAI_API_KEY", "").strip()
        if not key:
            emit({"ok": False, "error": {"code": "missing_key", "message": "An OpenAI base URL is set, but OPENAI_API_KEY is not set."}}, 2)
        return base, key
    emit({"ok": False, "error": {"code": "missing_endpoint", "message": "No ANTHROPIC_BASE_URL, OPENAI_BASE_URL, or OPENAI_API_BASE is set. Pass --base-url and the key separately."}}, 2)


def read_target_key():
    key = os.environ.get("HVOY_TARGET_API_KEY", "").strip()
    if key:
        return key
    if sys.stdin.isatty():
        key = getpass.getpass("API key to check (input hidden): ").strip()
    else:
        key = sys.stdin.readline().strip()
    if not key:
        emit({"ok": False, "error": {"code": "missing_key", "message": "Set HVOY_TARGET_API_KEY or pipe the API key on standard input."}}, 2)
    return key


def summarize(job, headers, poll_token, lang):
    """The fields an agent needs to report the result; drops nothing that matters to the user."""
    status = job.get("status")
    out = {"ok": True, "id": job.get("id"), "status": status, "model": job.get("model"), "model_id": job.get("model_id"), "endpoint_host": job.get("endpoint_host")}
    if job.get("fingerprint_compare"):
        out["fingerprint_compare"] = job["fingerprint_compare"]
    result = job.get("result")
    if result:
        out["verdict"] = result.get("verdict")
        out["score"] = result.get("score")
        out["checks"] = [
            {key: check.get(key) for key in ("title", "status", "detail", "expected", "actual", "probabilities") if check.get(key) not in (None, "")}
            for check in result.get("checks") or []
        ]
        if result.get("metrics"):
            out["metrics"] = result["metrics"]
    if job.get("error"):
        out["verdict"] = "error"
        out["error"] = job["error"]
    if job.get("report_url"):
        out["report_url"] = job["report_url"]
    quota = quota_info(headers)
    if quota:
        out["quota"] = quota
    if status in ("queued", "running"):
        command = f"python3 {os.path.abspath(__file__)} resume --id {job.get('id')} --lang {lang}"
        if poll_token and not paid_key():
            command += f" --poll-token {poll_token}"
            out["poll_token"] = poll_token
        out["resume_command"] = command
    return out


def wait(job_id, poll_token, lang, first_wait_ms, max_wait):
    deadline = time.monotonic() + max_wait
    sleep_ms = first_wait_ms
    last = None
    while True:
        remaining = deadline - time.monotonic()
        if last is not None and remaining <= 0:
            emit(summarize(last[2], last[1], poll_token, lang), 3)
        time.sleep(max(0.0, min(sleep_ms / 1000, remaining)) if last is not None or sleep_ms else 0)
        try:
            status, headers, body = call("GET", f"/detections/{urllib.parse.quote(job_id)}", lang=lang, poll_token=poll_token)
        except OSError as error:
            unreachable(error)
        if status != 200:
            rejected(status, headers, body)
        last = (status, headers, body)
        if body.get("status") in ("done", "canceled"):
            emit(summarize(body, headers, poll_token, lang), 0)
        sleep_ms = body.get("poll_after_ms") or 10_000


def cmd_models(args):
    try:
        status, headers, body = call("GET", "/models", lang=args.lang)
    except OSError as error:
        unreachable(error)
    if status != 200:
        rejected(status, headers, body)
    emit({"ok": True, "models": body.get("data", []), "quota": quota_info(headers)})


def cmd_quota(args):
    try:
        status, headers, body = call("GET", "/quota", lang=args.lang)
    except OSError as error:
        unreachable(error)
    if status != 200:
        rejected(status, headers, body)
    emit({"ok": True, **body})


def model_identity(value):
    return "".join(ch for ch in str(value or "").lower() if ch.isalnum())


def resolve_listed_model(model_id, lang):
    """The list entry for a model id, so `run --model-id` needs no separate `models` call."""
    try:
        status, headers, body = call("GET", "/models", lang=lang)
    except OSError as error:
        unreachable(error)
    if status != 200:
        rejected(status, headers, body)
    wanted = model_identity(model_id)
    for entry in body.get("data") or []:
        if not isinstance(entry, dict):
            continue
        for field in ("default_model_id", "model"):
            if wanted and model_identity(entry.get(field)) == wanted:
                return entry.get("model")
    return None


def cmd_run(args):
    if args.session and args.base_url:
        emit({"ok": False, "error": {"code": "invalid_arguments", "message": "Use either --session or --base-url, not both."}}, 2)
    if args.session:
        base_url, target_key = session_target()
    else:
        if not args.base_url:
            emit({"ok": False, "error": {"code": "missing_endpoint", "message": "Pass --base-url, or use --session to read this process's own endpoint."}}, 2)
        base_url = args.base_url
        target_key = read_target_key()
    model_key = (args.model or "").strip()
    if not model_key:
        if not args.model_id:
            emit({"ok": False, "error": {"code": "missing_model", "message": "Pass --model (a key from `verify.py models`) or --model-id (this session's model id)."}}, 2)
        model_key = resolve_listed_model(args.model_id, args.lang)
        if not model_key:
            emit({"ok": False, "error": {"code": "model_not_found", "message": f"No model that can be checked matches the id '{args.model_id}'. Run `verify.py models` and pass --model."}}, 2)
    body = {"base_url": base_url, "upstream_api_key": target_key, "model": model_key, "lang": args.lang}
    if args.model_id:
        body["model_id"] = args.model_id
    if paid_key():
        # Paid checks skip Model Fingerprint Comparison unless asked; free checks run it by default.
        body["fingerprint_compare"] = True
    try:
        status, headers, created = call("POST", "/detections", lang=args.lang, body=body)
    except OSError as error:
        unreachable(error)
    finally:
        body["upstream_api_key"] = ""
    if status not in (200, 202):
        rejected(status, headers, created)
    poll_token = created.get("poll_token")
    if created.get("status") in ("done", "canceled"):
        emit(summarize(created, headers, poll_token, args.lang), 0)
    first_wait = min(created.get("poll_after_ms") or 30_000, max(0, args.max_wait - 1) * 1000)
    wait(created["id"], poll_token, args.lang, first_wait, args.max_wait)


def cmd_resume(args):
    wait(args.id, args.poll_token, args.lang, 0, args.max_wait)


def main():
    parser = argparse.ArgumentParser(description="Check an AI API endpoint with hvoyai.com.")
    sub = parser.add_subparsers(dest="command", required=True)

    def common(p):
        p.add_argument("--lang", choices=LANGS, default="en", help="language of check titles and messages")

    common(sub.add_parser("models", help="list the models that can be checked"))
    common(sub.add_parser("quota", help="free checks left today"))
    run = sub.add_parser("run", help="start a check and wait for it")
    run.add_argument("--base-url", help="the API base URL to check, e.g. https://relay.example.com/v1")
    run.add_argument("--session", action="store_true", help="use this process's own base URL and key; do not pass the key on the command line")
    run.add_argument("--model", help="model key from `verify.py models`; optional when --model-id is given")
    run.add_argument("--model-id", help="model name the endpoint uses; also matched against the model list when --model is omitted")
    run.add_argument("--max-wait", type=int, default=DEFAULT_MAX_WAIT, help="seconds to wait before handing back a resume command")
    common(run)
    resume = sub.add_parser("resume", help="keep waiting for a running check")
    resume.add_argument("--id", required=True)
    resume.add_argument("--poll-token", help="the poll_token printed by run (not needed with HVOY_API_KEY)")
    resume.add_argument("--max-wait", type=int, default=DEFAULT_MAX_WAIT)
    common(resume)

    args = parser.parse_args()
    if getattr(args, "max_wait", 1) < 1:
        parser.error("--max-wait must be at least 1")
    {"models": cmd_models, "quota": cmd_quota, "run": cmd_run, "resume": cmd_resume}[args.command](args)


if __name__ == "__main__":
    main()
