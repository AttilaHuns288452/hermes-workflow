---
name: blender-create-model
description: "Create or refine a Blender mesh from a subject and dimensions; use for individual props or characters, not whole environment assembly."
---

> Source: SamuelAsherRivello/ai-skills-blender @ 54b4f26 (shared skills/)

# blender-create-model

## Inputs and scope

Accept subject, scale, silhouette, intended use; default to editable source plus preview. Also accept optional setting, action/pose, composition, camera, lighting/mood, palette, user references, output specifications and technical constraints when relevant. State assumptions; ask only when a missing answer materially changes the work. A textual style works without reference images. The shared render-style gallery is optional: use an explicitly supplied path or known checkout, inspect a chosen PNG before drawing conclusions, and never fetch missing images automatically.

Use the separately configured official Blender Lab MCP connection. Discover its tools and confirm read-only scene access before mutations; report a connection blocker instead of switching servers. Preserve unrelated objects and settings, scope new content by named collection/run, and checkpoint before destructive edits. Repeated scripts must replace only owned output or create a separate named run. Do not start paid services without authorization.

Use the existing MCP connection whenever it can perform the operation. On Windows, auxiliary execution MUST remain windowless, including brief flashes, during setup, diagnostics, rendering, export, and verification. Before launching, establish suppression for the complete process chain, including client-owned and dependency-owned startup. Use explicit no-console creation (such as subprocess.CREATE_NO_WINDOW) and captured output for reviewed console-only commands. If any required boundary is unknown or unsupported, do not launch: report BLOCKED with the reason and next action, and continue independent safe work. Never retry through a visible terminal, toggle Blender's system console, or weaken suppression. An absolute executable path, cmd /c, Blender --background, or Start-Process -WindowStyle Hidden alone is not proof of no flashes. Keep exit status, bounded timeouts, useful diagnostics without secrets, and cleanup of owned descendants. Do not hide, minimize, restore, focus, or close the existing Blender editor to suppress auxiliary windows. Preserve fresh editor-readiness checks before screenshots.

## Parallel visual target and feedback

At the start of a new top-level 3D task, launch one subagent using `blender-create-visual-target-2d` with the exact prompt, constraints, supplied references/current-scene preview, unchanged features, task ID and an exclusive target directory. Continue Blender inspection and construction immediately while it prepares the prompt-specific target. Nested skills reuse the same pending/completed worker; do not launch one per skill. The target worker must not mutate Blender or recursively delegate.

When it returns, inspect the target and compare a genuine current preview, prioritize visible gaps, apply in-scope corrections and inspect again against the same target version. Use the requested iteration budget, otherwise up to two focused correction passes; report remaining gaps. Preserve render/export/audit-only scope and existing-asset identity. Follow the target skill's parallel-feedback reference when available. If delegation or image generation is unavailable, use parent-side preparation or a supplied target, disclose any prompt-only fallback, and never claim an unperformed comparison. Pure setup checks and explicit user opt-outs bypass this default.

## Workflow

1. Establish official MCP readiness and turn the subject/style into a brief; identify what already exists.
2. Choose units, dimensions and proportion landmarks before detail.
3. Create a named task collection; record existing objects and checkpoint before replacing geometry.
4. Block out primary masses with primitives or a low-resolution mesh.
5. Inspect front, side and three-quarter views; resolve proportion errors before topology detail. For a grounded pose or placed prop, verify the actual lowest visible contact against its support surface; nominal centers or bounding boxes can leave rounded feet or bases floating. Preserve intentional hovering or airborne poses. Also verify the model has a COMPLETE closed silhouette: a converted assembly (SKP/GLB import) can be a technical/exploded assembly with the shell living in one narrow height band standing on thin internal plates — it reads as 'floating box over wires' no matter how perfect the contact numbers are. When a subject reads floating or wrong-shaped, histogram the meshes by height band first; a missing outer body is the cause more often than lighting or camera.
6. Refine silhouette and secondary forms; choose modifiers for editable construction.
7. Add only detail visible at the intended viewing distance; separate reusable parts. Check how secondary forms meet: supports, frames, trim, and accessories must not accidentally cross openings or conceal defining features. For containers and enclosed props, inspect the end panels, interior walls, lid closure and all sides after assembly; a hero angle can hide missing surfaces. Judge thickness and contact at final image size, not only in a close viewport. When rebuilding a missing shell as a quad cabinet: match the upper module's exact footprint (any width/depth difference reads as two stacked boxes, not one appliance), build each windowed face as strips AROUND the opening (a panel over the opening z-fights the glass and reads as an ajar/angled panel), confirm every side panel exists (axis mix-ups silently leave one side open), keep no panel coplanar with a glass surface, and give interior contents behind a window a visible baseline state before their animation window — a window onto contents that only appear mid-animation reads as a dark void or missing panel.
8. Check normals, accidental internal faces, transforms and topology appropriate to deformation/export. Ngons are not universally invalid. **Verify every modifier actually applied** before export: `bpy.ops.object.modifier_apply(modifier=…)` operates on the ACTIVE object and fails SILENTLY when the object is not active — the mesh exports as the raw unmodified primitive (a beveled slab ships as an 8-vertex cube) with no error anywhere. Set `bpy.context.view_layer.objects.active = ob` immediately before the call, then assert the vertex count grew (`assert len(ob.data.vertices) > <pre-modifier count>`). Same for `transform_apply`, which needs the object selected AND active.
9. **Never pre-rotate an asset whose exporter already converts axes.** Blender is Z-up and glTF is Y-up, so `export_yup=True` performs that conversion itself; baking your own −90° X rotation as well applies it twice and lays the model on its side. Stand the tall axis on Blender +Z and let the exporter map it. Verify from the exported FILE, not the scene: read each primitive's POSITION accessor min/max and confirm the tall axis is index 1 (Y) — accessor bounds already include the node rotation's effect only if it was baked into the mesh, so also confirm no leftover node `rotation` contradicting it.
10. Render modest final views and inspect them against the brief at intended display size.
10. Save the editable blend and provide object names, dimensions, previews and unresolved limitations.

## Execution notes

**Verifying a render you suspect is wrong: composite it onto a contrasting ground before judging.** Exporting with `film_transparent=True` and then overlaying onto a white page renders a cream/white product invisible and every vision pass reports "blank" or "only the dots are visible" — while the geometry is fine. Overlay the RGBA PNG onto mid-grey (`ffmpeg -f lavfi -i color=c=0x3d4249:s=WxH -i shot.png -filter_complex "[0][1]overlay"`), and prefer an emissive garish material for a structural proof pass so lighting can never wash the shape out. Measure pixels for the claim (`bbox`, ink count, luminance spread); a render with 4 distinct grey values and zero saturated pixels has drawn nothing, whatever the code says.

**Framing an orthographic subject: compute the distance, do not eyeball it.** With a vertical FOV `f` and a target height `h`, the visible height at distance `d` is `2·d·tan(f/2)`; pick `d` so that value is ~1.1–1.2× the subject's bounding-box height and re-render if the bbox touches a frame edge. A camera set at an arbitrary distance is the usual cause of "cropped" and "tiny" reports that alternate between passes.

Prefer scale-aware bevels and intentional shading. For characters, establish facial/body landmarks and pose requirements before adding accessories. A render-ready static model is not automatically animation-ready.

## Delivery and evidence

Provide editable source and requested outputs, relevant settings/seed/version, observed checks and remaining limitations. Inspect actual images for visual claims. File existence alone is not proof of quality. Prefer previews before expensive batches; do not overwrite unrelated files. Report unavailable downstream checks as unverified.
