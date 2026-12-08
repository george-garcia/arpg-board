# Constraints: batching, the GPU Resident Drawer, tile rotation, depth passes, keywords, shadows

These hold for every shader, tool and prefab this skill makes, and the validators enforce what a machine can check.

Where the rest lives:
- the game's performance rules and "GPU for visuals, CPU for gameplay": `Docs/Engineering.md` §5 and §10;
- PoE2's two cubes (C8): `Docs/Reference/PoE2/rendering.md` §1.7 and `Docs/Reference/PoE2/rendering/07-area-settings.md`; what
  differs and why, `Docs/Reference/PoE2/rendering-ledger.md` §19 and §20; the design,
  `Docs/Studio/tech/rendering_design/04-area-lights-shadows.md`;
- PoE2's see-through cut and roof fade (C10): `Docs/Reference/PoE2/rendering/16-fades-and-outlines.md`; ledger §33; the design,
  `Docs/Studio/tech/rendering_design/08-fades-outlines-effects.md`.

## Batching and the GPU Resident Drawer

The project runs Forward+ with the SRP Batcher on, dynamic batching off and the GPU Resident Drawer on "Instanced
Drawing" on every PC asset; BRG variant stripping is Keep All (read in the editor). Zones are instantiated at runtime
and the drawer picks runtime objects up automatically.

**C1. No MaterialPropertyBlocks on environment renderers.** A renderer with a property block leaves the drawer and is
drawn the old way. Per-object variation comes from the shader (C4) or from swapping a whole shared
material (the roof fade's per-key material copy, `occlusion.md` O3). *Check:* the Frame Debugger shows "Hybrid Batch Group" draws for kit pieces. The validator meant to flag any
`MaterialPropertyBlock` use in Presentation code touching environment renderers is **not built** (none of
`Editor/Validation/**` reads one, checked 16 Nov 2026), which is how the old `RoomBounce` broke C1 unseen
(`lighting-support.md` L3).

**C2. No Animator or Animation above static meshes.** Everything in an Animator's hierarchy leaves the drawer. Animated doors, braziers and censers live on their own roots beside the static tile, never above it.
*Check:* the tile-prefab validator (`tools.md` T3) fails a tile root with an Animator.

**C3. No `OnWillRenderObject`, `OnBecameVisible`, `OnBecameInvisible` on renderers; no Light Probe Proxy Volumes; no
non-default sorting layer on environment.** Each excludes the renderer. *Check:* T3. A renderer's
`rendererPriority` is allowed and is how PoE2's effect order reaches the frame (`water.md` §8a): the transparent
buckets it sorts are not the drawer's, and the priority orders them with the drawer on (the drawer reads no sort
key; tested: `FrameOrderTests.RendererPriorityOrdersABucket`).

**C4. Per-placement variation from a world-position hash.** Hue, value, wear and accumulation offsets come from a hash
of the object's world position (the Object node's position, or the instance's transform), never from per-object
properties. It keeps instancing and works on rotated and mirrored tiles (our own reasoning, not verified; Diablo IV's
per-asset variation is in the shaders). *Check:* `kit.md` §8's test 1: five placements of one wall differ, one SRP batch.

**C5. Static batching off** when the drawer is on (Unity recommends it). The project has static batching
**on** for Windows (read in the editor, 25 Oct 2026): proposed off in `Docs/Studio/tech/render_setup_proposal.md`.
Never call `StaticBatchingUtility.Combine` on generated zones; it is only the Low fallback if the drawer loses the A/B
test (`quality-tiers.md` Q4).

## Tile rotation and the generator

Tiles are rotated and mirrored at runtime, and Unity's lightmapper runs only in the editor (GGG can't bake across tiles either: "every tile … can be connected to arbitrary tile").

**C6. Nothing direction-dependent is baked into a tile.** The sun and moon are realtime with shadows. A tile may bake
AO and the light of lamps inside it (that light turns with the tile). *Check:* a tile captured
at R0 and R90 under the same sun shows no shadow or light that points the wrong way.

**C7. World-space ground, local-space kit.** Ground samples world XZ only, so rotation and mirroring can't seam
(`shaders.md` SH3). Kit pieces keep mesh UVs; mirroring flips asymmetric detail, so trims carry no lettering, arrows or
directional stains (our own reasoning, not verified). *Check:* one mirrored wall under a grazing light shows no inverted normal.

**C8. No reflection probes: the area's two cubes.** A probe baked in a tile would be wrong once the tile turns, and one rendered after
generation is what PoE2 never does (`Docs/Reference/PoE2/rendering.md` §1.7, "what feeds `CubemapTask`"): an area names one diffuse and one specular cube, baked from an
image in the editor, which every surface reads in world directions turned by the area's `env_map_rotation`, so a tile's
turn changes nothing (`lighting-support.md` L5).

**C16. A flipped piece is mirrored by a negative scale on its own renderer; never inside an instanced batch** (as PoE2 does: a placed piece carries its own flip, and a mirrored room or tile mirrors its
pieces' meshes; `ZoneTileBuilder.BuildDressing` scales a flipped piece's local x by -1 before its turn).
Measured 18 Nov 2026 on Low, Medium and High (`Docs/Studio/tech/mirror_check_r1.md`):
- **On a renderer it draws right on every tier, with the GPU Resident Drawer and without it.** A negative-scale piece
  draws the frame of its baked twin (the mesh mirrored at a positive scale) to the pixel: lit, normal-mapped, as a
  shadow in the sun's box map and a spot's map, under the occluder fade the kit template had when measured and through a LOD Group's choice of level
  (`MirroredMeshRenderTests`, 0 pixels apart where a twin with the winding or the tangents' handedness left
  unturned is 10,000 apart). Unity flips the winding for it: the drawer bins a flipped instance on its own and sets
  `BatchDrawCommandFlags.FlipWinding`, and its shaders read the flip as `unity_WorldTransformParams.w` (`InstanceCuller.cs`, `UnityDOTSInstancing.hlsl` `LoadDOTSInstancedData_WorldTransformParams`); our shaders' bitangent
  takes `GetOddNegativeScale()` (Shader Graph's own, and `Character.shader`, `CryptTerrain.shader`).
- **What it costs: one draw per mesh, material and pass whose flipped and unflipped copies share a view.** With every
  other piece of the technical showcase flipped, its views drew +1.4 (Low), +2.9 (Medium), +3.1 (High) draw calls on
  average and +10 at the worst view, every one of them the drawer's; SetPass, triangles and GPU time unchanged (±0.004
  ms, noise), VRAM unchanged. All pieces flipped costs nothing: the same counts as none.
- **In an instanced call it breaks.** `Graphics.RenderMeshInstanced` draws every instance of a call with one winding,
  so a negative-scale instance is drawn inside out (10,700 pixels from its twin), and a mesh decal, drawn on
  its front face only, shows nothing at all (0 pixels where the positive one covers 3,242). So no flip goes into an
  instanced batch as a negative scale (a ground decal carries its flip in its own
  mesh, `decals.md` §11); ground scatter draws a
  mirrored piece as a mirrored record with BRG's `FlipWinding` (`scatter.md` §10), and its placed pieces have none (a uniform
  positive scale). PoE2 flips both its
  placed decals and its doodad sets (`random_flip`, `Docs/Studio/research/level-design/K_poe2_mirrored_pieces.md` §3): when a placement
  format carries those flips, the batch draws them some other way.
*Check:* `MirroredMeshRenderTests` (Diagnostics.Tests); a zone's check runs its dressing
with `Tools/perf/run_capture.ps1 -Mirror Dressing=all` against `Dressing=baked` and `Tools/perf/shotdiff.py` (`profiling.md` §1). The
capture script is a PowerShell 7 script and runs on Windows: the DirectX players, the GPU budgets and the look calls are measured there.

## Depth passes

**C9. Every custom shader has DepthOnly and DepthNormals passes that clip exactly like its colour pass.** With depth
priming Forced, an opaque object without them renders invisible. Shader Graph generates both; hand-written
HLSL must add them. Alpha-clipped surfaces (foliage, occluders with the see-through cut) clip identically in every pass, or the primed
depth disagrees with the colour pass. SSR reads smoothness from the DepthNormals pass, so a surface that wants
reflections writes its real smoothness there (the project's ground shader already does this:
`Docs/Project.md`). *Check:* the depth-priming test in `technical-check.md` R5 — no missing or invisible object with priming on.

## Keywords and variants

**C10. ShadowCaster passes are never dithered or faded, but for the roof fade.** A screen-space dither in the shadow map
gives speckled shadows, and PoE2's see-through cut (`occlusion.md` O1) keeps the wall's shadow whole, as its node skips
its shadow pass (`nodes/legacy.ffx` `SeeThroughFade`, `pass_type != PASS_TYPE_SHADOW_MAP`: `Docs/Studio/research/technical-art/M_poe2_roof_fade_client.md` §3). Guard clips with
`#if SHADERPASS != SHADERPASS_SHADOWCASTER` (the define exists: `SHADERPASS_SHADOWCASTER` = 3 in URP 17.6's Shader Graph
includes). **The one exception is the roof fade** (`occlusion.md` O3; copy PoE2's): its world-space
noise dissolve clips the ShadowCaster pass too, with the same value, as PoE2's has no pass guard and its shadow pass binds
the same value (one step of that is our own reasoning, not verified: the same note's §3); a world-fixed pattern doesn't speckle, and a room that must stay shaded
gets a shadow-only lid that never fades. A faded roof does not keep shading the floor by itself: PoE2's doesn't.
*Check:* `occlusion.md` O1's test: shadows stay solid while the
wall is cut; O3's for the roof.

**C11. At most two Shader Feature keywords per shader; no Multi Compile of our own.** Shader Feature compiles only
what materials use; Multi Compile builds every combination; stripped variants render pink in the player.
Tier differences and global states (wetness, rain) switch by a uniform `[branch]` on a global value, as URP itself did
for fog in 17.1, or by a different material. Artists never add keywords. *Check:* the variant log
(`tools.md` T5): every project shader within its budget; the runtime bundle switch shows nothing pink (`technical-check.md` R6).

**C17. A uint never reaches a shader as a float's bits** (observed on the Linux editor, 30 Nov 2026). Unity has
no uint uniform arrays, and URP's own trick, `math.asfloat(mask)` read back by `asuint`, makes any value under 2^23 a
denormal float, which the Linux editor zeroes on the way (Vulkan and OpenGL alike; `Shader.GetGlobalFloatArray` already
reads 0) while Windows keeps the bits: with the rendering layers on, every additional light lit nothing there. Send an
integer as exact floats instead (each under 2^24; a 32-bit mask as two 16-bit halves, as the URP patch's hunk R does), as
an int (`SetGlobalInt`), or in a buffer whose bytes go up raw (a `GraphicsBuffer`, a constant buffer). Mesh data and
textures carry bytes as they are. *Check:* the value read back on the Linux editor (a render test that depends on it, as
`PoE2LightRenderTests.ALightOnALightLayerLightsOnlyAFloorOnThatLayer` does for the light layers).

**C18. Atomics go on structured buffers, never raw ones** (Unity's HLSLcc, `src/toGLSLInstruction.cpp`
`TranslateAtomicMemOp`, read 2 Dec 2026; observed on the Linux editor, Vulkan). Unity's translator to GLSL (Vulkan,
OpenGL) and Metal decides whether an atomic's buffer is structured from the DXBC address alone: two components (x and y) make it
`buf[i].value[offset >> 2]`, one makes it `buf[offset >> 2]`, whatever the buffer was declared. Some raw atomics' addresses
reach it with two components (`imm_atomic_iadd r11.x, u2, r11.y, l(1)` became `_ArpgCullingMeta_buf[r.w].value[r.w >> 2]`), which
glslang refuses ("'value': unknown swizzle selection"), so every shared VFX layer's update failed to compile on Vulkan while
DirectX compiled it. Which raw atomic breaks moves with the code round it, so there is no safe raw form: a buffer any atomic
touches is a `RWStructuredBuffer<uint>` (`InterlockedAdd(buffer[i], v, old)`), made as `GraphicsBuffer.Target.Structured` with
stride 4, where PoE2's are raw (the dynamic culling's: `effects.md` EF9). *Check:* `ParticleCullingTests.NoShaderOfOursUsesARawBuffersAtomic`
(on every platform); on the Linux editor, `EveryLayersComputesCompileWithTheCullingStep` compiles each layer's kernels for Vulkan.

**C12. One shader per surface family, many materials.** The SRP Batcher batches by shader variant; few variants and
many materials is its best case. Every template is SRP-Batcher compatible (one `UnityPerMaterial` buffer; Shader Graph gives it). Measured 25 Oct 2026: in the placeholder Showcase **no** draw went through the SRP Batcher or the drawer (the hand-written placeholder shaders and static batching), while the greybox's URP Lit did (measured: `Docs/Studio/tech/render_setup_proposal.md` §3). *Check:* SetPass calls per screen within `budgets.md` §2, and the CSV's `srp_batcher_draws + brg_draws` ≥ 90% of `draw_calls` on new content.

## Shadows

**C13. Small dressing never casts.** Clutter, debris, decals, grass and crops cast no shadow; props under about 1 m
cast above Low only; a heavy mass that needs a shadow gets a shadow-only proxy (PoE2's no-shadow flag on 13
of 219 Act 1 materials and shadow-only meshes at 6% of tile triangles; `Docs/ArtStandards.md` §2 EA15). *Check:* the
validator's cast-shadows rule; the CSV's `shadow_casters`.

**C14. Shared shadow-pass settings across a kit**, so shadow casters batch (our own reasoning, not verified). *Check:* the Frame
Debugger's shadow pass.

## Gameplay and visuals

**C15. GPU for visuals, CPU for gameplay** (`Docs/Engineering.md` §5, §10). Fades, reveals, wind, puddles and variation run in
shaders on global values; the CPU only sets a handful of globals per frame. A system that raycasts per object per frame
is rejected. *Check:* the profile's `cpu_main_ms` does not grow when the system is switched on.
