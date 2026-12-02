---
name: threejs-black-model-debug
description: Use when a three.js model renders black or invisible.
---

# Three.js model renders black / invisible / ghostly

Diagnose in this order. Each step is cheaper than the next, and several of them
produce identical symptoms.

## 0. Nothing at all, no error: an unsupported glTF extension loads SILENTLY empty

A blank stage with working UI chrome, a 200 response for the `.glb`, and **no
console error, no warning, no failed request** is the signature of a compressed
glTF whose decoder is not registered. three.js parses the JSON, finds
`extensionsRequired`, and loads zero geometry without complaining.

Check the file before touching a single light or material:

```python
# after the glTF JSON chunk
print(gltf.get('extensionsRequired'))   # e.g. ['EXT_meshopt_compression', 'KHR_mesh_quantization']
```

Any of `EXT_meshopt_compression`, `KHR_texture_basisu`, `EXT_meshopt_*` needs a
decoder wired into the loader. For drei/R3F, register it through `useGLTF`'s
`extendLoader` hook on BOTH the read and the preload call — a preload that skips
the decoder warms an empty cache:

```ts
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js'
const extendLoader = (l: { setMeshoptDecoder?: (d: unknown) => void }) =>
  l.setMeshoptDecoder?.(MeshoptDecoder)
useGLTF(url, true, true, extendLoader)
useGLTF.preload(url, true, true, extendLoader)
```

The decoder ships with `three` under `examples/jsm/libs/` — no CDN. drei does
pass three-stdlib's `MeshoptDecoder` by default, but a different encoder version
can fail to decode, and that failure is silent in exactly the same way, so
register three's own copy explicitly.

**Isolate it by substitution, not inspection.** Serve the uncompressed export and
re-render: if the model appears, the extension is the cause and no amount of
lighting work will help. Keep the compressed asset and fix the decoder — dropping
back to uncompressed trades a 2 MB download for a bug.

## 0b. A GLB's bbox needs node transforms, and quantised files are not in metres

Reading `accessors[].min/max` directly gives numbers like `±32767` for a
`KHR_mesh_quantization` file: those are normalised integers, and each mesh node
carries its own `scale` (e.g. 127.12) plus `translation`, under a root scale
(0.001). Raw accessor bounds are meaningless for framing, collision or
"does this part sit inside the body" questions.

Always compose node transform × accessor bounds, or load it in three.js and use
`Box3().setFromObject`. Comparing two parts' volumes from raw accessor data
manufactures false findings — three coincident shells can look separated purely
because the arithmetic ignored their transforms.
## 0c. The model renders, then VANISHES when a second viewer mounts

Symptom: a canvas paints correct geometry on first load, then goes empty while
the page stays open. No console error, no failed request, the WebGL context is
alive, and re-loading the page restores it until the other component mounts
again. Nothing about lights, camera, extensions or materials is wrong.

Cause: `useGLTF(url)` caches ONE scene object per URL. Mounting the cached
`scene` in a second `<primitive object={scene} />` re-parents it — three.js
objects have a single parent, so the object is removed from the first scene
root and the first canvas loses it. Per-material edits (highlight, opacity,
explode offsets) leak the same way: both viewers render the same material
instances, so the second viewer's state silently shows in the first.

Fix: clone the graph per viewer, clone the materials, keep geometry and
textures shared, and dispose only the clones on unmount.

```ts
const { scene } = useGLTF(url)
const view = useMemo(() => {
  const s = scene.clone(true) // nodes independent, geometry still shared
  s.traverse((o) => {
    const mesh = o as THREE.Mesh
    if (!mesh.isMesh) return
    mesh.material = Array.isArray(mesh.material)
      ? mesh.material.map((m) => m.clone())
      : mesh.material.clone()
  })
  return s
}, [scene])

useEffect(() => () => {
  view.traverse((o) => {
    const mesh = o as THREE.Mesh
    if (mesh.isMesh) [mesh.material].flat().forEach((m) => m?.dispose?.())
  })
  // NEVER dispose geometry or textures here: they belong to the cached scene
}, [view])
```

A canvas that goes black/empty after ANOTHER viewer unmounts is the tell that
geometry or textures were disposed instead of only the cloned materials.

Verify as a lifecycle, not a still: screenshot the first canvas, mount the
second viewer (scroll it into view), scroll back, screenshot the first canvas
again, and compare mid-band ink. Equal ink before and after proves isolation;
a single screenshot of a freshly loaded page proves nothing, because the bug
only appears after the second mount.

## 1. Prove geometry reaches the screen

Swap every material for `MeshBasicMaterial` (unlit). If the shape appears in
flat colour, geometry, camera and framing are fine and the bug is in the light
or material path. If nothing appears, the problem is upstream (load, camera,
scale, visibility).

This one test separates "wrong model" from "wrong shading" and saves hours.

## 2. Read the live material state, do not infer it

Expose real values from inside `useFrame` once:

```ts
if (!(window as any).__dbg) {
  const m = Object.values(meshes.current)[0].material as THREE.MeshStandardMaterial
  ;(window as any).__dbg = {
    color: m.color.getHexString(), ei: m.emissiveIntensity,
    metal: m.metalness, side: m.side,
    lights: scene.children.filter(x => (x as THREE.Light).isLight).map(l => l.type),
  }
}
```

Then read `window.__dbg` from Playwright. Guessing at lighting from screenshots
is what turns this into a day-long bug.

## 3. NaN poisons the material

`emissiveIntensity: NaN` renders black no matter how many lights exist. Came
from a highlight loop doing `baseI + 0.85` where `baseI` was `undefined`.
A guard keyed on the wrong field is the usual cause:

```ts
// WRONG: the setup pass already set baseEmissive, so this never runs
if (!m.userData.baseEmissive) { m.userData.baseEmissive = ...; m.userData.baseEmissiveI = ... }
// RIGHT: key the guard on the field you actually read
if (typeof m.userData.baseEmissiveI !== 'number') { ... }
```

## 4. metalness > 0 with no environment map = black

Metallic PBR has nothing to reflect. Either supply an environment or set
`metalness: 0` and separate materials by hue/roughness.

Do NOT reach for `<Environment preset="studio" />`: it fetches a ~1 kB HDR from
`raw.githack.com` at runtime. Offline or behind a slow CDN it fails silently and
the model goes black. Build a local environment from `<Lightformer>` children,
or just use matte materials.

`metalness: 0` is a global clamp, not a per-part verdict. Applying it to an
exported assembly throws away the metals, the emissive display and every coloured
indicator at once — the model survives but reads as an untextured blockout.
Clamp per material (`Math.min(mat.metalness ?? 0, 0.2)`) and only when there is
no environment map.

## 4b. A whole-file material override destroys the asset's own material signal

Repainting every mesh from a local `FINISH`/lookup table keyed on component name
is the single fastest way to make a real assembly look like a placeholder box.
Symptom: the geometry is right (parts, counts, silhouettes all correct) but every
part is the same flat tone, the display is not lit and the status LEDs have no
colour. The override silently matched only the handful of names in the table.

Before replacing any material, count what the file actually ships:

```python
# after the glTF JSON chunk
len(gltf['meshes']), len(gltf['materials'])   # e.g. 278 meshes, 93 materials
```

If the file has an order of magnitude more materials than your lookup table has
entries, the table is the bug. Keep the exported materials and adjust only what
three.js requires: `side`/`shadowSide = DoubleSide` (mixed winding, see §5) and
the metalness clamp (§4). A palette override is legitimate only for a model that
ships with no usable materials at all — and then it must cover every name.

This also breaks part-picking: hotspots and highlighting keyed on mesh name find
nothing once names are replaced or dropped. If you re-export through
`GLTFExporter`, mesh names are taken from the object — in a round-trip through
`useGLTF` they can arrive empty, and the fix is to copy `mesh.name` onto the node
before export. Verify names survive: count non-empty `nodes[].name` and confirm
one distinctive component (a display, a connector) is still findable by name in
the output.

## 5. SketchUp exports have mixed winding

Measured 60% of enclosure face normals pointing outward, i.e. 40% inward. With
`side: FrontSide` you see through the shell. With `DoubleSide` the inward faces
are lit from behind and read black.

Verify winding deterministically with signed volume, not by counting normals:

```python
vol = sum(v0.dot(v1.cross(v2)) / 6.0 for each triangle)
# volume > 0 => outward, volume < 0 => inside-out
```

Run `bpy.ops.mesh.normals_make_consistent(inside=False)` on every joined part
and re-export.

## 6. "Ghostly / transparent" is usually open geometry, not a material

Check boundary edges with `bpy`:

```python
edge_use = Counter()
for p in me.polygons:
    vs = list(p.vertices)
    for i in range(len(vs)):
        a, b = vs[i], vs[(i + 1) % len(vs)]
        edge_use[(min(a,b), max(a,b))] += 1
boundary = sum(1 for v in edge_use.values() if v == 1)
```

The real enclosure measured **62,910 boundary edges**: it was an open assembly
of panels, so you looked straight through the front into the interior. No
material change fixes that. Either build a closed skin, or present it honestly
as an exploded assembly.

**Prove which of those two you have by isolating the shell.** Hide every non-body
mesh, re-render, and look: if the enclosure alone renders NOTHING, there is no
closed shell in the file to close, and any "just close the front" plan requires
new geometry. That one probe settles it — feasibility questions about an asset
("can we present it closed?") are answered by suppressing the other parts, not by
inspectng the source or asking a vision model.

Corollary for cutaways: when the file genuinely has no closed shell, presenting it
open is a DESIGN decision that needs to be stated on the page — an unlabelled open
front reads as a broken door, the same asset with an "open view" label and a
caption naming the internal parts reads as an engineering cutaway. The geometry is
identical; only the framing text changes the interpretation.

Also check for **coincident duplicate shells** (two parts with identical
bounding boxes). Those z-fight and look milky. Inset one by ~0.6%.

**Never delete or hide a "duplicate" shell until you have proved what it is.**
Two nodes sharing a transform are often not duplicates at all: a SketchUp export
emits one node per layer AND per scene object, so the second copy of a panel can be
the panel itself, and hiding it opens a hole in the enclosure. The tell is
geometric: hide the suspect set, re-render, and compare the silhouette against the
visible shell. If corners open up, the hidden nodes were wall panels — restore them
and fix the z-fight instead. Panel gaps that read as floating/misaligned parts
usually mean the OPPOSITE of "hide the extras": the walls were there, and the
previous pass removed them. When a file is a technical assembly with panels
modelled apart, the honest presentation is a labelled open view (§6 corollary),
not a doctored shell.

## 7. Degenerate instances invent fake geometry

An SKP export carried six Peltier instances stretched from 40 mm to ~714 mm,
which produced a fake 823 mm "tower" that does not exist in the product. Filter
them by requiring BOTH a long axis and an extreme aspect ratio:

```python
if longest > 150 and longest / shortest > 20:  # degenerate
```

Neither test alone works. Absolute size deletes real 314 mm panels; aspect alone
deletes hundreds of legitimate flat 2-triangle decal planes (which score
millions-to-one).

A body-cluster filter is simpler and more robust than either: keep meshes whose
world-space centre is within roughly ±400 mm of the assembly centre and drop the
rest. Scenery and runaway instances are hundreds to thousands of mm away, so one
distance test removes both without any size heuristics.

## 7b. Look for an existing full export before rebuilding the part list

A 13-mesh "synthetic skin" was invented to wrap real internals while a 304-mesh
export of the same assembly already existed in a sibling project — the real
cabinet had an open front, a water tank in the lower bay and a display plus four
status LEDs, none of which the skin represented. Search the user's other project
dirs for an already-exported `.glb`/`.gltf` of the same asset before writing a
generator. If one exists but carries scenery, filter it (§7) rather than
rebuilding geometry by hand.

Part positions for hotspots and exploded views must be MEASURED from the export's
world-space bounds per component, dumped once into a data file, and never
hand-typed — the previous values belonged to the deleted model and put hotspots
inside empty space. Keep the dump script next to the skill or the project so the
numbers can be regenerated after any model change.

### 7c. Hotspots are a SECOND source of truth for position — never move the model

Measured part centres are in the model's own coordinates. The moment the rig
re-centres the model (`model.position.x -= ctr.x`, the usual "normalise to origin"
step), every hotspot declared with those raw coordinates is left behind in the old
space. The failure is silent and looks like "the pins do not work": the pins
render, have correct labels, throw no errors, and simply project far outside the
stage. Measured on a 701px-wide stage: pins landed at x ≈ 950, only 4 of 19 inside
the frame — the hotspots had never been usable.

Do not re-centre the model to fit the camera. Aim the camera at the model's real
centre instead, so geometry and hotspots share one coordinate space by
construction:

```ts
// WRONG: shifts the geometry away from every measured part position
model.position.x -= ctr.x
model.position.z -= ctr.z
target.current.set(0, sz.y * 0.5, 0)

// RIGHT: leave the geometry where PARTS describes it, move the aim point
target.current.set(ctr.x, bb.min.y + sz.y * 0.5, ctr.z)
```

Verify by projecting the pins, not by eye: count how many buttons land inside the
canvas rect (`.getBoundingClientRect()` vs the canvas rect). A number under ~80%
means the two coordinate spaces disagree — 4/19 before the fix, 16/19 after.

That ratio is also the quickest way to tell a coordinate bug from a framing bug:
if the model renders centrally but the pins cluster off one edge, the spaces are
mismatched; if both are off, it is the camera fit.

## 8. Judge by pixels, not vision prose

Vision models contradict themselves on a mid-grey model against a pale stage, and
`canvas.toDataURL()` on an alpha canvas reads black. Measure instead:

- row/column ink profiles for the rendered silhouette's aspect and margins
- exact colour census (`Counter` on quantised RGB) for near-black share
- full-page Playwright screenshots, then crop

**Crop MID-FRAME to decide whether the subject rendered at all.** A stage with a
contact shadow and a vignette has a dark band along the bottom edge; a whole-canvas
"ink %" then reports 8-10% on a completely EMPTY stage, which reads as "the model
is there" when nothing is drawn. Take the ink of the middle band only (`y` from
~15% to ~80% of the canvas) and treat the shadow strip as chrome:

```python
mid = im.crop((0, int(H*0.15), W, int(H*0.8)))
ink = sum(1 for v in mid.convert('L').get_flattened_data() if v < 190) / (mid.width*mid.height)
# ~0.0% => nothing rendered. Several % => geometry is on screen.
```

An ASCII ink map (24x16 grid of `#`/`+`/space) then tells you WHERE: a dense block
in the centre is a model, a single dark row at the bottom is the shadow, and a
copy of the UI chrome in a corner is neither. Use it before reaching for a vision
model, and use it to double-check any vision verdict that disagrees with the
measurement — one of the two is wrong, and the pixels are the one that is not.

## 8b. "The front is open" can be a transparency-sort artefact, not geometry

A `MeshStandardMaterial` with `transparent: true` is drawn in a separate pass and
depth-sorted per OBJECT, not per fragment. An opaque box left permanently
transparent therefore draws its own back faces through its front face, which
reads exactly as a front door swung open — and swapping the material for an
opaque one makes the "door" close with no geometry change at all.

If a shell must fade (to reveal internals) but must look solid when it is not
fading, toggle the flag with the value instead of setting it once:

```ts
const solid = mat.opacity > 0.98
mat.transparent = !solid
mat.depthWrite = solid
```

Distinguish the three causes before editing anything: an opening in the geometry
(§6 boundary edges), coincident duplicate shells (§6), or this sorting artefact.
Hiding meshes to "close" a door that is a sort artefact makes it look worse, not
better.

## 8c. Part selection: map by the export's group names, not by bounding-box overlap

A click-to-focus viewer that decides "which meshes are this part" by testing
`partBox.intersectsBox(meshWorldBox)` includes every oversized slab that merely
crosses the box: selecting a sensor pulled in five enclosure panels, so the zoom
framed a wall and the user reported "the walls are broken" / "it zooms to nothing".
Size filtering does not rescue a spatial matcher — the correct membership is in the
file. Name the groups at export time and map part -> name there; keep the box only
as a fallback.

When you must use a box, two arithmetic traps make it useless:

- **Pad by a FRACTION of the part span** (`pad = span * 0.15`). A pad written as
  `span * 1.15` ADDS 115% and the allowed box ends up larger than the whole unit,
  so nothing is ever rejected — the filter reports success while changing nothing.
- **Reject scenery by relative size, not absolute.** A mesh whose longest axis is
  a multiple of the part's own span is not the part, whatever its coordinates say.

Verify membership numerically, never by eye: the union world box of the kept meshes
must match the part's declared dimensions. A "sensor" union of 176x255x159 mm
against a declared 31x48x115 mm is the leak. Also read the kept meshes' own sizes —
a group of 1x0x0 mm meshes is the hotspot pins, not the component, and selecting it
zooms to a point in space.

## 8d. Selection is an explicit state, not a return to the material's base opacity

If selecting a part only fades the OTHERS, the selected mesh stays at whatever
transparency its glTF material shipped with: translucent source materials read as
ghosted at the exact moment the user expects a highlight, and the surrounding slabs
draw through it. Drive selection from the flag, not from a "did it settle back to
base" test:

```ts
const solidSelection = picked && mat.opacity > 0.999
const restored = !picked && Math.abs(mat.opacity - baseOpacity) < 0.001
if (solidSelection) mat.opacity = 1
else if (restored) mat.opacity = baseOpacity
mat.transparent = solidSelection ? false : restored ? baseTransparent : true
mat.depthWrite = solidSelection ? true : restored ? baseDepthWrite : false
```

The `restored` heuristic must be gated on `!picked`. Without that gate a part whose
base opacity is below 1 never satisfies the epsilon test, so it is never returned to
the opaque pass and permanently renders depth-sorted (the §8b artefact) as flat grey.

Assert the selection from inside the frame loop rather than from a screenshot: count
solid vs dimmed meshes (a selection of 45 kept meshes produced `solid=45,
ghosted=233`), the camera radius before vs after (0.529 -> 0.324 is a real push-in;
`r` unchanged means the projection math divides where it should multiply), and the
kept meshes' NDC bounds (±0.46..0.41 = centred and framed). Vision misreads exactly
this state: it calls a ghosted model "a Liebherr fridge", calls flat slabs "the
part", and describes a solid selection as "flat grey" — measure, then look.

A single sample right after the click measures a TRANSITIONAL frame: opacity and
radius are still lerping, so one part intermittently reports "not faded / not
centred" while the same part passes on the next run. Poll the frame-loop values until
they stop changing (or until the radius is within ~1% of its target) before
asserting, and only then compare meshes and NDC bounds. Treat a single-part failure
in a 12-part sweep as a settle-timing defect first and a geometry bug second.

## 9. Do not trust a bundle you have not verified

Repeated "no change" results across four real edits means the served asset is
stale. Confirm before debugging further:

```bash
curl -s http://127.0.0.1:PORT/ | grep -o 'assets/[a-zA-Z0-9._-]*\.js'
grep -l '<marker string from your change>' dist/assets/*.js
```

## Isolation harness worth keeping

A plain three.js page loading the same GLB with `AmbientLight` + two
`DirectionalLight`s proves whether the asset is good. Serve it with
`python3 -m http.server` from the `public/` dir: `npx serve` and Vite both
rewrite or redirect `.html` paths, so a probe page silently returns the SPA
shell and never runs.

## Exploded views: scale to the body

Part offsets must be measured from the model's real centre and scaled to its
smallest dimension. Offsets left over from an older (wrong) model size produced
parts that barely moved; pushing them far enough to read threw them outside the
camera frustum and the canvas looked empty. Pad the camera ~28% in exploded
mode.
