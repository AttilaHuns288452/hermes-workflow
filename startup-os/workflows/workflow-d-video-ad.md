# Workflow D: Produce a Complete Video Advertisement

**Owner:** `channel` (with `designer` and `qa`)
**Governing skill:** `video-ad-production`
**Engine:** `~/.hermes/startup-os/tools/produce_video_ad.py`

## End-to-End Steps
1. **Product & Audience Research (`research`):** Confirm verified value proposition, pain hook, and target placement.
2. **Concept Development (`channel`):** Pick ad format (problem-first, pattern-interrupt, direct-callout, workflow demo).
3. **Hook Selection (`channel` + `marketing`):** Ensure hook lands inside 0 to 2 seconds and matches the final CTA.
4. **Scriptwriting (`channel`):** Draft tight narration (15 to 30s typical; ~40 to 75 spoken words).
5. **Storyboarding (`channel`):** Create `storyboard.json` (`brand`, `product`, `cta`, `voice`, `bg_hex`, `accent_hex`, `scenes[]`).
6. **Asset Creation (`designer`):** Optional custom graphics via Tesseract (`tsrct`), Blender (NVIDIA offload), or `image_gen`.
7. **Voiceover & Audio:** Automated neural narration via `edge_tts` + FFmpeg `loudnorm=I=-16`.
8. **Video Editing & Composition:** Automated Pillow high-DPI scene cards + fade pacing (or Remotion/HyperFrames for bespoke motion).
9. **Subtitles & Safe Zones:** Automated `.srt` + `.ass` burned subtitles placed clear of platform UI (e.g. bottom 20%+ on `9:16`).
10. **Multi-Aspect Render (`nice -n 19`):** Export `ad_16x9.mp4` (`1920x1080`), `ad_9x16.mp4` (`1080x1920`), `ad_1x1.mp4` (`1080x1080`).
11. **Quality Verification (`qa`):** Check `ffprobe` streams/dimensions/codecs/durations AND visually inspect `qa_contact_sheet.png`.
12. **Delivery:** Archive final renders + `manifest.json` + `subtitles.srt` + contact sheet. Require founder approval before paid distribution.
