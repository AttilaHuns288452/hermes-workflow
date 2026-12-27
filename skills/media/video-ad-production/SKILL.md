---
name: video-ad-production
description: Produce finished, verified multi-aspect video advertisements (Workflow D) using Edge TTS voiceover, synced SRT/ASS subtitles, Pillow/Tesseract/HyperFrames visuals, FFmpeg renders, and contact-sheet QA.
---

# Video Ad Production (Workflow D)

## Purpose
Deliver actual rendered, audio-normalized, subtitled video advertisements (`16:9`, `9:16`, `1:1`) that pass both `ffprobe` technical validation and extracted-frame visual QA.

## Activation Criteria
Use for product promos, paid social video ads, launch teasers, short-form explainers, or multi-aspect ad exports.

## Required Inputs
- Product brief, audience, key claim (verified), and CTA.
- Target placements/aspect ratios (`16:9`, `9:16`, `1:1`).
- Brand colors (`bg_hex`, `accent_hex`).

## Execution Workflow (Workflow D)
1. Write `creative_brief.md` (audience, placement, objective, proof rule).
2. Write `script_and_storyboard.md`: 0 to 3s scroll-stopping hook, problem/agitate, product payoff, concrete proof/mechanism, message-matched CTA.
3. Author `storyboard.json` (`brand`, `product`, `cta`, `voice`, `bg_hex`, `accent_hex`, `scenes[]`).
4. Optional custom assets: use `designer` with Tesseract (`tsrct`), `image_gen`, or headless Blender (`__NV_PRIME_RENDER_OFFLOAD=1`) for bespoke visuals; for motion React/HTML ads, use `~/.hermes/motion-runtime` (Remotion) or `hyperframes`.
5. Render deterministically with nice priority:
   `nice -n 19 "$NEW_PY" ~/.hermes/startup-os/tools/produce_video_ad.py --spec storyboard.json --outdir renders --aspects 16:9,9:16,1:1`
   (Add `--nvenc` only when testing NVIDIA encoding; default `libx264` is universal and reliable.)
6. Verify outputs automatically via `ffprobe`: non-empty MP4, H.264 video stream, AAC audio stream, exact dimensions (`1920x1080`, `1080x1920`, `1080x1080`), duration > 0, and non-empty `subtitles.srt`.
7. Visually inspect `qa_contact_sheet.png` (2x3 frame grid) for legible contrast, text wrapping, safe zones (keep critical text out of 9:16 bottom 20%), and zero clipped headlines.
8. Fix defects and re-render until `ffprobe` and visual QA both pass.

## Relevant Tools
- `~/.hermes/startup-os/tools/produce_video_ad.py`
- System `/usr/bin/ffmpeg` 6.1.1 + `/usr/bin/ffprobe`
- Hermes venv `edge_tts` + `PIL`
- `tsrct` (Tesseract 0.10.0 on `designer`; requires `--encoder-backend external-ffmpeg-command --ffmpeg-path /usr/bin/ffmpeg` for MP4)
- `hyperframes` 0.9.16 and `~/.hermes/motion-runtime` (Remotion 4.0.535)

## Hardware Rules
RTX 3050 has 4 GB VRAM. Do not run heavy local diffusion video models; use deterministic rendering, TTS, and cloud `flow`/`image_gen` only when approved.

## Quality Checks
- Hook lands before 2 seconds.
- Audio normalized (`loudnorm I=-16`).
- All 3 aspect ratios verified via `ffprobe` + contact sheet inspected.
- Draft stamped for founder approval before paid distribution.

## Failure Handling
If `edge_tts` fails transiently due to DNS/network, retry once; if offline, switch to local audio/silent captions and report the degraded state honestly.
