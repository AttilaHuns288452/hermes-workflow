---

name: threejs-animation
description: Use when animating Three.js or React Three Fiber.
version: 0.1.0
---

> Source: https://github.com/iart-ai/webgl-animation-skills @ 50697d659fbf70152f48f9f8aadf1efe78bbdde1
> Imported into Hermes as MIT-licensed guidance. Upstream runtime commands are examples only; probe dependencies before execution.

# Three.js Motion (3D / WebGL)

Build real-time 3D motion for the web: animated scenes, camera moves, GLTF playback, instancing, scroll-linked 3D, and React Three Fiber. Optimize for smooth 60fps and clean disposal.

## When to use

- 3D hero sections, product viewers, interactive/scroll-linked 3D backgrounds.
- Playing and blending GLTF animation clips.
- Rendering many objects efficiently (particle fields, tiles, forests).
- Camera fly-throughs and scroll-driven camera moves.

## Minimal scene + render loop

```js
import * as THREE from 'three';
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(50, innerWidth / innerHeight, 0.1, 100);
camera.position.set(0, 0, 5);
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));   // cap DPR — critical for retina perf
document.body.appendChild(renderer.domElement);

const mesh = new THREE.Mesh(
  new THREE.IcosahedronGeometry(1, 0),
  new THREE.MeshStandardMaterial({ color: 0x44aaff, flatShading: true })
);
scene.add(mesh, new THREE.DirectionalLight(0xffffff, 2).translateZ(5),
          new THREE.AmbientLight(0xffffff, 0.4));

const clock = new THREE.Clock();
renderer.setAnimationLoop(() => {
  const dt = clock.getDelta();
  mesh.rotation.y += dt * 0.5;                            // frame-rate independent
  renderer.render(scene, camera);
});
addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
```

Use `clock.getDelta()` to make motion frame-rate independent (multiply rates by `dt`), and `setAnimationLoop` (works with WebXR and pauses on tab blur) instead of raw `requestAnimationFrame`.

## GLTF animation clips

Load a model, play clips through an `AnimationMixer`, and **update the mixer with delta time** every frame.

```js
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
let mixer, actions = {};
new GLTFLoader().load('model.glb', (gltf) => {
  scene.add(gltf.scene);
  mixer = new THREE.AnimationMixer(gltf.scene);
  gltf.animations.forEach((clip) => { actions[clip.name] = mixer.clipAction(clip); });
  actions['Idle']?.play();
});
// In the loop: if (mixer) mixer.update(dt);
```

Crossfade between two clips smoothly:
```js
function crossfade(fromName, toName, dur = 0.4) {
  const from = actions[fromName], to = actions[toName];
  to.reset().setEffectiveWeight(1).play();
  from.crossFadeTo(to, dur, false);                       // warping=false: linear weight ramp
}
```
For one-shot clips (e.g. a jump), set `action.setLoop(THREE.LoopOnce); action.clampWhenFinished = true;` and listen for `mixer.addEventListener('finished', ...)`.

## Camera lerp and scroll-linked motion

Smooth camera follow uses exponential interpolation toward a target. Frame-rate-correct damping:
```js
const target = new THREE.Vector3(0, 0, 5);
function dampVec(current, goal, lambda, dt) {
  current.lerp(goal, 1 - Math.exp(-lambda * dt));         // lambda ~ 3..8
}
// loop: dampVec(camera.position, target, 5, dt); camera.lookAt(0, 0, 0);
```

Scroll-linked camera: map `scrollY / maxScroll` (0→1) to camera position along a path. Update the goal on scroll, let damping smooth it.
```js
addEventListener('scroll', () => {
  const p = scrollY / (document.body.scrollHeight - innerHeight);
  target.set(0, p * -10, 5 - p * 3);                      // move down and in
});
```
Use `THREE.CatmullRomCurve3` and `curve.getPointAt(p)` for curved fly-throughs.

## Framing a single centered subject (globe, product, hero object)

A fixed camera distance frames differently at every aspect ratio: a radius-1 object that fits at 16:9 is cropped top and bottom on a phone. Derive the distance from the fov that actually limits you, and recompute on resize:

```js
const fitCamera = () => {                                   // R includes the glow/bounds shell
  const vFov = THREE.MathUtils.degToRad(camera.fov);
  const hFov = 2 * Math.atan(Math.tan(vFov / 2) * camera.aspect);
  camera.position.setLength((R * 1.18) / Math.sin(Math.min(vFov, hFov) / 2) * 1.06);
  controls.update();
};
addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
  fitCamera();
});
```

`setLength` keeps the orbit direction the user dragged to and changes only the distance. Raise `controls.maxDistance` above the portrait fit distance, or `controls.update()` clamps straight back and the subject re-crops on narrow viewports.

**A hardcoded camera radius is always wrong for a model you did not author.** Derive it from the model's own bounding box and the fov, dividing by the fill fraction (`h / (2 tan(fov/2)) / 0.85`) rather than multiplying a headroom factor into the numerator, and aim the target where the geometry's mass actually is rather than at its geometric midpoint. When the subject arrives rotated, lying down, or hanging below `y=0`, the fault is in the served file — read its node transforms and world bbox before touching the camera. Full procedure and pixel-verification loop: `references/r3f-and-perf.md`.

## Component explorer: pick a part, zoom to it, fade the rest

Clicking a component must resolve to the ACTUAL geometry, frame it, and leave every other mesh legible but recessed. Three rules carry the feature; the depth (probes, thresholds) is in `references/r3f-and-perf.md`.

- **Resolve parts by the export's node names, never by a spatial box alone.** A part's declared hotspot box is a placement contract with clearance, and it also intersects whatever large panel happens to cross it, so pure box membership hands back the enclosure instead of the component. Match `name` against the export's semantic groups (module / sensor / relay names survive glTF export), and keep the spatial fallback only for a deliberately generic "everything else" row that first excludes already-named meshes and shells. Prove the mapping before tuning anything: the kept meshes' UNION box must be within ~1.2x the part's declared size — a union as large as the whole unit means the matcher is grabbing structure. When the union is right but nothing renders, check the kept meshes' own dimensions next: a "sensor group" of 1x0x0 mm meshes is the hotspot markers, and the real component sits in another group. Pad the membership box by a FRACTION of the span (`span * 0.15`), never `span * 1.15` — a multiplier larger than the part makes the box bigger than the enclosure, so every wall passes and the part resolves to the housing.
- **Never hide or delete meshes you judged to be duplicates until an A/B render proves the assembly is still complete.** "Duplicate root" shells in a CAD export are often the ONLY copy of the enclosure panels; hiding `mesh_1_*` / `mesh_5_*` as redundant leaves the box open on exactly the faces the camera sees, and the gap reaches the user as "the walls are broken". Restore them and re-shoot BEFORE touching materials or the camera: a closed shell with one deliberate cutaway face matches the source model, three open faces never does. Judge the render, not the mesh names.
- **Derive the focus distance from the selected part, independent of the fit distance.** `r = span / (2 * fill * tan(fov/2))` with fill ~0.6: dividing by the fraction, or padding the span upward, pushes the camera BACK, and clamping the result against the whole-unit fit radius pins it at the wide shot so the "zoom" does nothing. Drive aim point and radius from one focus scalar so switching parts glides instead of cutting, and deselect glides back.
- **Dim by mutating per-mesh CLONED materials and restoring captured flags.** Capture `baseTransparent` / `baseDepthWrite` the first time a mesh is dimmed and restore them when opacity returns to 1, or deselect leaves the model permanently ghosted. Snapshot each material's own emissive and only ADD the highlight — never reset it. Shells that are not the subject go lower than the rest, because front panels sit between the camera and the part.

Verify with numbers: count solid vs dimmed meshes and log the camera radius, and paint the resolved set one unique saturated hue — zero pixels of that hue proves the RESOLUTION is wrong, which vision reports as "flat gray", "too faint" or as some other product entirely.

## Instancing for many objects

One draw call for thousands of identical meshes. Set per-instance matrices (and optional colors).
```js
const count = 5000;
const geo = new THREE.BoxGeometry(0.1, 0.1, 0.1);
const mat = new THREE.MeshStandardMaterial();
const inst = new THREE.InstancedMesh(geo, mat, count);
const dummy = new THREE.Object3D();
for (let i = 0; i < count; i++) {
  dummy.position.set((Math.random()-0.5)*20, (Math.random()-0.5)*20, (Math.random()-0.5)*20);
  dummy.updateMatrix();
  inst.setMatrixAt(i, dummy.matrix);
}
inst.instanceMatrix.needsUpdate = true;
scene.add(inst);
// Animate: update dummy per instance, setMatrixAt, then needsUpdate = true each frame.
```
Set `inst.instanceMatrix.setUsage(THREE.DynamicDrawUsage)` if updating every frame. Per-instance color: `inst.setColorAt(i, color)` then `inst.instanceColor.needsUpdate = true`.

## React Three Fiber (R3F)

Drive animation with `useFrame`; it receives `state` and `delta`.
```jsx
import { Canvas, useFrame } from '@react-three/fiber';
import { useRef } from 'react';
function Spinner() {
  const ref = useRef();
  useFrame((state, delta) => {
    ref.current.rotation.y += delta * 0.5;
    ref.current.position.y = Math.sin(state.clock.elapsedTime) * 0.3;
  });
  return <mesh ref={ref}><icosahedronGeometry /><meshStandardMaterial /></mesh>;
}
export default () => (
  <Canvas dpr={[1, 2]} camera={{ position: [0, 0, 5] }}>
    <ambientLight intensity={0.4} /><directionalLight position={[5, 5, 5]} />
    <Spinner />
  </Canvas>
);
```
`dpr={[1, 2]}` caps pixel ratio. Load models with `useGLTF` (drei), animate clips with `useAnimations`. For springs use `@react-spring/three`; for scroll use drei `ScrollControls` + `useScroll`.

## Sun-lit scenes: mix in one material, do not stack additive layers

A night-lights texture on a second, larger sphere with `AdditiveBlending` ignores the sun: the glow shows on the lit hemisphere too, and against a mid-dark earth texture it wins, so the scene reads as permanent night with glitter however bright the directional light is. Put the day map and the lights map in ONE `ShaderMaterial` and blend by `dot(worldNormal, sunDir)` through a `smoothstep` terminator.

- World normal in the vertex shader: `normalize(mat3(modelMatrix) * normal)`, so the object can still rotate under a fixed sun.
- End the fragment shader with `gl_FragColor = ...; #include <colorspace_fragment>` - three does not append the output sRGB conversion for a custom ShaderMaterial, and sRGB maps sampled there are already GPU-decoded, so omitting it double-encodes into pale, washed-out land.
- Keep secondary shells (clouds, dust) as `MeshPhongMaterial`: they take the directional light for free and darken on the night side.

Full shader, atmosphere fresnel, cloud shell, and probe numbers: `references/planetary-globes.md`.

## Performance and cleanup (critical)

- Cap pixel ratio: `Math.min(devicePixelRatio, 2)`. This is the single biggest win on retina/mobile.
- Reuse geometries and materials; merge static geometry with `BufferGeometryUtils.mergeGeometries`.
- Prefer matcaps or baked lighting over many real-time lights; each shadow-casting light is expensive.
- Material/emissive motion (pulsing emissive, displacement) often reads better and is cheaper than moving lots of geometry.

## Cleanup & GPU memory (disposal)

GPU resources (geometries, materials, textures, render targets) live on the *GPU*, not the JS heap. The garbage collector frees the JS objects but **cannot free the WebGL buffers/textures they uploaded**. Without explicit `.dispose()`, VRAM grows on every mount until the context is lost (black canvas, `WebGL: CONTEXT_LOST_WEBGL`). This is why `renderer.info.memory` keeps rising across mount/unmount cycles.

**Dispose what allocates GPU memory; ignore what does not:**

- Dispose: `geometry.dispose()` (VBOs), `material.dispose()` (shader program — but NOT its textures), `texture.dispose()` (per map slot: `map`, `normalMap`, `roughnessMap`, `envMap`, …), `renderTarget.dispose()`, and on final teardown `renderer.dispose()` + `renderer.forceContextLoss()`.
- No disposal needed: `Mesh`/`Group`/`Scene` (GC reclaims after removal), `Vector3`/`Matrix4`/`Color` (plain JS), lights/cameras (except shadow map render targets).
- `scene.remove(mesh)` only detaches from the graph — it frees **nothing** on the GPU. Geometry/material/textures stay resident until explicitly disposed.

**Teardown traversal** — disposing a loaded model or whole scene must handle material *arrays* and *every* texture map per material:

```js
function disposeObject(root) {
  root.traverse((obj) => {
    if (obj.geometry) obj.geometry.dispose();
    if (obj.material) {
      const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
      for (const m of mats) {
        for (const key in m) {                  // dispose any texture property
          const v = m[key];
          if (v && v.isTexture) v.dispose();
        }
        m.dispose();
      }
    }
  });
  root.parent?.remove(root);
}
// SPA route teardown: renderer.setAnimationLoop(null); disposeObject(scene);
//   renderer.dispose(); renderer.forceContextLoss?.();
```

**R3F unmount cleanup** — resources created **declaratively in JSX are auto-disposed** on unmount (R3F walks attached objects and calls `.dispose()`). **Leaks happen with imperative resources** (`new THREE.X()` in hooks/refs/loaders) that R3F never attached. Create them with `useMemo` and dispose in a matching `useEffect` cleanup:

```jsx
const geometry = useMemo(() => new THREE.BufferGeometry(/* … */), [count]);
useEffect(() => () => geometry.dispose(), [geometry]);  // disposes on unmount AND dep change
```

For shared resources reused across mounts, set `dispose={null}` on the JSX object and dispose only at app shutdown. Verify with `renderer.info.memory` (R3F: `useThree().gl.info.memory`): mount/unmount 10x; if `geometries`/`textures` does not return to baseline, something leaked.

See `references/resource-disposal.md` for the full disposal utility (all map slots, shader uniforms, render targets, skinned meshes), EffectComposer/render-target disposal, a `renderer.info` leak-test harness, R3F cleanup recipes (refs, textures, GLTF cache clearing, `<DisposeOnUnmount>`), and HMR safety.

## Deliver & verify (standalone HTML)

> **Packaged helper** (`scripts/`): `../motion-verification-tools/seek-shot.sh anim.html 0 1.5 3` freezes the `?t=N` harness and screenshots each moment; `../motion-verification-tools/contact-sheet.sh sheet.png frame-*.png` tiles them for one-glance review. See `../motion-verification-tools/README.md`.

For a self-contained 3D scene (hero, WebGL background, micro-scene) the deliverable is **one HTML file that opens directly in a browser** — Three.js pulled from a CDN via an importmap, one render loop, no build step. A single file is the right tier for a scene; don't reach for a bundler when one file does the job.

**Output contract:**
- One `.html`: importmap pins `three` + `three/addons` to a CDN; your scene and the render loop in one inline `<script type="module">`.
- Drive ALL motion from one source of truth — `clock.getElapsedTime()` (and `mixer`/camera read from it). No `Date.now()`, no per-object wall-clock.
- Seed any randomness (instance placement, jitter) from a fixed seed so frames reproduce.

**Seek/freeze harness — render ONE frame at a fixed time for screenshots.** `?t=N` forces elapsed time to `N` seconds, advances the scene to that instant, renders once, and stops the loop — a deterministic still.

```html
<script type="module">
  // ... build scene, camera, renderer, clock, mixer ...
  const t = new URLSearchParams(location.search).get("t");
  function frame(elapsed) {            // pure: scene state is a function of elapsed
    mesh.rotation.y = elapsed * 0.5;
    if (mixer) { mixer.setTime(elapsed); }   // setTime is absolute, not delta
    renderer.render(scene, camera);
  }
  if (t !== null) {
    frame(parseFloat(t));             // one fixed frame, no loop
    window.__ready = true;
  } else {
    const clock = new THREE.Clock();
    renderer.setAnimationLoop(() => frame(clock.getElapsedTime()));
  }
</script>
```

**Verify loop — render → freeze → screenshot → check:** open the file at three instants — start, mid, end (`?t=0`, `?t=<mid>`, `?t=<end>` for an animated clip/loop) — screenshot each, and check both **fidelity** (matches the brief) and **artifacts**: a **black canvas = parse/init error** (check the console), clipped/off-frame geometry, NaN positions (objects vanish), missing model/texture (CDN 404). WebGL needs a GPU context; Playwright/Chromium supplies one (swiftshader) headless.

```bash
npx playwright screenshot --wait-for-timeout=600 "http://127.0.0.1:8791/scene.html?t=1.5" frame-mid.png
```

Headless Chromium needs explicit software-GL flags or the canvas can come back blank: launch with `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader`. Serve the page over `http://127.0.0.1:<port>` rather than `file://` for anything using ES modules or an importmap, and start that server with the terminal tool's `background=true` - a foreground command that even looks like a server (`python3 -m http.server`, parenthesized or `&`-suffixed) is refused before it runs - then poll `curl -s -o /dev/null -w '%{http_code}'` until 200.

**Judge the render by numbers, not one vision read.** Vision describes light and mood fluently and will confidently call a correctly lit globe "night side" or "washed out". Expose the scene on `window` (`window.EARTH = { scene, camera, renderer, sunLight, earth, clouds }`), then A/B from the page: toggle a layer or zero a light, re-shoot, and compare mean luminance plus the share of pixels above a brightness threshold over a fixed centre box. Numbers settle "is the sun contributing" and "is this too dark" in one run; vision is left judging taste. In an R3F app the live camera and scene are often reachable without adding a global to source: a dynamic `import('@react-three/fiber')` from the page hands back the loaded module, whose `_roots` map holds each canvas's store (`camera`, `scene`, `gl`). It is an internal field — check it exists before relying on it — but it turns "instrument the component and rebuild" into a one-line read when the store is otherwise undiscoverable from outside. For an orientable subject (globe, turntable product) sweep several rotations or angles in the same script and choose the framing by those stats.

**Before you finish:**
1. Canvas actually renders — not blank, no console/WebGL errors, no CDN 404s.
2. `?t=N` freezes a reproducible frame (same N → same pixels; randomness seeded).
3. Screenshotted at start / mid / end — matches the brief, no clipping/NaN/black.
4. Disposed and leak-free if embedded in an SPA (`setAnimationLoop(null)` + dispose; see disposal section).
5. `prefers-reduced-motion` honored — slow/halt rotation or auto-play where relevant.

## Quick reference

| Goal | API |
|------|-----|
| Frame-independent motion | multiply by `clock.getDelta()` |
| Play GLTF clip | `mixer.clipAction(clip).play()` + `mixer.update(dt)` |
| Blend clips | `from.crossFadeTo(to, dur, false)` |
| Smooth camera | `lerp(goal, 1 - exp(-lambda*dt))` |
| Many objects | `InstancedMesh` + `setMatrixAt` |
| Scroll 3D | map scroll 0→1 to camera target |
| Cap DPR | `setPixelRatio(min(dpr, 2))` |

## Reference files

- `references/r3f-and-perf.md` — Full AnimationMixer crossfade and one-shot handling, useFrame patterns (clock, pointer, lerp), drei ScrollControls scroll-linked camera, InstancedMesh per-frame animation with color, pixel-ratio and adaptive resolution, complete dispose-on-unmount routine, postprocessing (UnrealBloom, DepthOfField/bokeh) for both vanilla Three and R3F, the **component-explorer procedure** (name-based part resolution with exclusive membership, union-box proof, focus distance from the part, dim-and-restore flags, exploded-view local-vs-world offsets, counter-based verification), the **product-viewer orientation and framing procedure** (read the served GLB's world bbox and rotation nodes, fix orientation at export rather than in the camera, derive the orbit radius from the model's box, target the mass, verify by pixel measurement), and the **flicker diagnosis procedure** (expose the mesh list, count `transparent`/`depthWrite`/`opacity` per material in idle/selected/deselected state, plus the lerp-never-settles rule and the runtime fixes that measured no better).
- `references/resource-disposal.md` — Complete GPU resource disposal: full disposal utility (all map slots, shader uniforms, render targets, env maps, skinned meshes), EffectComposer/render-target teardown, full renderer teardown, R3F leak cases and the useMemo+cleanup pattern, ref/texture/GLTF cleanup recipes, `<DisposeOnUnmount>` helper, shared-resource and InstancedMesh strategies, `renderer.info` leak-test harness, and HMR safety.
- `references/planetary-globes.md` - Earth-style day/night globe: texture URLs from the three.js repo, the one-material day/night shader (and the `colorspace_fragment` requirement), atmosphere fresnel, cloud shell, framing, and the headless luminance / A-B probe script.
