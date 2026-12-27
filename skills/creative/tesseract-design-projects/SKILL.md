---
name: tesseract-design-projects
description: Use when building Tesseract design cards with tsrct.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [tesseract, design, raster, social-card, tsrct]
    related_skills: [design-dna, product-site-design]
---

# Tesseract design projects (tsrct CLI)

## When to Use

Use when the deliverable is a raster design piece built in a Tesseract project (`Design.tsrct`) on this machine: square/portrait social card, product card, poster still, or a short motion piece. Binary is `tsrct` (~/.local/bin/tsrct). For HTML/browser artifacts use the HTML prototype skills instead. (Profile `designer` also carries several tesseract-* skills; this is the class-level workflow for any profile that does not inherit them.)

## Workflow

1. Project dir: `~/.hermes/workspace/creative/projects/<name>/` with `sources/`, `renders/`, `Versions/`, `.tesseract-work/`, `Design.tsrct`.
2. Pull every input from the real source repo into `sources/` and never edit that repo for a design piece: palette from `tokens.css`, copy from the content module (`content.ts` / `content.json`), logo mark and product photo from `public/`, fonts plus their OFL licence text. Keep the source commit in the README. If a photo has excess dead space, crop it with PIL into `sources/<asset>-crop.png` (e.g. 640x766 from a 1024x1024 shot) instead of shrinking the whole image.
3. Import assets: `tsrct project import-asset --project Design.tsrct --file sources/<asset>.png --asset-id <id> --kind image` (prints the resulting assetId). Fonts are registered assets too; read the REGISTERED family name for each style from `.tesseract-work/fonts.json` (`fonts[].properties.faces[0].familyName`) and never guess it from the CSS.
4. Author through a build script, never by hand-editing the JSON repeatedly:
   - `tsrct project checkout --project Design.tsrct --output .tesseract-work/layout.json`
   - edit/write `.tesseract-work/build_<name>.py` (start from `templates/build_card.py`) so it rewrites `composition.layers`, `dimensions`, `duration` and dumps `layout.json`
   - `tsrct project commit --project Design.tsrct --file .tesseract-work/layout.json`
   - `tsrct project check --project Design.tsrct` -> expect `{"diagnostics":[],"valid":true,"warnings":[]}`
   - `tsrct preview --project Design.tsrct --output renders/Preview.png --time 0`
   - checkpoint: copy the layout to `Versions/NN-layout.json`; rename a rejected checkpoint `<NN>-...-superseded.json` rather than deleting it
5. `Design.tsrct` is a BINARY container. Read it only via `tsrct project inspect --project Design.tsrct --pretty`; never cat/parse it as text.

## Layer schema facts (measured)

- `layers[0]` is FRONTMOST. List front labels/buttons first and the background Rect last.
- Transform: `{"anchorPoint":[0,0],"position":[x,y],"scale":[100,100],"opacity":100.0,"orientation":[0,0,0],"rotation":0.0,"rotationX":0.0,"rotationY":0.0,"skew":0.0,"skewAxis":0.0}`.
- Rect: `rect:{fillColor:[r,g,b,a] (0..1), fillEnabled:true, size:[w,h], roundness, position:[0,0], strokeEnabled:false, strokeWidth:0}`, transform position = layer origin.
- Text: `boxText:true` with `boxPosition:[x,y]` and `boxSize:[w,h]` in canvas coordinates; transform stays `[0,0]`. Extras: `leading` (px), `tracking`, `allCaps`, `justification`, `boxFit:"shrink"` (use on fixed-width button labels), `text` may contain `\n`. Build multi-line strings with `chr(10).join([...])` in the script.
- Fonts: `sourceText.fontFamily` MUST be the registered family name (e.g. `Bricolage Grotesque 96pt ExtraBold`, `Figtree Light`, `Spline Sans Mono`) or preview fails with missing_fonts. Weight/optical size/width go in `sourceText.fontVariations = {"id": 2000+layerId, "axes": {"wght":700,"opsz":24,"wdth":100}}`.
- Image: `source:{assetId, fit:"cover"|"contain", sourceRect:{x:0,y:0,width:w,height:h}}`, transform at `[x,y]`.
- `cornerRadius` on Image layers is a FRACTION of the layer size (0..1), NOT pixels: 0.08 gave ~10 px corners on a 436 px-wide layer while any value >= 1 collapsed it into a pill. If a radius looks wrong, sweep values on a scratch preview and lock the measured fraction into the script; never put a pixel-looking value like 18.
- Re-rendering `tsrct preview` is deterministic: re-render to a temp path and compare sha256 with the delivered PNG.
- Linux bundle has no in-process H.264 encoder; any MP4 export needs `--encoder-backend external-ffmpeg-command --ffmpeg-path /usr/bin/ffmpeg`. PNG preview needs no flags.

## Visual QA loop (mandatory before delivery)

1. Programmatic bands: scan rows for dark pixels inside each column's x-range; verify headline line count, rightmost ink stays inside its box (no overflow), bottom captions share one y-band (equal baselines), photo bbox and corner shape.
2. Downscale to 720x720 with PIL LANCZOS and run `vision_analyze`; fix confirmed defects in the owning layer and repeat until none remain. A valid check is not the finish line.
3. Record the real QA numbers (bboxes, baselines, sha256) and anything NOT attempted in the README next to the re-render commands.
4. Copy the finished render to the user's delivery spots (project root of the related repo and `~/Downloads`) per the usual deliverable convention.
5. Copy honesty: quote copy verbatim from the source module and label sample data as illustrative. If the local working tree's copy differs from the live deployment, say which is published instead of assuming the deploy is current; surface a preview-only URL/domain in the footer as an open question.

## Pitfalls

- Do not patch a generated Python build script with inline `python3 - <<EOF` string replacement containing backslash escapes: a `\\n` inside the replacement turned into a real newline and produced `SyntaxError: unterminated string literal`. Write the script with `write_file` (or rebuild it fresh) and use `chr(10).join(...)`.
- A patch that silently fails (no `assert old in t`) leaves the old geometry in place and a rebuild looks like it ignored the edit; assert the old string exists before replacing, then verify the rendered pixels changed in the expected direction.
- Write `Versions/` checkpoints only after a render you actually measured; bad-radius or pre-fix layouts are superseded tombstones.