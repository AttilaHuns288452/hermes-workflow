# Hermes Startup OS (Portable Layer)

Portable, credential-free tools, SQL schemas, workflow playbooks, and project templates for running a one-founder startup team on Hermes Agent.

Runtime databases (`crm.db`, `ops.db`) and personal project data are never stored in this public repository.

## Contents
- `tools/startup_crm.py`: lightweight SQLite CRM CLI with a hard propose-don't-send gate (`--send` is blocked with exit code `2`).
- `tools/startup_ops.py`: project registry, department KPIs, revenue/expense ledger, ADRs, read-only 7-day LLM usage telemetry, and weekly digest generator.
- `tools/produce_video_ad.py`: deterministic multi-aspect (`16:9`, `9:16`, `1:1`) video ad renderer using Edge TTS, Pillow, and system FFmpeg (`libx264`/`aac`), synced SRT/ASS subtitles, `ffprobe` checks, and a 2x3 contact sheet.
- `sales/schema_crm.sql`: CRM schema (leads, interactions, approval-gated outreach drafts, proposals).
- `ops/schema_ops.sql`: Ops schema (projects, KPIs, financial ledger, decisions).
- `workflows/`: end-to-end playbooks:
  - `workflow-a-startup-build.md`
  - `workflow-b-ad-campaign.md`
  - `workflow-c-customer-acquisition.md`
  - `workflow-d-video-ad.md`
- `templates/`: 13 reusable project folder starter files (`BRIEF.md`, `PRD.md`, `RESEARCH.md`, `DESIGN.md`, `ARCHITECTURE.md`, `MARKET.md`, `CAMPAIGN.md`, `VIDEO_BRIEF.md`, `COMMERCIAL.md`, `TESTPLAN.md`, `DECISIONS.md`, `STATUS.md`, `README.md`).

## Quick Start
```bash
# Copy into your Hermes home (adjust path if you keep it elsewhere)
cp -r startup-os ~/.hermes/startup-os
chmod +x ~/.hermes/startup-os/tools/*.py

# Initialize local SQLite databases
python3 ~/.hermes/startup-os/tools/startup_crm.py init
python3 ~/.hermes/startup-os/tools/startup_ops.py init
```

Requires Python 3.10+ (stdlib for CRM and Ops; `edge-tts`, `Pillow`, and system `ffmpeg`/`ffprobe` for `produce_video_ad.py`).
