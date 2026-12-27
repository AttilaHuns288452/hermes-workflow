#!/usr/bin/env python3
"""Sanitize supplier reference photos before feeding them to Flow.

For each image: measure near-white full-height border columns (pillarbox), crop
them off, and save a cleaned PNG. Then build a horizontal strip of every
bottom-right corner (200x120) so vision can check which photos still carry a
watermark or text. Crop watermarks manually afterwards and re-run the montage.

Usage:
    sanitize_refs.py <outdir> img1 img2 ...
"""
import os
import sys

import numpy as np
from PIL import Image

WHITE_LEVEL = 240
WHITE_FRACTION = 0.9
CORNER_W, CORNER_H = 200, 120


def strip_white_columns(src: str, outdir: str) -> str:
    im = Image.open(src).convert("RGB")
    a = np.asarray(im).astype(int)
    h, w, _ = a.shape
    white = (a.min(axis=2) > WHITE_LEVEL).mean(axis=0)
    left = 0
    while left < w and white[left] > WHITE_FRACTION:
        left += 1
    right = w - 1
    while right > left and white[right] > WHITE_FRACTION:
        right -= 1
    out = im.crop((left, 0, right + 1, h))
    dst = os.path.join(outdir, os.path.splitext(os.path.basename(src))[0] + ".png")
    out.save(dst)
    print(f"{os.path.basename(src)}: {im.size} -> {out.size} (trim {left}px L, {w - 1 - right}px R) -> {dst}")
    return dst


def corner_montage(paths, dst: str) -> None:
    strip = Image.new("RGB", (CORNER_W * len(paths), CORNER_H), "white")
    for i, p in enumerate(paths):
        im = Image.open(p)
        w, h = im.size
        strip.paste(im.crop((w - CORNER_W, h - CORNER_H, w, h)), (i * CORNER_W, 0))
    strip.save(dst)
    print("corners left to right: " + ", ".join(os.path.basename(p) for p in paths))
    print(f"montage -> {dst}")


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    cleaned = [strip_white_columns(p, outdir) for p in sys.argv[2:]]
    corner_montage(cleaned, os.path.join(os.path.dirname(outdir.rstrip("/")), "corners.png"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
