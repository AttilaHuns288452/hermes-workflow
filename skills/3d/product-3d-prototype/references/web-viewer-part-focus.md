# Click-to-focus on a GLB component in a three.js / R3F viewer

Goal: user clicks a component in a list, the camera pushes onto that component, and every other mesh drops to a low opacity while the selected part stays solid. Recipe for react-three-fiber, applies to plain three.js with the same structure.

## 1. Map parts to meshes by NAME, once

Dump the exported node/group names before writing any selection logic:

```js
scene.traverse((o) => {
  if (!o.isMesh) return
  console.log(o.name, o.parent?.name, o.geometry.attributes.position.count)
})
```

CAD/SketchUp exports keep a semantic hierarchy above `mesh_N` leaves (`ROOT_Layer0_Sensor`, `..._Relay`, `..._Enclosure`). Build the map from those names:

```ts
const PART_MESH_MAP: Record<PartId, RegExp> = {
  sensor: /Sensor|SHT41/i,
  relay:  /Relay/i,
  ...
}
```

Do NOT use box intersection: a box drawn around a component's coordinates also contains every wall panel, bracket and screw that crosses that region, so the "selection" union spans the device and the camera frames empty slabs.

## 2. Selection pass — compute the real selected bounds

```ts
const box = new THREE.Box3()
const meshes: THREE.Mesh[] = []
root.traverse((o) => {
  if (!o.isMesh) return
  if (!PART_MESH_MAP[active].test(pathOf(o))) return
  box.expandByObject(o)   // uses world matrices; call updateWorldMatrix first
  meshes.push(o)
})
```

Guard the selection: if `box.getSize()` is within a small factor of the whole-model size, the filter matched the enclosure. Log the union and compare against the part's declared size (`parts.ts` sizes are the ground truth): sensor = `31×48×115 mm`; a union of `176×255×159 mm` means leaked panels.

If a spatial fallback is unavoidable, pad by a FRACTION of the part (`span * 0.15`), never a multiple (`span * 1.15` — that makes the allowed box bigger than the device and admits everything).

## 3. Opacity — per-mesh materials only

Clone materials per stage so dimming one does not dim every user of the same material:

```ts
mesh.material = mesh.material.clone()
```

Then in the frame loop:

```ts
const keep = new Set(selectedMeshes)
root.traverse((o) => {
  if (!o.isMesh) return
  const on = keep.has(o) || shells.has(o)
  const target = selected ? (on ? 1 : 0.12) : 1
  const mat = o.material as THREE.MeshStandardMaterial
  mat.opacity += (target - mat.opacity) * 0.15   // lerp, not a snap
  mat.transparent = mat.opacity < 0.999
})
```

Count the result once: `solid === selectedMeshes.length` and `dimmed === rest`. That pair is the assertion that survives a vision pass that cannot tell a slab from a sensor.

## 4. Camera zoom — the arithmetic that actually pushes in

Visible world height at distance `r` is `2·r·tan(fov/2)`. To make the part fill a fraction `frac` of the frame height:

```ts
const rPart = span / (2 * frac * Math.tan((fov * Math.PI) / 180 / 2))
```

- `span / tan / frac` (dividing by a fraction) grows `r` and MOVES THE CAMERA BACK — reads as "zoom does nothing".
- `Math.min(fitRadius, rPart)` and `Math.max(rPart, fitRadius * 0.34)` both clamp to the whole-model fit, so the focus can never get closer than the assembled view.

Lerp toward the target each frame with the same easing as the opacity, and drive the orbit target to the selected box centre (not the hotspot coordinate).

## 5. Verify per part, with state not pixels

```js
// per part: click row, then read
{ solid: 45, dimmed: 233, camDist: 0.324, unionMm: [37, 48, 115], ndc: [-0.46, 0.41] }
```

- Pixel-diff before/after is invalid: a push-in can grow the subject's ink share while neighbours fade correctly, and it can also shrink it when the part is thin.
- A vision pass will call a zoomed-in dark component "a fridge" or "flat gray". Treat vision as unusable for this judgement; use it only for the final composition once the numbers are green.
- Loop all N parts plus the reset path in one run. A single hardcoded part hid a 5-of-12 failure in one build.
- Reset must clear the selection AND the camera target; assert the panel heading returns to its empty state, not just that the camera moved back.

## Pitfalls

- Shell/hidden groups: hiding a group as "duplicate shells" can be hiding the enclosure panels — see the SKILL rule; verify by toggling and looking at whether the case closes.
- Thin boards (<3 mm) are sub-pixel edge-on: rotate the focus direction for broad-face parts or accept a line.
- `getWorldPosition`/`Box3.expandByObject` need `updateWorldMatrix(true, true)` after the exploded-view offsets move, or the focus uses stale matrices.
- The store is usually not reachable from outside the canvas for probing; instrument the frame loop temporarily (counts + camera distance) and remove it before committing, rather than fighting React fiber traversal.
- Matching only hotspot pins: a `1 mm` marker group passes a name filter and produces a plausible mesh count with an empty-looking zoom. Compare the union to the declared part size from both directions (too big = enclosure leak, too small = markers only).
- A physical click on a list row during the section's entrance wave can be swallowed (pointerup lands on a different ancestor). Fix the app by keeping the row out of the translate wave, or make the reveal opacity-only — a probe that dispatches the DOM click will keep passing while users lose their first click.
