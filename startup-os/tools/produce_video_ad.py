#!/usr/bin/env python3
"""Deterministic Multi-Aspect Video Ad Production Engine.

Runs with Hermes venv Python (edge_tts, PIL) + system ffmpeg/ffprobe (libx264 + aac).
Generates neural voiceover audio, exact synced SRT + ASS subtitles, high-DPI scene cards,
multi-aspect MP4 renders (16:9, 9:16, 1:1), ffprobe checks, and a 2x3 QA contact sheet.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import subprocess
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ASPECTS = {
    "16:9": (1920, 1080),
    "9:16": (1080, 1920),
    "1:1": (1080, 1080),
}

FONT_BOLD_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]
FONT_REG_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]


def load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont:
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def hex_rgb(value: str, fallback: tuple[int, int, int]) -> tuple[int, int, int]:
    v = (value or "").strip().lstrip("#")
    if len(v) == 6:
        try:
            return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16))
        except ValueError:
            pass
    return fallback


def ffprobe_duration(path: Path) -> float:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(r.stdout.strip())


def ffprobe_json(path: Path) -> dict:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)],
        capture_output=True, text=True, check=True,
    )
    return json.loads(r.stdout)


def format_srt_ts(seconds: float) -> str:
    ms = int(round(max(0.0, seconds) * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def format_ass_ts(seconds: float) -> str:
    cs = int(round(max(0.0, seconds) * 100))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h:d}:{m:02d}:{s:02d}.{cs:02d}"


async def synth_scene_audio(text: str, voice: str, out_mp3: Path) -> None:
    import edge_tts
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(str(out_mp3))


def make_gradient_bg(w: int, h: int, bg_rgb: tuple[int, int, int], accent_rgb: tuple[int, int, int]) -> Image.Image:
    img = Image.new("RGB", (w, h), bg_rgb)
    draw = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        r = int(bg_rgb[0] * (1 - 0.18 * t) + accent_rgb[0] * (0.08 * (1 - t)))
        g = int(bg_rgb[1] * (1 - 0.18 * t) + accent_rgb[1] * (0.08 * (1 - t)))
        b = int(bg_rgb[2] * (1 - 0.18 * t) + accent_rgb[2] * (0.10 * (1 - t)))
        draw.line([(0, y), (w, y)], fill=(min(255, r), min(255, g), min(255, b)))
    # Subtle geometric accent glow bar at top
    draw.rectangle([0, 0, w, max(6, h // 150)], fill=accent_rgb)
    return img


def render_scene_card(
    w: int,
    h: int,
    brand: str,
    product: str,
    cta: str,
    scene: dict,
    scene_idx: int,
    scene_count: int,
    bg_rgb: tuple[int, int, int],
    accent_rgb: tuple[int, int, int],
    out_png: Path,
) -> None:
    img = make_gradient_bg(w, h, bg_rgb, accent_rgb)
    draw = ImageDraw.Draw(img)
    is_tall = h > w
    pad_x = int(w * (0.08 if is_tall else 0.07))
    safe_top = int(h * (0.13 if is_tall else 0.08))
    safe_bottom = int(h * (0.24 if is_tall else 0.15))

    scale = min(w, h) / 1080.0
    f_brand = load_font(FONT_BOLD_CANDIDATES, max(22, int(30 * scale)))
    f_badge = load_font(FONT_BOLD_CANDIDATES, max(18, int(24 * scale)))
    f_head = load_font(FONT_BOLD_CANDIDATES, max(40, int((76 if is_tall else 72) * scale)))
    f_sub = load_font(FONT_REG_CANDIDATES, max(24, int((36 if is_tall else 34) * scale)))
    f_cta = load_font(FONT_BOLD_CANDIDATES, max(24, int(32 * scale)))

    # Top brand header
    draw.text((pad_x, safe_top), f"{brand.upper()}  |  {product}", font=f_brand, fill=(226, 232, 240))

    # Scene label pill
    badge_text = (scene.get("badge") or scene.get("label") or f"STEP {scene_idx + 1}").upper()
    by = safe_top + int(68 * scale)
    bbox = draw.textbbox((0, 0), badge_text, font=f_badge)
    bw = bbox[2] - bbox[0] + int(36 * scale)
    bh = bbox[3] - bbox[1] + int(20 * scale)
    draw.rounded_rectangle([pad_x, by, pad_x + bw, by + bh], radius=int(12 * scale), fill=accent_rgb)
    draw.text((pad_x + int(18 * scale), by + int(8 * scale)), badge_text, font=f_badge, fill=(255, 255, 255))

    # Headline
    max_head_chars = 18 if is_tall else 28
    head_lines = textwrap.wrap(scene.get("headline", ""), width=max_head_chars)
    hy = by + bh + int(56 * scale)
    for line in head_lines[:4]:
        draw.text((pad_x, hy), line, font=f_head, fill=(248, 250, 252))
        hy += int((92 if is_tall else 86) * scale)

    # Subtext card
    subtext = scene.get("subtext", "")
    if subtext:
        max_sub_chars = 34 if is_tall else 64
        sub_lines = textwrap.wrap(subtext, width=max_sub_chars)
        cy = hy + int(36 * scale)
        card_h = max(1, len(sub_lines[:4])) * int(48 * scale) + int(44 * scale)
        draw.rounded_rectangle(
            [pad_x, cy, w - pad_x, cy + card_h],
            radius=int(20 * scale),
            fill=(min(255, bg_rgb[0] + 22), min(255, bg_rgb[1] + 26), min(255, bg_rgb[2] + 38)),
            outline=(71, 85, 105),
            width=2,
        )
        ty = cy + int(22 * scale)
        for line in sub_lines[:4]:
            draw.text((pad_x + int(28 * scale), ty), line, font=f_sub, fill=(203, 213, 225))
            ty += int(48 * scale)

    # CTA button on final scene (placed well above progress bar & subtitles)
    if scene_idx == scene_count - 1 and cta:
        cta_y = h - safe_bottom - int((170 if is_tall else 145) * scale)
        cb = draw.textbbox((0, 0), cta, font=f_cta)
        cw = min(w - 2 * pad_x, cb[2] - cb[0] + int(64 * scale))
        ch = cb[3] - cb[1] + int(34 * scale)
        draw.rounded_rectangle([pad_x, cta_y, pad_x + cw, cta_y + ch], radius=int(16 * scale), fill=accent_rgb)
        draw.text((pad_x + int(32 * scale), cta_y + int(15 * scale)), cta, font=f_cta, fill=(255, 255, 255))

    # Progress bar clearly separated ABOVE burned-in subtitle safe band
    bar_y = h - safe_bottom - int((48 if is_tall else 36) * scale)
    bar_w = w - 2 * pad_x
    bar_h = max(6, int(10 * scale))
    draw.rounded_rectangle([pad_x, bar_y, pad_x + bar_w, bar_y + bar_h], radius=bar_h // 2, fill=(51, 65, 85))
    prog = int(bar_w * ((scene_idx + 1) / max(1, scene_count)))
    draw.rounded_rectangle([pad_x, bar_y, pad_x + prog, bar_y + bar_h], radius=bar_h // 2, fill=accent_rgb)

    img.save(out_png)


def write_subtitles(timings: list[dict], srt_path: Path, ass_path: Path, w: int, h: int) -> None:
    srt_lines = []
    for idx, t in enumerate(timings, 1):
        srt_lines.extend([
            str(idx),
            f"{format_srt_ts(t['start'])} --> {format_srt_ts(t['end'])}",
            t["narration"],
            "",
        ])
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")

    is_tall = h > w
    font_size = 38 if is_tall else 34
    margin_v = int(h * 0.16) if is_tall else int(h * 0.055)
    ass_header = [
        "[Script Info]",
        "ScriptType: v4.00+",
        f"PlayResX: {w}",
        f"PlayResY: {h}",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Default,DejaVu Sans,{font_size},&H00FFFFFF,&H000000FF,&H000F172A,&H80000000,1,0,0,0,100,100,0,0,3,2,0,2,60,60,{margin_v},1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    for t in timings:
        txt = t["narration"].replace("\n", "\\N")
        ass_header.append(f"Dialogue: 0,{format_ass_ts(t['start'])},{format_ass_ts(t['end'])},Default,,0,0,0,,{txt}")
    ass_path.write_text("\n".join(ass_header) + "\n", encoding="utf-8")


def run_ff(cmd: list[str]) -> None:
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"FFmpeg failed ({r.returncode}): {' '.join(cmd)}\n{r.stderr[-800:]}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Deterministic Multi-Aspect Video Ad Engine")
    ap.add_argument("--spec", required=True, help="Path to storyboard JSON")
    ap.add_argument("--outdir", required=True, help="Output directory")
    ap.add_argument("--aspects", default="16:9,9:16,1:1")
    ap.add_argument("--voice", default="")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--nvenc", action="store_true", help="Use h264_nvenc instead of libx264")
    args = ap.parse_args()

    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    outdir = Path(args.outdir)
    work = outdir / "_work"
    outdir.mkdir(parents=True, exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)

    brand = spec["brand"]
    product = spec["product"]
    cta = spec.get("cta", "Get Started")
    voice = args.voice or spec.get("voice") or "en-US-AndrewNeural"
    bg_rgb = hex_rgb(spec.get("bg_hex", "#0f172a"), (15, 23, 42))
    accent_rgb = hex_rgb(spec.get("accent_hex", "#5e6ad2"), (94, 106, 210))
    scenes = spec["scenes"]
    if not scenes:
        raise ValueError("storyboard must contain at least one scene")

    # 1. Generate per-scene TTS and measure exact duration
    timings = []
    padded_wavs = []
    cursor = 0.0
    for i, sc in enumerate(scenes):
        raw_mp3 = work / f"scene_{i:02d}.mp3"
        pad_wav = work / f"scene_{i:02d}.wav"
        asyncio.run(synth_scene_audio(sc["narration"], voice, raw_mp3))
        raw_dur = ffprobe_duration(raw_mp3)
        scene_dur = max(float(sc.get("duration_sec_min", 2.5)), raw_dur + 0.35)
        run_ff([
            "ffmpeg", "-y", "-i", str(raw_mp3),
            "-af", f"apad=whole_dur={scene_dur:.3f},aresample=48000",
            "-ac", "2", "-t", f"{scene_dur:.3f}", str(pad_wav),
        ])
        padded_wavs.append(pad_wav)
        timings.append({
            "id": sc.get("id", f"scene_{i}"),
            "start": round(cursor, 3),
            "end": round(cursor + scene_dur, 3),
            "duration": round(scene_dur, 3),
            "narration": sc["narration"],
        })
        cursor += scene_dur

    # Concat audio track
    concat_audio_list = work / "audio_concat.txt"
    concat_audio_list.write_text("\n".join(f"file '{p.as_posix()}'" for p in padded_wavs) + "\n", encoding="utf-8")
    full_audio = work / "voiceover.wav"
    run_ff(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_audio_list), "-c", "copy", str(full_audio)])
    norm_audio = work / "voiceover_norm.wav"
    run_ff(["ffmpeg", "-y", "-i", str(full_audio), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", str(norm_audio)])

    vcodec = ["-c:v", "h264_nvenc", "-preset", "p4", "-cq", "22"] if args.nvenc else ["-c:v", "libx264", "-preset", "medium", "-crf", "20"]
    manifest = {"brand": brand, "product": product, "voice": voice, "total_duration_sec": round(cursor, 3), "scenes": timings, "exports": {}}

    # 2. Render each requested aspect ratio
    req_aspects = [a.strip() for a in args.aspects.split(",") if a.strip() in ASPECTS]
    srt_master = outdir / "subtitles.srt"
    for aspect in req_aspects:
        w, h = ASPECTS[aspect]
        tag = aspect.replace(":", "x")
        ass_path = work / f"sub_{tag}.ass"
        write_subtitles(timings, srt_master, ass_path, w, h)

        clips = []
        for i, sc in enumerate(scenes):
            card_png = work / f"card_{tag}_{i:02d}.png"
            clip_mp4 = work / f"clip_{tag}_{i:02d}.mp4"
            render_scene_card(w, h, brand, product, cta, sc, i, len(scenes), bg_rgb, accent_rgb, card_png)
            dur = timings[i]["duration"]
            # Gentle fade in/out for crisp pacing
            vf = f"scale={w}:{h},format=yuv420p,fade=t=in:st=0:d=0.25,fade=t=out:st={max(0.3, dur-0.25):.3f}:d=0.25"
            run_ff([
                "ffmpeg", "-y", "-loop", "1", "-framerate", str(args.fps),
                "-t", f"{dur:.3f}", "-i", str(card_png),
                "-vf", vf, *vcodec, "-an", str(clip_mp4),
            ])
            clips.append(clip_mp4)

        vlist = work / f"vid_{tag}.txt"
        vlist.write_text("\n".join(f"file '{p.as_posix()}'" for p in clips) + "\n", encoding="utf-8")
        silent_mp4 = work / f"silent_{tag}.mp4"
        run_ff(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(vlist), "-c", "copy", str(silent_mp4)])

        out_mp4 = outdir / f"ad_{tag}.mp4"
        ass_esc = ass_path.as_posix().replace(":", "\\:")
        run_ff([
            "ffmpeg", "-y", "-i", str(silent_mp4), "-i", str(norm_audio),
            "-vf", f"ass='{ass_esc}'",
            *vcodec, "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-shortest",
            "-movflags", "+faststart", str(out_mp4),
        ])

        # Verify via ffprobe
        info = ffprobe_json(out_mp4)
        vstreams = [s for s in info.get("streams", []) if s.get("codec_type") == "video"]
        astreams = [s for s in info.get("streams", []) if s.get("codec_type") == "audio"]
        assert vstreams and astreams, f"Missing video or audio stream in {out_mp4}"
        vs = vstreams[0]
        assert int(vs["width"]) == w and int(vs["height"]) == h, f"Wrong dims in {out_mp4}"
        manifest["exports"][aspect] = {
            "path": str(out_mp4),
            "bytes": out_mp4.stat().st_size,
            "width": int(vs["width"]),
            "height": int(vs["height"]),
            "video_codec": vs.get("codec_name"),
            "audio_codec": astreams[0].get("codec_name"),
            "duration_sec": round(float(info["format"]["duration"]), 3),
        }

    # 3. Extract 2x3 contact sheet from 16:9 (or first exported aspect)
    first_key = "16:9" if "16:9" in manifest["exports"] else req_aspects[0]
    first_mp4 = Path(manifest["exports"][first_key]["path"])
    contact = outdir / "qa_contact_sheet.png"
    fps_sample = 6.0 / max(1.0, cursor)
    run_ff([
        "ffmpeg", "-y", "-i", str(first_mp4),
        "-vf", f"fps={fps_sample:.4f},scale=640:-1,tile=3x2",
        "-frames:v", "1", str(contact),
    ])
    manifest["contact_sheet"] = str(contact)
    manifest["subtitles_srt"] = str(srt_master)

    (outdir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
