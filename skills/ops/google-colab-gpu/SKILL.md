---
name: google-colab-gpu
description: Use when a Python job needs >4GB GPU. Runs it on Colab.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [colab, gpu, offload, training, transcription, notebooks]
    related_skills: [ecosystem-runbook, whisper]
---

# Google Colab GPU offload

## When to Use

- A Python job needs more than the local 4GB RTX3050 VRAM (fine-tune, big parameter sweep, Whisper transcription, embedding batch, model eval).
- A heavy GPU job must not tie up the laptop, the 4GB worker cgroup, or the game's frames.
- Not for: live or latency-sensitive bots (runtime startup is tens of seconds), web/file work, or jobs that already finish locally.

Use a Google Colab runtime (free tier: 1x Tesla T4, 16GB VRAM, ~15GB RAM) for that work: fine-tunes, big parameter sweeps, Whisper transcription, embedding batches, model evals.

Not for: live or latency-sensitive bots (runtime startup is tens of seconds), web/file work, or jobs that already finish locally.

## Flow

1. `colab_doctor` — must be ready (OAuth client vars set, signed in, runtimes listed).
2. Write a resumable script (contract below) somewhere outside `~` and not inside `~/.hermes` (the plugin refuses both).
3. `colab_run {path, accelerator: "T4", name, timeout_minutes}` — returns a run id at once.
4. `colab_status` / `colab_logs` to follow; `colab_cancel` / `colab_resume` when needed; `colab_runtimes` / `colab_release_runtime` to free runtimes.
5. Outputs land in `<code dir>/colab_runs/<run id>/outputs/` (or `output_dir`).

## Resumable script contract

- Write results and checkpoints to `os.environ.get("HERMES_COLAB_OUTPUT_DIR", "outputs")`.
- If Colab reclaims the VM the supervisor retries on a fresh runtime with the synced outputs restored and `HERMES_COLAB_RESUME=1` set: load the last checkpoint/state when that is `1`.
- Print `HERMES_PROGRESS {"step": 3, "total": 10, "label": "epoch 1/3"}` for progress (it drives `colab_status`, not the log).
- Write weights first, small progress file last, each atomic (temp file + `os.replace`).
- Large data: download inside the job (Hugging Face, public URLs). Uploads cap 512MB, synced output files cap 1GB.
- Notebooks (`.ipynb`) run via papermill; scripts are simpler and preferred.

## Limits

- Free tier is T4 only with daily compute-unit caps; runtimes get reclaimed (auto-resume covers it up to `max_resumes` 3).
- `accelerator` accepts NONE, T4, L4, A100, H100, G4, V5E1, V6E1 — paid tiers depend on the plan.
- Runtimes are released when a run ends unless `keep_runtime` is passed; `keep_runtime` keeps burning compute units.
- Runs are supervised by a background thread in Hermes: they survive the chat turn, are picked up after a Hermes restart, and the chat that started one gets a completion message.

## Auth and config (state on this box)

- `HERMES_COLAB_CLIENT_ID` / `HERMES_COLAB_CLIENT_SECRET` are set in Hermes config (Google Cloud OAuth client, type Desktop app).
- Signed in once for plugin `hermes-colab`, id `google`, in the default profile.
- `hermes auth add hermes-colab:google` REFUSES inside agent sessions (unattended guard: browser sign-in must happen in the user's own terminal). If the grant expires, ask the user to run it.
- OAuth grants are per Hermes profile. Wired profiles: default, trading, research (plugin installed, same client env, grant copied; `colab_doctor` verified ready in all three). Any other profile needs `hermes --profile X plugins install hermes-colab --enable --yes-deps`, the two env vars set via `hermes --profile X config set`, and the grant (copy `plugin_oauth["hermes-colab:google"]` from root auth.json or have the user run `hermes --profile X auth add hermes-colab:google` in their terminal).
- `plugins.entries.hermes-colab.allow_gateway_injection` is true, so finished runs arrive as new messages while away.

## Smoke reference

- `~/Documents/Projects/colab-smoke/smoke.py` — run `20261220-225346-d9e21b` on T4: Tesla T4 15360MiB, driver 580.82.07, torch 2.14.1+cu130, 4096x4096 matmul 0.086s, `result.json` synced home.
