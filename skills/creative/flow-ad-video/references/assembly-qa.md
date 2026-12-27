# Assembly, end card and QC for Flow ads

## Assemble the clean master

Call `flow_assemble` on the owner HTTP API with `scripts/flow_api.py assemble @args.json <seconds>`; allow 300+ s for the HTTP request. Example args:

```json
{
  "project": "ShopeeScoopTopAdFinal",
  "clips": ["<clip1.mp4>", "<clip2.mp4>", "<clip3.mp4>", "<clip4.mp4>", "<clip5.mp4>"],
  "trims": [null, {"to": 6.2}, null, null, null],
  "music": "<music.mp3>",
  "music_volume": 0.6,
  "music_curve": [{"at": 0, "volume": 0}, {"at": 0.8, "volume": 1}, {"at": 32.6, "volume": 1}, {"at": 34.2, "volume": 0}],
  "clip_volume": 0,
  "loudness": -14,
  "remove_watermark": true,
  "watermark_margin": 4,
  "size": "1080x1920",
  "output_name": "ShopeeScoopTopAd_clean"
}
```

- `clips` may be absolute paths anywhere; `trims` is one entry per clip in play order. Same clip twice with two windows is allowed.
- `clip_volume: 0` removes Omni's generated room tone; keep music only unless the brief wants ambient sound.
- `music_curve` multiplies `music_volume`; fade in over ~0.8 s and out over the last 1.5-2.6 s.
- `loudness: -14` lands social-media loudness (check returned LUFS, e.g. -14.1).
- `remove_watermark: true` reports what it found in the response `watermark` field. "no corner watermark found" still warrants a zoomed corner check.

## Music

Use the ElevenLabs Music MCP tool (`elevenlabs_music_compose`): describe BPM, instruments, mood, "instrumental", and set `length_seconds` a bit over the film length (38 s music covered a 34-37 s cut). Reuse the returned `file_path` mp3; the track's sections can line up intro/groove/lift with the ad beats.

## End card (CTA version)

Build a 1080x1920 PNG with PIL, then encode a silent 2.8 s clip and add it as the last `flow_assemble` clip.

- Background: last frame of the closing shot, `GaussianBlur(10)`, blended 84% with warm cream `(246,239,230)`, subtle darkening vignette at top/bottom. This keeps the five-color silhouette faintly visible without competing with text.
- Type: Figtree variable font `~/.local/share/fonts/Figtree[wght].ttf`; `ImageFont.truetype(path, size)` then `set_variation_by_name('Bold' | 'SemiBold' | 'Medium')`. Inter is the fallback (`~/.fonts/Inter-VariableFont_opsz,wght.ttf`).
- Stack (centered): product name in 2 lines Bold 118 px, dark espresso `#2A1F19`; benefit line Medium 40 px, `#524238`; CTA pill 98 px tall, radius 49, deep plum `#4A2236`, cream text 42 px SemiBold "Shop on Shopee"; small tracked `shopee.ph` 28 px below.
- Encode:

```bash
ffmpeg -v error -y -loop 1 -t 2.8 -r 24 -i endcard.png \
  -f lavfi -t 2.8 -i anullsrc=channel_layout=stereo:sample_rate=48000 \
  -vf "fade=t=in:st=0:d=0.3,format=yuv420p" \
  -c:v libx264 -preset medium -crf 17 -c:a aac -b:a 192k -shortest endcard.mp4
```

- Re-run `flow_assemble` with the six clips (`trims` gets one extra `null`), `output_name` for the CTA version, and extend `music_curve` fade-out to the new total. The end card's own audio is silent under `clip_volume: 0`.

## QC checklist

1. `ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_name,width,height,r_frame_rate -of default=nw=1 final.mp4`.
2. Dense motion sheet per generated clip: `ffmpeg -v error -y -i clip.mp4 -vf "fps=2,scale=180:-1,tile=8x2" -frames:v 1 sheet.png`; split rows with PIL if vision times out.
3. Final film sheet every 2 s (`fps=1/2`), plus one frame just after each cut; confirm scene order, no black, no missing chunk.
4. Corner watermark check: extract full-res frames at the end of each clip, crop bottom-right 200 px, upscale 2x, tile and inspect. Do not trust a tiny sparkle seen in a contact-sheet thumbnail alone; vision has invented it. Flow's own note plus zoomed crops is the evidence.
5. Audio: overall `ebur128` integrated ≈ -14 LUFS; per-segment `volumedetect` over 0-1 s, mid-film, end card and final 0.5 s to confirm fade-out, not a silent track.
6. End card: extract the frame ~1.5 s into the card, transcribe text on a zoomed crop (not the full image) and confirm spelling, centering and legibility.
7. Deliver both versions + `endcard.png` + README (files, durations, specs, credits, Flow project folders, product link) to `~/Documents/Projects/<project>/` and `~/Downloads/<Project>/`.
