---
name: flow-ad-video
description: Use when generating product ads via Google Flow (flow-mcp).
version: 0.1.0
metadata:
  hermes:
    tags:
      - video-generation
      - google-flow
      - flow-mcp
      - product-ads
    related_skills:
      - short-form-video
      - ad-creative-video
---

# Flow Ad Video

Generate photorealistic product ads (9:16, Shopee/TikTok/Reels) in Google Flow through the flow-mcp server: sanitized reference photos in, free still keyframes first, then image-to-video clips, then verify and deliver the MP4s.

## When to use

- A brief asks for a generated fashion/product commercial with an exact product reference, e.g. "use the uploaded reference image as the exact product reference".
- The job spans several scenes with the same model and garment, color variants, and clean negative space for a caption and CTA added in post.
- Not for code-rendered motion graphics. Those use Remotion (short-form-video, ad-creative-video). This skill is for Flow's generative video models.

## Hard rules

- The deliverable is the generated video and stills. Never answer an ad-generation request with an HTML/CSS mockup or code sketch: it is not the artifact and cannot contain the generator's output.
- Free first, paid second: generate 9:16 image keyframes (image scenes cost 0 credits), inspect with vision, fix garment drift, and only then queue paid video using the approved still as `first_frame`. Announce the expected credit total before queueing paid clips. Measured 720p pricing: 8 s Omni 1.2 Flash clip = 24 credits, 4 s = 12; set `max_credits` 30 / 20 so it fails closed.
- A download failure is not a failed generation: when a job errors with "Flow's tile menu did not open", the image or clip is usually already in the Flow project. List it with `flow_assets` and pull it with `flow_download` (free). Never re-roll a paid clip before checking the library.
- Product fidelity beats cinematic ambition: every scene repeats the same concrete garment description and says to copy only the garment from the reference.
- No generated text: end every prompt with "no text, no logos, no watermark". Captions and the Shopee link are added in post; when the brief says text is added during editing, deliver both a clean master and a CTA version ending on an end card.

## Step 1: find and pick the reference photos

- When the brief says "the uploaded reference image" but no attachment came with the message, check `~/Downloads` for recent UUID-named images (`ls -lt ~/Downloads/*.jpeg`). Supplier dumps usually include extra shots the brief never lists.
- Pick clean single-product shots. A collage showing all color variants is worth keeping as the extra reference for the color scene (`reference_images` max 3 per scene).

## Step 2: sanitize references before they enter Flow

Reference defects leak into every output. Fix the files first.

- Strip white pillarbox columns (near-white full-height columns at the left/right edges), then crop.
- Strip AI watermarks. Supplier photos can carry a small logo or Chinese text in a bottom corner. Crop the bottom band. Do not cut the garment hem off in the process: if the crop eats the hem, drop that photo and use the collage as the color reference instead.
- Verify with vision before queueing: build a strip of each reference's bottom-right corner (200x120 crops side by side) and ask vision which corners still carry text or a watermark. `scripts/sanitize_refs.py <outdir> img...` strips borders, writes cleaned PNGs, and builds the corner montage.

## Step 3: drive flow-mcp without forking it

- Connection check: `hermes mcp test flow` should report Connected and discover the `flow_*` tools. If the entry is missing: clone `github.com/GTAI-1/flow-mcp`, run `npm install && npm run build`, sign in once with `npm run login` (dedicated profile at `~/.flow-mcp/chrome-profile`), register a stdio MCP entry named `flow` pointing at `dist/index.js` with `DISPLAY=:0`, `XAUTHORITY=/home/attila/.Xauthority`, `FLOW_MCP_CHROME=/home/attila/.local/bin/chromium`. The running owner also serves the HTTP API.
- Exactly one owner process drives the Flow tab and its queue: `node ~/Documents/Projects/flow-mcp/dist/index.js` listening on 127.0.0.1:8787, with the dedicated Chrome on CDP 9333. Any second flow-mcp process becomes a "client" of the owner (forwarding calls). Never kill or restart the owner while a job is queued, and never start a second local core (the same shot can be generated and charged twice).
- Fast path: call the owner's HTTP API directly. `GET http://127.0.0.1:8787/api/health` is unauthenticated. Every Core method is `POST http://127.0.0.1:8787/api/<method>` with header `x-flow-token` (token at `~/.flow-mcp/token`, mode 600) and a JSON body; `status` and `generate` are the entry points.
- `scripts/flow_api.py "<method>" '<json args>'` (or `@args.json`) wraps that call and prints the JSON response. For generate, the body is `{"project": "<run name>", "scenes": [...]}`. The `project` value names the output folder for downloads; give stills and clips distinct project folders so file numbering (`scene-01`, `scene-02`, ...) stays unambiguous across calls.
- If the tab is signed out, stop and ask the owner to sign in. Never guess credentials.

## Step 4: stills first (0 credits)

Queue image scenes at `aspect_ratio` 9:16 with `reference_images` (absolute paths). Scene fields live in `src/core.ts` (`sceneSchema`).

- `reference_previous: true` adds the previous scene's finished image as an ingredient. This is how the same model, outfit, and apartment carry from still to still. Order each call so chained scenes are adjacent: a product-only colors still in the middle breaks the chain for whatever follows. Put the model stills in one call, let it drain, then queue the colors still in a second call. If a chained still fails at download, pull the finished image from the Flow library and use that file as the next scene's `reference_images` entry instead of re-rolling.
- For five color variants, a single rail in 9:16 packs the hangers so tightly that each top's sleeve and side ruching hides behind its neighbor. Use separate tops on their own wall pegs in a 3-over-2 grid (top row taupe, deep plum, black; bottom row centered navy, burgundy), generous blank wall between them, each fully visible.
- The queue is serial and exclusive. A generate call while one runs returns BUSY ("A generation is running in the Flow tab..."). Wait for the queue to empty before the next generate call.
- Vision-check each still before using it: colors correct, neckline/sleeve/hem match the reference, no invented extras, lower third clean on the final shot, no text or watermark.

## Step 5: video scenes and verification

- Queue video scenes with the approved still as `first_frame`, `aspect_ratio` 9:16, `duration` 8 (4 s for a short closing button), `resolution` 720p, `max_credits` 30. Keep one simple action and one simple camera instruction per clip; no mid-clip cut.
- Flow's video model obeys camera prose loosely. "Glides down from neckline to waist" returned a push-in that drifted back up; "glide left to right and push in" panned the outer garments out of frame. For product grids and detail beats write "the camera is completely static and locked off on a tripod, identical framing to the first frame for the entire shot, no pan, no zoom, no push-in, no tilt" and let fabric sway or a tiny torso turn carry the shot. A locked-off color display plus a separate 4 s closing push-in worked better than one moving shot.
- Keep model actions to one gesture. "Lower the hand from hair while the other goes into the pocket" caused a hand swap and a vanishing arm across frames; a slow push-in with a tiny turn or hem trace is much safer. Inspect the dense contact sheet for soft/fused fingers and limb drift before accepting a clip.
- If a clip is good except for its tail (framing resets wide, pans off the products), cut it in `flow_assemble` with `trims` (`{"to": 6.2}`; use the 0.5 s-step sheet to pick the cut). Trimming beats a 24-credit regenerate.
- `first_frame` also accepts a clip path: a video file is resolved to its last frame (or `first_frame_at` time). `chain_from` does the same from the previous job's clip.
- Poll status (or `flow_wait`, which caps near 40s per call) until jobs finish. If a job ends `failed` on "Flow's tile menu did not open", find the new title in `flow_assets` and pull it with `flow_download` (`{"project":"...","assets":["<title>"]}`) instead of re-queueing.
- Verify the real clips: `ffprobe` (720x1280, 24 fps, duration, audio stream) and a dense frame strip every 0.5 s (`ffmpeg -vf "fps=2,scale=180:-1,tile=8x2"`), split into rows if vision times out. Contact-sheet vision can invent a four-point "sparkle" watermark in the bottom-right; confirm any watermark claim on enlarged (200 px, upscaled) corner crops from actual frame timestamps before acting. A tile sampled past the film end shows a phantom black frame, not a video defect.

## Prompt patterns that worked

- Name every garment feature from the actual photo. Example: rounded scoop neckline with banded trim, very short cap sleeves, smooth matte stretch knit, fitted waist with side-ruched gathers, gently curved hem. Use the real silhouette even when the brief's generic words ("smooth, simple") conflict.
- State the reference's irrelevant content explicitly: "the reference shows the garment held up by hands in a hallway; use only the garment's exact design, colour and fabric, not the hands, hangers, hallway, or any watermark".
- Style lock repeated per scene: photorealistic vertical 9:16 Korean fashion commercial, warm soft window light, minimalist apartment with cream wall and oak floor, shallow depth of field, natural skin and fabric texture, editorial campaign quality.
- Negative list at the end of every prompt: no text, no logos, no watermark, no extra accessories. The final shot asks for a clean uncluttered lower third for the caption and CTA.
- The five-color scene is a product-only display: five identical tops on separate wall pegs in a 3-over-2 grid (top taupe, deep plum, black; bottom navy, burgundy), each fully visible, no overlap, same design, no hands, no price tags. Never ask a model to wear five variants in one shot.

See `references/scene-briefs.md` for the five-beat structure and filled prompt examples; see `references/assembly-qa.md` for end-card design, music, `flow_assemble` args and QC commands.

## Step 6: music, end card, assembly

- Music: generate a fresh instrumental with the ElevenLabs Music tool (`elevenlabs_music_compose`): name BPM, instruments, mood and "instrumental", set `length_seconds` a little longer than the cut, and keep the returned mp3 path.
- Assemble with `flow_assemble` via the HTTP API (allow 300 s): `clips` in play order (paths may live outside the project), `trims` one entry per clip (`null` keeps it whole), `clip_volume: 0` mutes Omni's own room tone under the music, `music` + `music_volume` (0.5-0.6) + `music_curve` fade-in/fade-out, `loudness: -14`, `size: "1080x1920"` (upscales the 720p clips), `remove_watermark: true`, `output_name`. Read the returned `watermark` note; if it says no corner watermark was found, still spot-check corners yourself.
- CTA version: build a 1080x1920 end card in PIL (lightly blurred final frame, cream scrim, Figtree variable font, product name, one benefit line, dark plum pill "Shop on Shopee", small shopee.ph), encode a 2.8 s silent 24 fps MP4, and append it as the last clip in a second `flow_assemble` call with the music fade extended to the new total. Keep a clean master without text.
- Deliver both MP4s, the end card and a README (files, lengths, specs, credits, source projects) to the project folder and `~/Downloads/`, then report actual paths. Verify with `ffprobe` duration/size/streams, frames just after every cut (correct scene, no black), audio levels per segment, and end-card text zoomed in (vision misreads "Ruched" as "Rouched" at full-card scale). Never claim done before these checks pass.
