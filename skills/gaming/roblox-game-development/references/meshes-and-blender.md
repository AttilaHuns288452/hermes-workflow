# Meshes and Blender → Studio

When a reviewer's word for the world is "blockout", no amount of extra parts fixes it: a composed
part model still reads as primitives. The fix is a handful of authored meshes used cleverly, not a
hundred meshes used once each.

## Triangle budgets

| Class | Budget | Notes |
|---|---|---|
| Small prop (rock, flower, mushroom) | 100–300 | silhouette from a chamfer, not from density |
| Medium prop (bench, lamp, campfire) | 300–800 | |
| Tree / vegetation | 200–800 | 2–3 canopy blobs + a tapered trunk |
| Building shell piece | 500–2000 | build from pieces, never one monolithic mesh |
| Anything the camera sits within ~5 studs of | 1000–3000 | |

20,000 is the platform PER-MESH CAP, not a target. Props at 10–20k are the most common cause of a map
that screenshots well and runs at 25 fps on a phone. A whole 10-prop set came to **2,884 tris total**
(trees 344–424, bench 484, bush 240, mushroom 212, lamp 328, campfire 200, flower 140, rock 88) — that
is one shipped game's budget for a single zone.

## Blender script shape

One parametric script that emits every prop, run headless: `blender -b --python tools/build_meshes.py`.
Per prop: build from primitives → join → bevel → flat shade → origin at base centre → export selected.

Why each of those:

- **Wide bevel, few segments, angle-limited.** Silhouette quality at this scale comes from one wide
  chamfer, not from segment count. A 4-segment bevel is a realism move and buys nothing here.
- **Flat shading.** Faceted low-poly reads as a deliberate style; a smooth-shaded 8-sided cylinder next
  to a flat wall reads as a beginner error.
- **Origin at the base centre.** Then `CFrame.new(x, height/2, z)` plants every prop and one placement
  helper serves the whole set. Compute the lowest world vertex and shift the mesh down by it.
- **Join before export.** One MeshPart per prop = one asset id and one draw call. Separate objects
  become separate draw calls even when identical.
- **Variation from position, not from `math.random`.** `hash = math.abs(x*7 + z*13)`; `hash % 3` picks
  among the tree variants and `hash % 12 * 30` picks the Y rotation. A random or time-seeded layout is
  non-reproducible and breaks every test that counts, measures or screenshots props.

## Blender 5.2 API specifics

- `bpy.ops.wm.obj_export` takes **`global_scale=`**, not `scale=` — `scale` raises
  `TypeError: Converting py args to operator properties:: keyword "scale" unrecognized`.
- `scene.unit_settings.rotation_units` **does not exist** in 5.2; setting it raises `AttributeError`.
  `unit_settings.system = 'NONE'` is the whole unit setup.
- Useful flags: `export_selected_objects=True`, `export_triangulated_mesh=True`, `export_normals=True`,
  `forward_axis='NEGATIVE_Z'`, `up_axis='Y'`.
- **Export FBX alongside every OBJ.** Studio's "Open 3D File" dialog opens with its file-type filter on
  `*.fbx`, so an OBJ-only asset folder greys out in the picker and the file never selects — which reads as
  "the dialog ignores my input" rather than "the filter excludes this extension". Writing both costs one
  extra `bpy.ops.export_scene.fbx(...)` call per prop and removes a whole class of import friction.
- `object_apply_rotation` is **not** an FBX-export keyword in 5.2 (`TypeError: ... keyword
  "object_apply_rotation" unrecognized`). The FBX set that does exist: `use_selection=True`,
  `apply_scale_options='FBX_SCALE_NONE'`, `axis_forward='-Z'`, `axis_up='Y'`,
  `bake_space_transform=False`, `mesh_smooth_type='FACE'`. Same rule as `scale` above — one rejected
  keyword aborts the whole export loop, so the first prop writes and every later one silently never runs.
- Introspect instead of guessing when an operator rejects a keyword:
  `bpy.ops.wm.obj_export.get_rna_type().properties.keys()`.


## Measure before shipping

```python
me = obj.data
me.calc_loop_triangles()
tris = len(me.loop_triangles)
dims = tuple(round(d, 2) for d in obj.dimensions)
```

Print **tris and dimensions per prop**. The dimensions are the source for the `size` you hardcode in
Config — and a prop exporting at `0x0x0` is a broken build, not a small prop, which a dims print catches
and a tri count does not.

## Studio import

`File → Import` (the 3D Importer; Asset Manager's Import opens the same thing) shows
**"Open 3D File (FBX, OBJ, GLB, GLTF)"**. Multi-select queues every file into the **Import Queue**
panel — and the import does **not run** until you click **Start Import** in that panel's toolbar (far
right). Rows gain a green checkmark when done. Check the row COUNT against what you selected: a
partial import reports success per row and leaves no other trace.

This dialog is the MESH path only. It will not accept audio — a reminder that ships-if-you-assume.

The picker's **file-type filter defaults to `*.fbx`**. Files of another extension are listed but cannot be
selected, which presents as an unresponsive dialog: clicking rows highlights nothing and the File-name field
appears not to accept typed paths. Switch the filter dropdown to "All Supported Files" (or ship FBX, above)
before concluding the dialog is broken. Drive it with the mouse on row selection — this is a Wine-hosted
Win32 dialog, so `xdotool type` aimed at it does not reliably reach the File-name field.

## Read the ids back

The imported result is a **Model containing one MeshPart**, not a bare MeshPart. Do not guess the id;
enumerate it:

```lua
for _, d in game:GetDescendants() do
  if d:IsA("Model") and d.Name:find("tree") then
    for _, c in d:GetDescendants() do
      if c:IsA("MeshPart") then print(d.Name, c.MeshId, c.Size) end
    end
  end
end
```

Record `MeshId` and the measured `Size` per prop. Several props come back with a collapsed size
(`1x1x1`, or `0x0x0` for anything small), so the Config `size` is authoritative and must be set
explicitly in the builder.

## Wiring

- `Config.Meshes = { tree_a = { id = "rbxassetid://…", size = { 5.2, 9.0, 4.3 } }, … }` — **plain number
  tables, never `Vector3`**. Config is required by the pure-Lua test with no Roblox API present, so one
  `Vector3.new` there breaks that gate with `attempt to index nil with 'fromRGB'`-class errors.
- One `mesh(key, cframe, collide, parent?)` helper. **`Instance.new("MeshPart")` + `MeshId =` does not
  work on a live server** — it throws `The current thread cannot write 'MeshId' (lacking capability
  NotAccessible)`, and inside the usual `pcall` it simply degrades to the primitive fallback, so the park
  ships with zero props while every headless test stays green. Prepare each asset ONCE per server with
  `AssetService:CreateMeshPartAsync(id, { CollisionFidelity = Enum.CollisionFidelity.Box, RenderFidelity =
  Enum.RenderFidelity.Automatic })` into a template table keyed by Config key, then `template:Clone()` per
  placement and set `Size`, `CFrame`, `Color`, `Material`, `Anchored`, `CanCollide` on the clone. Assert in
  the harness that `CreateMeshPartAsync` is the path used, and print a boot audit
  (`MeshParts placed / primitive fallbacks / asset keys unused`) — that audit line is what turns "the asset
  is uploaded" into "the asset is in the world".
- **Take the parent as a PARAMETER — do not hardcode a destination folder inside the helper.** The helper
  was written against `Workspace.Map.CentralPark`, which is created by a build step that runs AFTER the
  interior room is built; `m.Parent = nil` threw inside the `pcall`, the helper returned nil, and every
  indoor prop vanished while the park-only assertions stayed green. Default the parameter to a
  `FindFirstChild` lookup and return nil BEFORE constructing anything when the target is missing, so the
  failure is a missing prop at a known call site rather than a swallowed error.
- **Config `size` is the DISPLAY size, not the modelled size.** A prop authored at its real 0.7 studs is three
  pixels from 15 studs away and reads as an empty floor while the instance count passes. Scale the small
  props up in Config (`flower`/`mushroom` ~1.4–2.2 studs) and treat the Blender dimensions as the starting
  point rather than the shipped value.
- **Keep the original part build as the `else` branch.** `if placed then … else <parts> end` means a
  failed, unapproved or missing asset never leaves the world empty — and the harness exercises the
  fallback automatically wherever `MeshPart` is unsupported.
- Name the placed instance for the thing it IS (`placed.Name = "Tree"`), not the asset key, so name-based
  locators and wind/sway systems match on one literal.

## Generate Config from the upload, never hand-copy it

Ids, sizes and per-piece offsets are three numbers per asset that must agree across the Blender build, the
upload result and Config. Hand-copying them guarantees a mistyped size that is invisible until someone stands
next to a tree of the wrong height. Chain it instead:

```
build_meshes.py   -> assets/meshes/*.fbx + manifest.json  (tris, size, offset per piece)
upload_meshes.py  -> asset_ids.json                       (key -> id, skipping ids already present)
gen_mesh_config.py -> Config.Meshes                        (id + size + offset + color + material)
```

Two traps in that chain, both real:

- **The Open Cloud Assets API rejects `model/obj`** — `Creating Mesh from a model/obj file is not supported
  yet`. Upload the `.fbx`; keep the OBJ only as readable source. A batch upload that reports `HTTP 400` for
  every file is this, not a credentials problem.
- **A generated-file checker must be idempotent, or it reports the file as permanently stale.** A
  `gen_mesh_config.py --check` that anchors its replacement on the `Config.Meshes = {` line leaves the
  comment header above it in place, so each run stacks another copy of the header, the file grows monotonically,
  and `--check` fails forever against a file that was just generated. Anchor the replace on the FIRST header
  line and run to the table's closing brace; verify by generating twice and diffing (second run: zero diff).

Splitting a compound model (trunk vs foliage, stem vs cap) means one Config row per piece plus an `offset`
per piece, because a `MeshPart` carries a single `Color3`. Roblox re-centres imported geometry on its
bounding box, so the offset is what re-joins the pieces — a piece placed at `y = height/2` floats. Generate
that offset from the Blender bounding boxes, never by eye.

## Verify it actually shipped

Assert BOTH halves, or a silent fallback passes forever:

```lua
ok(meshParts >= 40, "the park uses imported meshes")
ok(plainTreeFallback == 0, "no primitive tree fallback was used")
```

Count by class (`d.ClassName == "MeshPart"`) for the first, and by the fallback's own part name for the
second. Then confirm in a live capture — the harness proves the instances exist, only a screenshot
proves the trees read as trees.
