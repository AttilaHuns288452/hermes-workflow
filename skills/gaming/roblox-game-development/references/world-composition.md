# World composition

A map can be built entirely from good assets and still lose the review, because composition — not asset
quality — is what a player judges in the first frame. These are the passes that move a code-built world from
"blockout" to "a place", in the order they pay off.

## 1. Give the world a skyline

A 560×560 ground slab with sky starting at its edge reads as a test level no matter what stands on it. The
cheap, zero-risk fix is a **distant terrain ring outside every playable bound**: it costs no collision, no
reachability and no new assets.

```lua
local function buildTerrainHorizon()
	local terrain = Workspace.Terrain
	if not terrain then return end
	local rnd = Random.new(<fixed seed>)
	-- two rings: a low near band and a tall far ridge, so the skyline layers
	local rings = {
		{ count = 22, radius = 1250, height = 55, spread = 90 },
		{ count = 18, radius = 1750, height = 120, spread = 150 },
	}
	for _, ring in rings do
		for i = 1, ring.count do
			local a = (i / ring.count) * math.pi * 2 + rnd:NextNumber() * 0.16
			local r = ring.radius + (rnd:NextNumber() - 0.5) * ring.spread
			local x, z = math.cos(a) * r, math.sin(a) * r
			local h = ring.height * (0.55 + rnd:NextNumber() * 0.9)
			local rad = h * (1.5 + rnd:NextNumber() * 0.7)
			-- stack balls from the base up: one sphere per hill reads as a floating planet
			local layers = math.max(2, math.floor(h / 28))
			for k = 1, layers do
				local frac = k / layers
				local mat = if frac > 0.72 then Enum.Material.Rock
					elseif frac > 0.4 then Enum.Material.Ground
					else Enum.Material.Grass
				terrain:FillBall(Vector3.new(x, -8 + frac * h, z), rad * (1.0 - frac * 0.45), mat)
			end
		end
	end
end
```

Rules that keep it safe and useful:

- **Inner radius strictly past the furthest content plus a margin.** The assertion is the point of the design:
  `nearest fill > <playable extent>`. If the nearest hill can be walked into, you have changed the level, not
  the horizon.
- **Layer the material, do not use one colour.** Grass → Ground → Rock up the height of each hill is what makes
  it read as terrain rather than a green balloon.
- **Stack from the base, tapered.** A single ball per hill reads as a floating planet from any angle.
- **Fixed seed.** A `Random.new(<constant>)` keeps the skyline byte-identical across server boots, so a
  screenshot comparison and a count assertion both stay meaningful.

## 2. Dressing goes in the first-frame cone

A random ring around the map origin is the default reflex and it is wrong: with the camera at spawn facing the
first NPC, roughly half the ring lands behind the player and the room is reported as empty while it holds
eighteen props.

- **Place at explicit coordinates** relative to the spawn point and the direction it faces, not around `(0,0,0)`.
  A literal table of `{kind, x, z}` is easier to reason about and to re-balance than a polar scatter.
- **Re-shoot from the spawn camera after every placement pass.** Placement that is correct in the Explorer is
  invisible in the frame that gets judged.
- **Cluster, do not spread.** Three props within a few studs read as a thicket; the same three spread over 40
  studs read as nothing.

## 3. Inset decorations from the wall's INNER FACE

Wall geometry is usually authored by centre and thickness (`Size = (120, 30, 2)` at `z = -60`), so the room-facing
surface is at `z = -59`, not `-60`.

- A baseboard or wainscot placed at the wall's centre line or just inside its outer edge is **buried inside the
  solid** and renders as nothing — no error, and the instance is there when you selene the tree.
- Compute the inset from the face: `face = centre ± thickness/2`, then place the trim at `face` offset back into
  the room by half the trim's own thickness.
- The same arithmetic applies to door frames, pilasters, wainscot, murals and anything else mounted on a wall.
- Assert the COUNT of trim pieces in the harness (it proves the builder ran) and confirm they are visible in a
  capture (it proves they are not inside the wall). Only the second one catches this.

## 4. Growth is round and irregular; flat rectangles read as decals

Moss, lichen, algae and ground cover built as axis-aligned slabs read as green mats glued to the floor, and a
reviewer will name them as such.

- **Cylinders, clustered, varied sizes and greens.** Four overlapping discs per cluster at slightly different
  heights and radii reads as growth; one 6×0.3×5 box does not.
- `PartType.Cylinder` runs along its **X** axis, so a flat disc needs `CFrame.Angles(0, 0, math.rad(90))` —
  forget the roll and you get a vertical plate facing the camera.
- Same instinct for moss on walls, weeds at a wall base, and rubble: many small, varied, overlapping.

## 5. Display scale is not botanical scale

A flower modelled at its real 0.72 studs is three pixels at 15 studs and reads as an empty floor even though
`>= 10 meshparts` passes in the harness. Once an asset is under roughly a stud in its largest dimension, it stops
being scenery and becomes noise.

- Set the **Config `size`** to the size it must READ at (`~1.4–2.2` studs for a flower or mushroom), and treat
  Config as the authority for display scale rather than the Blender dimensions.
- Anything that must read from more than ~10 studs away needs to be at least ~1.5 studs in its tallest dimension.
- Re-check from the actual camera distance: a prop can be perfectly sized for a close-up inspection shot and
  invisible from the route a player walks.

## 6. Baking the map into the place (for a camera or a saved terrain)

The runtime builder only runs on the server, so in edit mode the map does not exist and a terrain ring cannot
be screenshotted or saved. Call the builder directly in the edit datamodel over the Studio bridge:

```lua
require(game.ServerScriptService.Server.MapBuilder).build()
```

The module usually exports a TABLE (`{ build = buildAll }`), so `require(mb)()` raises
`attempt to call a table value` — call `.build()`.

Two consequences to handle in the same edit:

- **`build()` must destroy a pre-existing `Map` folder, and must NEVER bail out on one.** The correct shape is
  at the BOTTOM of the build: `local stale = Workspace:FindFirstChild("Map"); if stale then stale:Destroy() end`.
  The shape to delete on sight is a bail-out at the TOP:

  ```lua
  if Workspace:FindFirstChild("Map") then
      warn("map already built"); return   -- every line below this is now dead code
  end
  ```

  That guard is correct against a double build and catastrophic once the place ships with a baked map: on every
  server it returns before the lighting setup, the post-processing and the prop placement that follow, so ALL
  later source edits stop executing while the file reads correctly and every gate stays green. The symptom is
  the owner saying the world did not change "even after plenty of prompts" — because it genuinely did not run.
  Idempotency belongs in the destroy-and-rebuild at the end, or behind an explicit rebuild flag, never as a
  top-of-function return. When a runtime visual change refuses to appear, put a `warn` inside the block before
  you touch the visuals again: a marker that never prints settles 'is this dead code' in one playtest.
- **The plugin cannot move the Studio viewport camera.** Setting `workspace.CurrentCamera.CFrame` from a plugin
  reports success and changes nothing on screen. To inspect the world you either bake + position the camera
  through Studio's own camera controls, or enter play mode and reposition the CHARACTER (a temporary `QA_*`
  script in `ServerScriptService`; never `StarterPlayerScripts`, whose LocalScripts do not clone under
  Studio-on-Wine).

## 7. Assert per REGION, not per world

One global instance count cannot see a region that built empty. The assertion that caught a whole room of props
missing was `meshparts inside <folder> >= 10`; the one that had been passing counted meshparts anywhere in the
map.

- One count per area the player spends time in (spawn room, park, camp site).
- Prefer counts of the THING the pass added (trim pieces, moss clusters, dressed props) over "the world has some
  meshes", so a regression names itself.
- Give the new mock service a recorder so generation can be asserted at all — e.g. a `Terrain.FillBall` that
  appends `{pos, radius, material}` to a table the test reads, then assert both the count and that the nearest
  position is outside the playable extent.
