# R3F, Animation, and Performance Reference

Detailed Three.js / React Three Fiber motion patterns, instancing, disposal, and post-processing.

## AnimationMixer: full lifecycle

```js
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

let mixer;
const actions = {};
let current;

new GLTFLoader().load('character.glb', (gltf) => {
  scene.add(gltf.scene);
  mixer = new THREE.AnimationMixer(gltf.scene);
  for (const clip of gltf.animations) {
    const action = mixer.clipAction(clip);
    actions[clip.name] = action;
  }
  current = actions['Idle'];
  current.play();
});

function play(name, dur = 0.4) {
  const next = actions[name];
  if (!next || next === current) return;
  next.reset().setEffectiveTimeScale(1).setEffectiveWeight(1).play();
  current.crossFadeTo(next, dur, false);   // warp=false → linear weight blend
  current = next;
}

// One-shot (non-looping) action, e.g. a jump that returns to idle:
function playOnce(name, returnTo = 'Idle') {
  const a = actions[name];
  a.setLoop(THREE.LoopOnce, 1);
  a.clampWhenFinished = true;
  a.reset().play();
  const onFinish = (e) => {
    if (e.action === a) { mixer.removeEventListener('finished', onFinish); play(returnTo); }
  };
  mixer.addEventListener('finished', onFinish);
}

// In the render loop:
const clock = new THREE.Clock();
renderer.setAnimationLoop(() => {
  const dt = clock.getDelta();
  if (mixer) mixer.update(dt);              // MUST pass delta, not elapsed
  renderer.render(scene, camera);
});
```
Common bug: passing elapsed time instead of delta to `mixer.update` makes clips race ahead. Always pass `clock.getDelta()`.

Partial-body blending: set `action.setEffectiveWeight(w)` and play multiple actions simultaneously; use `THREE.AnimationUtils.subclip` to extract a frame range.

## useFrame patterns (R3F)

```jsx
useFrame((state, delta) => {
  // state.clock.elapsedTime  – seconds since start
  // state.pointer            – normalized mouse (-1..1) in x/y
  // state.camera, state.scene, state.gl (renderer)
  ref.current.rotation.y += delta * 0.5;                       // frame-independent

  // Parallax toward pointer with damping:
  const tx = state.pointer.x * 0.5, ty = state.pointer.y * 0.5;
  ref.current.position.x += (tx - ref.current.position.x) * (1 - Math.exp(-6 * delta));
  ref.current.position.y += (ty - ref.current.position.y) * (1 - Math.exp(-6 * delta));
});
```
Pass a priority as the second arg (`useFrame(cb, 1)`) to control execution order or take over rendering. drei's `useAnimations(animations, group)` returns `{ actions }` for the mixer-based playback above without manual setup.

## Scroll-linked camera with drei ScrollControls

```jsx
import { Canvas } from '@react-three/fiber';
import { ScrollControls, useScroll, Scroll } from '@react-three/drei';
import { useFrame } from '@react-three/fiber';

function Rig() {
  const scroll = useScroll();
  useFrame((state) => {
    const p = scroll.offset;                  // 0..1 scroll progress
    state.camera.position.y = -p * 10;
    state.camera.position.z = 5 - p * 3;
    state.camera.lookAt(0, -p * 10, 0);
  });
  return null;
}

export default () => (
  <Canvas dpr={[1, 2]}>
    <ScrollControls pages={3} damping={0.2}>
      <Rig />
      {/* 3D content here; <Scroll html> for DOM that scrolls with it */}
    </ScrollControls>
  </Canvas>
);
```
`scroll.offset` is the eased 0→1 progress; `scroll.range(start, distance)` returns 0→1 for a sub-section, and `scroll.curve(start, distance)` gives a smooth in/out bell — useful for fading elements in and out of viewport ranges.

Vanilla equivalent: read `window.scrollY / (scrollHeight - innerHeight)` on scroll, store as a goal, and damp the camera toward it in the loop. Pair with a `CatmullRomCurve3` and `curve.getPointAt(p)` for a smooth camera path.

## InstancedMesh: per-frame animation with color

```js
const count = 4000;
const inst = new THREE.InstancedMesh(
  new THREE.SphereGeometry(0.05, 8, 8),
  new THREE.MeshStandardMaterial(),
  count
);
inst.instanceMatrix.setUsage(THREE.DynamicDrawUsage);  // hint: updated each frame
scene.add(inst);

const dummy = new THREE.Object3D();
const color = new THREE.Color();
const seeds = Array.from({ length: count }, () => Math.random() * 10);

renderer.setAnimationLoop(() => {
  const t = clock.getElapsedTime();
  for (let i = 0; i < count; i++) {
    const a = i * 0.01 + t;
    dummy.position.set(Math.cos(a) * 3, Math.sin(seeds[i] + t) * 2, Math.sin(a) * 3);
    dummy.rotation.set(t, t * 0.5, 0);
    dummy.updateMatrix();
    inst.setMatrixAt(i, dummy.matrix);
    color.setHSL((i / count + t * 0.05) % 1, 0.6, 0.5);
    inst.setColorAt(i, color);
  }
  inst.instanceMatrix.needsUpdate = true;
  if (inst.instanceColor) inst.instanceColor.needsUpdate = true;
  renderer.render(scene, camera);
});
```
For static instances, set matrices once and never touch `needsUpdate` again. Call `inst.computeBoundingSphere()` after setting matrices so frustum culling works. R3F: `<instancedMesh args={[geo, mat, count]} />` and a ref; same `setMatrixAt` API in `useFrame`.

## Pixel ratio and adaptive resolution

```js
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));  // never render at 3x on phones
```
For heavy scenes, lower internal resolution and let CSS upscale, or use drei `<PerformanceMonitor>` (R3F) to drop `dpr` when fps falls:
```jsx
import { PerformanceMonitor } from '@react-three/drei';
const [dpr, setDpr] = useState(1.5);
<Canvas dpr={dpr}>
  <PerformanceMonitor onIncline={() => setDpr(2)} onDecline={() => setDpr(1)} />
</Canvas>
```

## Dispose on unmount (vanilla)

R3F disposes automatically. For vanilla Three, clean up to avoid GPU leaks:
```js
function disposeScene(obj) {
  obj.traverse((node) => {
    if (node.geometry) node.geometry.dispose();
    if (node.material) {
      const mats = Array.isArray(node.material) ? node.material : [node.material];
      for (const m of mats) {
        for (const key in m) {                       // dispose any texture properties
          const v = m[key];
          if (v && v.isTexture) v.dispose();
        }
        m.dispose();
      }
    }
  });
}
function teardown() {
  renderer.setAnimationLoop(null);
  disposeScene(scene);
  renderer.dispose();
  renderer.forceContextLoss?.();
  renderer.domElement.remove();
}
```

## Post-processing: bloom and depth of field

### Vanilla (EffectComposer)
```js
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';

const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(
  new THREE.Vector2(innerWidth, innerHeight),
  0.8,   // strength
  0.4,   // radius
  0.85   // threshold (only pixels brighter than this bloom)
);
composer.addPass(bloom);
composer.addPass(new BokehPass(scene, camera, { focus: 5.0, aperture: 0.0002, maxblur: 0.01 }));

renderer.setAnimationLoop(() => composer.render());   // render composer, not renderer
addEventListener('resize', () => composer.setSize(innerWidth, innerHeight));
```
For bloom to show, give emissive materials `emissiveIntensity > 1` or use HDR colors; only values above `threshold` bloom. Composer adds passes — keep DPR capped, post-processing is fill-rate heavy.

### R3F (@react-three/postprocessing)
```jsx
import { EffectComposer, Bloom, DepthOfField } from '@react-three/postprocessing';
<Canvas dpr={[1, 2]}>
  {/* scene */}
  <EffectComposer>
    <Bloom intensity={0.8} luminanceThreshold={0.85} mipmapBlur />
    <DepthOfField focusDistance={0.02} focalLength={0.05} bokehScale={3} />
  </EffectComposer>
</Canvas>
```
`mipmapBlur` on Bloom is faster and softer than the legacy blur. DepthOfField is expensive on mobile — gate it behind a capability check or disable below a DPR/fps threshold.

## Component explorer: name-based part resolution, focus zoom, and dimming

Making a product viewer interactive (click a component -> camera frames it, the rest recedes) fails first in the MAPPING, not the camera. Do these in order.

### 1. Resolve parts by export names, with exclusive membership

A hotspot box is a documentation contract: world centre plus size with clearance. Using box intersection as the membership test pulls in every wall or panel whose bounds happen to cross that volume, so a 30 mm sensor "group" measures the whole enclosure and the zoom frames slabs. glTF exports keep the source node names, so name-match the hardware groups and keep spatial membership only for a generic leftovers row:

```ts
const MATCHERS: Partial<Record<PartId, RegExp>> = {
  sensor: /dht11|vl53l0x/i,
  controller: /esp32/i,
  relay: /relay_module/i,
  display: /display/i,
  enclosure: /^mesh_[1-5]_root_layer0_/i,
}

// Build the named set once, then let the generic row skip it.
const named = new Set<THREE.Mesh>()
model.traverse((o) => { if ((o as THREE.Mesh).isMesh && Object.keys(MATCHERS).some((id) => MATCHERS[id]!.test(o.name))) named.add(o as THREE.Mesh) })
// per part: named -> push on name match; generic -> skip `named.has(m)` and shells, then test the box
```

Membership must be EXCLUSIVE. One mesh inside two parts is the bug that makes selection look inert: the explode traversal moves it twice, the emissive pass overwrites its highlight with the second part's state, and clicking part A visibly highlights part B's geometry. The generic row excluding the named set and the shells is what makes it exclusive.

**Pad by a fraction of the span, never a multiplier.** `allowed.expandByScalar(span * 1.15)` on a 115 mm part adds 132 mm on EVERY side, which is larger than the whole enclosure — so every wall passes the membership test and the part resolves to the housing. The code reads as a deliberate 15% tolerance and the bug only shows in the union numbers. Use `span * 0.15`, and re-measure the union after changing any pad: the union is the only signal that the pad is wrong.

Prove the mapping before touching the camera. Compute each part's union box from its resolved meshes and compare against the part's declared size:

- relay union ~10x12x23 mm against a 31x48x115 mm declared box = the actual small component;
- sensor union ~176x255x159 mm = the whole enclosure, i.e. structure leaked in and the matcher is wrong.

If the union matches the declared size, resolution is right and any remaining visual complaint is framing. Instrument by painting the resolved set one saturated hue: zero pixels of that hue means the resolution failed (off-screen, hidden, or empty), which vision reports as "flat gray" or "too faint" and never as "wrong meshes".

### 2. Focus distance from the part, never from the whole-unit fit

```js
const span = Math.max(size.x, size.y, size.z)                 // resolved UNION of the part
const focusR = Math.max(span / (2 * 0.62 * Math.tan(halfFov)), fitR * 0.2)
```

Two traps that both present as "the zoom does nothing":

- clamping against the full-unit fit radius (`Math.max(fitR, rPart)`) pins the camera at the wide shot, because a part is always smaller than the unit;
- dividing the span by the fill fraction (`span / fill`) instead of `span / (2 * fill * tan)` moves it the WRONG way and pushes the camera back.

The `fitR * 0.2` floor stops a 1 mm LED from putting the camera inside the enclosure. Keep aim point and radius driven by ONE focus scalar so selecting a second part glides, and so deselect glides home:

```js
focus.current += ((active ? 1 : 0) - focus.current) * Math.min(1, dt * 3.2)
const look   = unitTarget.clone().lerp(partCentre, focus.current)
const radius = THREE.MathUtils.lerp(fitR / zoom, focusR / zoom, focus.current)
```

Centre on the resolved meshes' own union centre, not the hotspot's `at` coordinate — the box carries authored clearance and can sit off the geometry.

### 3. Dim everything else, restore exactly

Mutate per-mesh cloned materials (a CAD export shares materials, so mutating the shared one ghosts every mesh using it). Capture the original flags on the way down and restore them on the way back:

```js
if (!m.userData.dimmed) {
  m.userData.baseTransparent = mat.transparent
  m.userData.baseDepthWrite  = mat.depthWrite
  m.userData.dimmed = true
}
mat.opacity += (0.14 - mat.opacity) * k
mat.transparent = true; mat.depthWrite = false
// restore: lerp to 1, then at >0.98 snap flags back and clear userData.dimmed
```

Shells need their own scale factor, not the same 0.14: a front panel sits between the camera and the picked part, so 12% shell over the subject washed it to near-white (measured: the stage's dark-pixel floor lifted from 138 to 192). Drop non-subject shells to ~0.02 and below the `visible` cutoff so they leave the draw entirely, keep the selected shell at 1, and keep the 0.12 ghost for exploded view where the shell is part of the subject. An opaque shell must also leave the transparent pass (`transparent = opacity < 0.98`, `depthWrite = !transparent`) or it renders its own interior through its front face.

Do not fade the selected meshes into the same "dimmed" bucket and then try to brighten them separately — carry an explicit `keep` Set of resolved meshes and branch on `keep.has(mesh)` first.

**A mesh hidden by an earlier pass can never be revealed by opacity work.** When the selected part shows a HOLE and the camera/opacity counters all read correct, enumerate the meshes intersecting the part's box and check `visible` on each: a duplicate-cleanup pass that set `visible = false` on enclosure panels is not undone by any amount of transparency math, and the symptom (hero has a gap, cutaway and exploded view still work because they use a different set) points at missing geometry rather than at dimming. Restore the meshes, then re-verify.

### 4. Exploded view: world offsets are not local positions

Exported meshes usually sit under a root node with a scale (e.g. `0.001` for mm-authored CAD). `mesh.position` is LOCAL; adding a world-space offset ("push each part 75 mm outward") directly to it moves the part by 75 m and it leaves the frame. Convert through the parent:

```js
const worldGoal = baseWorld.clone().add(dir.multiplyScalar(0.075))
const localGoal = parent.worldToLocal(worldGoal.clone())
mesh.position.lerp(localGoal, k)
```

Cache each mesh's base LOCAL position once (restore path) and its base WORLD position for the direction maths; mixing the two silently compounds scale error every frame.

### 5. Verify with counters, not with vision

Vision misreads these states consistently: it called a zoomed part "a Liebherr fridge", "flat gray" and "the full device" in consecutive shots of the same correct frame. Log from the frame loop and assert instead:

- solid vs dimmed mesh counts (e.g. `vis=45/45` solid, 233 dimmed);
- `camera.position.distanceTo(look)` before and after selection (0.529 -> 0.324 = 1.64x push-in is a real zoom; unchanged = the clamp bug);
- the kept meshes' NDC extent (`world_to_camera`-style projection) to confirm the subject sits centred rather than off-frame.

A pixel-diff between unselected and selected states is the cheapest smoke test (20-40% of pixels changing is normal for a 1.6x push-in), but it cannot tell "zoomed" from "cropped": pair it with the solid-count and the camera radius.

## Product viewer: settle GLB orientation from the file, then frame from its box

A `.glb` can be upright in Blender and arrive lying down in three.js. Orientation is a property of the served FILE, so prove it from the file's own numbers before touching the camera — no camera tuning fixes a rotated mesh, and "fixing" the viewer then moving the model is how the same bug survives several rounds.

### 1. Read the served world bbox and every rotation node

Compute world extents from the glTF JSON — accessor `min`/`max` PLUS each node's `translation`. Accessor boxes alone ignore node transforms and will report the wrong axis as tall.

```python
import json, struct
with open('public/model.glb','rb') as f: d = f.read()
clen, _ = struct.unpack('<I4s', d[12:20]); j = json.loads(d[20:20+clen]); acc = j['accessors']
lo, hi = [1e9]*3, [-1e9]*3
for n in j['nodes']:
    if 'mesh' not in n: continue
    T = n.get('translation', [0, 0, 0])
    for p in j['meshes'][n['mesh']]['primitives']:
        a = acc[p['attributes']['POSITION']]
        for i in range(3):
            lo[i] = min(lo[i], a['min'][i] + T[i]); hi[i] = max(hi[i], a['max'][i] + T[i])
size = [round(hi[i]-lo[i], 3) for i in range(3)]
print(size, 'tall axis', max(range(3), key=lambda i: size[i]), 'base Y', round(lo[1], 3))
print('rotation nodes:', [(n.get('name'), n.get('rotation')) for n in j['nodes'] if n.get('rotation')])
```

For a standing product: `tall axis == 1` (Y), `base Y == 0.000`, `rotation nodes: []`. Anything else is the bug, and it is in the asset, not the camera.

### 2. Never pre-rotate AND let the exporter convert

Blender is Z-up, glTF is Y-up, and `export_yup=True` already performs that conversion. Adding your own `-90°` about X on top double-applies it: the file ships a `root` rotation node and renders **inverted, hanging below `y=0`**, while the camera looks at the space above it. Bake the intended orientation into the geometry (`transform_apply`) and ship with zero rotation nodes — then the bbox is the truth.

### 3. If the served tall axis is Z, rotate the source geometry, not the viewer

`export_yup` maps Blender `(x,y,z)` to glTF `(x, z, -y)`. A column authored on Blender `+Y` therefore comes out on glTF `+Z` — lying down. Rotate the parts `+90°` about X **and apply** before export so the column sits on Blender `+Z`, which exports to glTF `+Y`. Verify with the probe from step 1 after every export; do not infer it from a render.

### 4. Delete the importer's `root` empty

Blender's glTF importer creates a `root` empty carrying a rotation. Parent your parts to it and every node inherits it, so the rotation you did not write appears in the shipped file. Unparent parts (`o.parent = None`) and delete stray `EMPTY` objects before export.

### 5. Frame from the measured box — a hardcoded radius cannot be correct

Derive the orbit distance from the vertical fov and the model's own size, and recompute on resize:

```js
const halfFov = THREE.MathUtils.degToRad(camera.fov / 2)
const rY = (size.y / (2 * Math.tan(halfFov))) / fill         // fill ≈ 0.8..0.9
const rX = (size.x / (2 * Math.tan(halfFov) * camera.aspect)) / 0.7
const radius = Math.max(rY, rX)
```

**Divide by the fill fraction; never multiply a headroom factor into the numerator.** Multiplying shrinks the subject instead of padding it (`h * 1.22` fills 82%, then any settle animation shrinks it again), and the two errors compound. Apply the arrival settle to the camera position, never to the fitted radius — the settled radius is what the user finally sees, so every measurement of the unsettled one is wrong.

**Never store a pre-solved distance in a ref — store the half-extents and solve every frame.** A radius solved inside an effect captures `camera.aspect` at whatever moment that effect happened to run, and the aspect is not settled at mount (the canvas is still sizing) so the same effect re-runs to a different answer later. Measured on one product viewer: `fitR` was 0.6085 on first paint and 0.4810 after the user scrolled away and back — the camera silently pulled 21% closer and the subject changed size for no reason the user could name. Keep `halfExtent = new THREE.Vector3(...)` set once from the bbox, and solve `Math.max(hy / tan(halfFov) / fill, hx / (tan(halfFov) * cam.aspect) / fillX)` in `useFrame`. Then a remount, a re-run effect, or a resize all converge on the same framing by construction, with no cache to invalidate.

**Guard a once-only effect with an explicit flag, never with `if (!ref.current)`.** `useRef` defaults are usually truthy (`useRef(1.9)` for a radius, `useRef(1)` for a scale), so `if (!fitR.current)` never fires and the computed value is never written — the component runs forever on the placeholder, which presents as "the camera is just wrong" and survives any amount of tuning. Use `const fitDone = useRef(false)` and test that:

### 6. Aim at the mass, not the geometric midpoint

A tall assembly with a heavy head plus a hairline column has almost no geometry at mid-height, so targeting `size.y / 2` frames air. Dump per-component world heights first and target where the pixels actually are:

```python
for n in j['nodes']:
    if 'mesh' not in n: continue
    name = j['meshes'][n['mesh']]['name']
    a = acc[j['meshes'][n['mesh']]['primitives'][0]['attributes']['POSITION']]
    print(f'{name:12s} Y {a["min"][1] + n.get("translation",[0,0,0])[1]:.3f} .. '
          f'{a["max"][1] + n.get("translation",[0,0,0])[1]:.3f}')
```

When a `2 mm` column spans the full height and the `160 mm` control head holds all the volume, target the head and set the radius from the head's extent with room for the column to read. A physically thin part cannot be made to look solid by camera choice.

### 7. Verdict by pixel measurement, not vision

**Never judge a WebGL canvas from an element-clipped screenshot.** `WebGLRenderer` defaults to `preserveDrawingBuffer: false`, so the backbuffer is cleared after each paint: a capture taken outside a paint (Playwright's `clip:` path, element `.screenshot()`, most stitched/full-page shots) lands on a cleared buffer and saves a **blank canvas with the DOM overlays painted on top** — badges, captions and the info card all present, the model missing. It is indistinguishable from a real render failure and it flips between runs, which is what makes it so expensive: the same panel reads "device visible" on an unclipped viewport shot and "blank" on a clipped one, and every iteration you spend on camera maths is wasted. Before concluding anything from a capture:

- Take an **unclipped viewport screenshot** first and crop it in PIL/numpy instead of passing a clip rect;
- Or enable `gl={{ preserveDrawingBuffer: true }}` for the duration of the probe (it costs a frame copy — revert after) and confirm the result changes;
- Corroborate with a number that cannot be faked by the capture path: `useThree().gl.info.render.triangles`, a `window.__probe` read of `camera.position`/`fitR`, or a non-background pixel count over the full page rather than a cropped stage.

If a blank stage only ever appears in clipped captures and never in a full-viewport one, the render is fine and the harness is lying. Say so instead of "fixing" the camera.

Vision reliably calls a correctly framed subject "too small and too low", and reads the same screenshot differently on two consecutive runs. Measure the rendered stage instead: sample pixels that differ from the stage colour, then report fill and centre — plus **where the mass is**, which is the number that exposes an inverted or edge-crushed model.

```python
import collections
lum = lambda i: (b[i] + b[i+1] + b[i+2]) // 3
px = [(x, y) for y in range(h - control_strip) for x in range(w)
      if b[(y*w+x)*3+2] - b[(y*w+x)*3] < 22 and lum((y*w+x)*3) < 232]
ys = [y for _, y in px]; xs = [x for x, _ in px]
rows = collections.Counter(ys); bulk = [y for y in rows if rows[y] > 40]
print('fills H', (max(ys)-min(ys))/(h-control_strip)*100,
      'cy', ((min(ys)+max(ys))/2)/(h-control_strip)*100,
      'bulk cy', ((min(bulk)+max(bulk))/2)/(h-control_strip)*100)
```

Targets: `fills H` ≈ 85–90%, `cy` ≈ 50%, `bulk cy` ≈ 50%. A model filling 90% of the height with `bulk cy` at 91% is **not** framed — the ink is a near-invisible column and the visible mass is crushed against one edge. That combination is the signature of an inverted asset, not of bad framing.

### 8. Debug from inside the running scene, once

When a render disagrees with the numbers, log the values the frame loop actually uses — `r`, `target.y`, `camera.position` — from `useFrame` into a `window.__probe` object and read it back over CDP. This distinguishes "the fit computed wrong" from "the fit computed right and something downstream overrode it" in one run, instead of guessing at which of five camera parameters moved.

## Diagnosing a flickering stage: read material flags, not pixels

A "the model flickers wildly" report cannot be settled by any pixel metric: every one of them is confounded by the camera moving. An oscillation metric (a pixel differing from both temporal neighbours across a frame burst) read ~2.5% with autorotate on and **exactly 0.0000%** with `prefers-reduced-motion`, and *rose* when the spin was frozen by hand — falsifying itself. Establish that before tuning anything.

**Expose the mesh list on load and count material flags.** The r3f store is not reachable from outside the canvas element, so attach the list where you build it:

```ts
meshList.current = list
;(window as unknown as { __mgMeshes?: THREE.Mesh[] }).__mgMeshes = list   // probe hook; remove before committing
```

Then count across every material in each state — idle, one part selected, and after a genuine deselect:

```js
let transparent = 0, noDepthWrite = 0, partial = 0
for (const o of window.__mgMeshes) for (const m of [].concat(o.material)) {
  if (!m) continue
  if (m.transparent) transparent++
  if (m.depthWrite === false) noDepthWrite++
  if (m.opacity !== 1) partial++
}
```

`IDLE 0 transparent` / `SELECTED 270 of 278` / `DESELECTED 0` is conclusive: the *selected* state legitimately ghosts everything else, so the bug is only a defect if the counts never return. Click empty canvas to deselect — clicking the same part twice **re-selects** and reads as a permanent degrade.

**The usual culprit is a lerp that never settles** (see the restore-on-equality rule below). Confirm with the flags before touching geometry.

Rejected runtime fixes, measured no better or worse — do not reach for them first: `polygonOffset` on bounding-box-coincident meshes (2.4% → 3.7%), `logarithmicDepthBuffer` (worse), tightening `near`/`far` from 0.02/20 to 0.25/6 (marginal). Coplanar duplicate meshes in a CAD export are real (33 bbox groups sharing all six extents, 68 of 278 meshes coincident) but biasing them at runtime does not fix the artefact.

**Also check compositor promotion and the renderer identity.** A permanently applied `will-change: opacity, transform` on a reveal wrapper pins the canvas into its own compositor layer for the life of the page; apply it only to the pre-animation state. And read `WEBGL_debug_renderer_info`'s `UNMASKED_RENDERER_WEBGL` before quoting any fps figure — a GPU-less headless box reports `SwiftShader` and its 4–6fps says nothing about the user's machine.

## A lerp toward a target never arrives — never gate a restore on equality

`value += (want - value) * k` approaches `want` asymptotically and never equals it. Any sibling condition testing arrival (`Math.abs(value - base) < ε`, `value === want`) stays false forever, so the state that was meant to be restored after the animation never is.

- Symptom shape: a per-frame opacity loop that fades toward a target and then decides `restored = |opacity − base| < ε` to put the material back into the opaque pass. The epsilon never trips, so every material is pinned `transparent = true, depthWrite = false` for the life of the page and hundreds of depth-sorted translucent meshes re-sort as the camera moves — reported by users as flicker.
- Fix: snap when the approach is visually finished, then compare exactly.
  ```ts
  mat.opacity += (want - mat.opacity) * k
  if (Math.abs(want - mat.opacity) < 0.004) mat.opacity = want
  const restored = !picked && mat.opacity === baseOpacity
  ```
- Applies to every lerp that gates state: camera focus, scroll progress, spring settle. Compare against the **target** (which you know), not a stale base, and snap before the branch.

## Selection, hotspots, and the explorer layer

Pair this with the "Component explorer" section above: that one covers what a click RESOLVES to and how the camera/dimming respond; this one covers highlight state, click stability, and verification once the mapping is correct.

Turning a viewer into a component explorer adds a second state system on top of the camera, and each of these failures looks like a framing or orientation bug from the outside.

### A highlight must be ADDITIVE, never a reset

Cloning every material and forcing `emissiveIntensity = 0` so the clone starts clean makes the DEFAULT state look highlighted and makes selecting a part look like it *cleared* the highlight - the exact inverse of intent, and it survives review because "something changed on click". Snapshot each material's own emission before mutating, then lerp toward `base + boost` when selected and back to `base` otherwise:

```js
if (!m.userData.baseEmissive) {
  m.userData.baseEmissive = mat.emissive.clone()
  m.userData.baseEmissiveI = mat.emissiveIntensity ?? 0
}
const wantI = selected ? baseI + 0.85 : baseI
mat.emissiveIntensity += (wantI - mat.emissiveIntensity) * k
mat.emissive.lerp(selected ? HIGHLIGHT : m.userData.baseEmissive, k)
```

Materials are shared between meshes in a CAD export, so per-mesh mutation fights itself: clone once per mesh (track it on `userData`), then only ever add. glTF materials that were authored with emission (sensors, displays) already carry a non-zero emissive - resetting them to zero is what inverts the whole state system.

### Never animate the camera while a hotspot must be clicked

Auto-rotate moves every DOM-projected hotspot every frame, so neither a real pointer nor Playwright can ever treat one as stable: `locator.click` retries "element is not stable" until it times out and the explorer reads as non-interactive, with zero errors to explain it. Pause spin on `pointerenter` of any hotspot and resume after a grace period (a timer, since only enter is reported), and keep a plain DOM index list in the panel as the deterministic control surface. An index list also gives keyboard and test users a target that never moves.

### Verify selection with the camera FROZEN

Two free-running frames are not comparable - a rotating subject changes the pixel histogram by an order of magnitude between shots and the check reports "highlight not visible" whichever way the code behaves. Turn auto-rotate off, screenshot, select, screenshot, then count pixels of the highlight hue and require a **directional** change (+15-20%), not an exact number.

### Y-tall is necessary but not sufficient - check which END the mass is on

A model can measure `[0.317, 0.823, 0.292]` with `base Y = 0.000`, pass every orientation check, and still be **upside down**: `+90` and `-90` about X both produce a tall bbox, so the extents cannot distinguish them. Dump per-component world heights and assert the heavy head sits at the TOP:

```
chassis   0.664 .. 0.823   <- head on top, correct
peltier   0.000 .. 0.799   <- column below it
```

A control head at `0.000 .. 0.159` on a 0.8 m near-empty column is a correctly-tall, inverted model. The camera then targets air above it and the result reads as "lying down" or "wrong orientation" no matter how the framing is derived - and rotating the exporter the other way is the fix, not another camera pass.
