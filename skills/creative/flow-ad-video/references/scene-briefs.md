# Five-beat product ad for Flow

Use this structure for a vertical product commercial. Stills are queued first (one call for the model scenes with `reference_previous: true`, a separate call for the color display), then each approved still becomes a clip's `first_frame`.

| Beat | Scene | Purpose |
|---|---|---|
| 1 Hook | Model wearing the hero color with jeans, medium shot, adjusting the hem and turning to camera | Stop the scroll in the first two seconds |
| 2 Detail | Tight torso close-up, three-quarter angle: neckline, sleeve, ruched waist, curved hem | Show why the garment looks good |
| 3 Colors | Five identical tops on separate wall pegs, 3-over-2 grid, one per color, no model: top taupe, deep plum, black; bottom navy blue, burgundy | Range and choice, every garment fully visible |
| 4 Final | Model confident, head to knees, clean empty lower third | Closing hero and hold |
| 5 Closing | 4 s static locked-off color grid, or slow push-in that keeps all five in frame | Final product memory beat; CTA end card follows in the text version |

## Filled still prompts (taupe scoop-neck top example)

Scene 1:

> Photorealistic vertical 9:16 Korean fashion commercial still. A young adult woman in her mid-20s with long softly wavy dark brown hair and natural makeup stands in a warm sunlit minimalist apartment with a cream plaster wall and light oak floor. She wears the exact women's top from the reference image: solid muted taupe-brown, narrow banded rounded scoop neckline, very short cap sleeves, smooth matte stretch knit, fitted bust, waist gathered with soft side ruching, gently curved hem. The reference shows the garment held up by hands in a hallway; use only the garment's exact design, colour and fabric, not the hands, hangers, hallway, or any watermark. She pairs it with high-waisted light-wash blue jeans. Medium shot from mid-thigh up. One hand lightly adjusts the bottom hem as she turns toward the camera with a calm confident look. Soft warm window light from the left, shallow depth of field, natural skin and fabric texture, editorial campaign quality, clean uncluttered lower third. No text, no logos, no watermark, no extra accessories.

Scene 2 (reference_previous: true):

> ... same woman, same apartment, same outfit as the previous image. Tight close-up from collarbone to upper hips, slightly three-quarter view. Focus on the taupe top: banded rounded scoop neckline, short cap sleeve on the near shoulder, smooth matte stretch knit, fitted silhouette with soft gathered side ruching, curved hem over high-waisted light-wash jeans. Her hands rest naturally at her hips. Warm soft window light, crisp fabric texture, blurred cream wall and oak background. No text, no logos, no watermark.

Scene 3 (separate call, product-only, reference = the supplier collage):

> Photorealistic vertical 9:16 fashion retail still, clean warm minimalist boutique, no people. Five identical women's short-sleeve scoop-neck tops are displayed separately on a warm cream plaster wall, each hanging on its own slim black hanger from a small round wooden wall peg, arranged in two neat rows with generous blank wall space between every garment: the TOP ROW has three tops evenly spaced left to right in taupe, deep plum and black; the BOTTOM ROW has two tops centered beneath them, navy blue on the left and burgundy on the right. No top overlaps or touches another; every top is completely visible from shoulder to hem. Each top has the exact design shown in the reference collage: a wide rounded scoop neckline with a narrow banded trim, very short cap sleeves, smooth matte stretch knit, a fitted silhouette with soft side-ruched gathers at the waist, and a gently curved hem. The reference collage shows the garments held up by hands in a hallway; reproduce only the garment design and the five colours as clean boutique-display tops, with no hands, no hallway, and no watermark. Soft warm window light from the left, gentle natural shadows falling right, a sliver of light oak floor at the bottom, sharp crisp fabric detail, balanced symmetrical composition, professional e-commerce editorial photography. No text, no price tags, no logos, no watermark.

A single rail in 9:16 crowds the hangers until sleeves and side ruching disappear behind the next top. The 3-over-2 wall-peg layout keeps all five garments fully visible; expect adjacent sleeves to almost touch and some shadow loss on the black top.

Scene 4 (reference_previous: true from Scene 2):

> ... same woman, same apartment, same taupe top and high-waisted light-wash jeans as the previous image. Head to knees, facing the camera with a confident relaxed smile, one hand in her jeans pocket and the other brushing her hair back. Warm golden-hour window light, clean cream wall and oak floor. The bottom third of the frame is deliberately simple and empty for a caption. No text, no logos, no watermark.

## Clip prompts

Repeat the full garment description and the negative list in every clip prompt; the model does not remember the still's text.

| Beat | Clip prompt core | Camera |
|---|---|---|
| 1 Hook (8 s) | She lightly pinches and smooths the curved hem, shifts weight, turns her shoulders toward camera with a calm closed-mouth smile | Slow pull-back and slight tilt-down revealing head-to-knees silhouette |
| 2 Detail (8 s, trim tail if it resets) | She breathes softly, hand traces the curved hem; neckline trim, cap sleeve, side ruching and hem catch the light | Very slow push-in (~10%), staying a tight torso crop; never pull back or cut |
| 3 Colors (8 s) | Five tops hanging on wall pegs, gentle breeze sways hems | Completely static locked-off tripod, identical framing, no pan/zoom/push/tilt; all five stay inside frame |
| 4 Final (8 s) | Confident relaxed smile, one hand in pocket, slight weight shift and head tilt (avoid swapping hands or raising arms) | Slow subtle push-in, lower third clean |
| 5 Closing (4 s) | Same five-color wall grid, breeze | Slow push-in that keeps all five in frame |

Wording that produced a locked grid: "The camera is completely static and locked off on a tripod, identical framing to the first frame for the entire shot, no pan, no zoom, no push-in, no tilt; all five tops stay fully inside the frame the whole time." Wording that failed: "glides from left to right across the display and pushes in slightly" (cropped outer garments out), and "glides down from neckline to waist" (wandered and reset to a wider shot).
