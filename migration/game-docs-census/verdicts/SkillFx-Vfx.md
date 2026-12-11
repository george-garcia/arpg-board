# Verdicts: SkillFx.md, SkillFxBrief.md, VfxReference.md

Read-only review of the game repo at GitHub's main (`/home/george/dev/arpg-workspaces/game-main`, commit 0606671e7,
10 Dec 2026). All file:line citations are in that checkout unless a path says otherwise. Each page is judged against
George's 11 Dec 2026 decision that the game's effects and VFX are its own and not copied from PoE2. The other yardsticks:
the rules in force (`r-6jfn`, `r-mxwp`, `r-n3wx`, `r-ywvv`, `r-sp37`, `r-8yk2`, `r-rkqr`), the decisions
D-001..D-899 with `_replaced_decisions.json`, the client readings under `Docs/Reference/PoE2/` (build 0.5.5.10) and
`Docs/Prose.md`.

Decisions behind all three pages, and what has replaced them:

- D-059 (23 Oct: "every visual effect follows PoE 2's techniques") was replaced by D-690 (17 Nov: copy everything about
  PoE2's effects). D-832 (29 Nov) then made skill-effect content design ("skill vfx, which should not be copied from
  poe2"). The 11 Dec decision now makes every effect the game's own.
- D-060 (the spell-VFX hold lifted for this scope) was replaced by D-257, and that by D-501.
- D-250 (Glacial Bloom held for `arpg-vfx`'s audit) was replaced in part by D-381 and D-675. D-675 says every effect in
  the game today is a placeholder, and the permanent ones are made by `arpg-vfx`. D-381 says Glacial Bloom's look is to
  be redesigned, with its timing and shape.
- Still in force for Glacial Bloom, none of them replaced: D-062, D-063, D-064, D-081..D-086, D-104, D-504.

---

## 1. Docs/SkillFx.md

- **Lines:** 451. **Last changed:** 10 Dec 2026, 2 commits.
- **Usage:** 3 board sessions since 7 Dec; 26 files point at it. The pointers are `Docs/Engineering.md` §10, the code
  comments in `GlacialBloomSpell.cs`, `GlacialBloomVfx.cs` and `SceneBuilder.GlacialBloom.cs`, about a dozen skill
  specs, and the old studio's research notes.
- **Purpose:** the old team's accepted plan (23 Oct 2026) for staged, per-skill effects "at the PoE 2 bar". It holds
  Glacial Bloom's effect design as built (§7), a log of lessons and judge rounds (§8) written "to seed a VFX skill", a
  task order and open questions.

### Checked statements

| Statement (short quote) | Kind | Status | Evidence |
|---|---|---|---|
| "Muse's proposal (Docs/Reference/SkillFxProposal_Muse.md)" | file | VERIFIED | file exists |
| "lifted the spell-VFX hold (Docs/PARKING_LOT.md, Graphics upgrades; CLAUDE.md §6)" | ruling D-060 (replaced by D-257, then D-501) + pointers | WRONG | `Docs/PARKING_LOT.md` is 7 lines with no "Graphics upgrades" (it says parked work moved to the board); `CLAUDE.md` is one line, `@AGENTS.md`, with no §6. Holds live in `Docs/Direction.md` |
| ExileCon talk quotes, `Videos/poe2skill.mp4`, 17:51-20:17 | source | UNCHECKED | video is outside the repo |
| §0 PoE2 particles "read the depth buffer, so particles collide with and settle on the ground" | fact about PoE2 | WRONG | client reading `Docs/Reference/PoE2/rendering/17-effects-in-the-frame.md` §17.7 (lines 360-369): ground plane 9,670 materials, depth buffer 37. "The common collider is the ground plane" (also `r-mxwp`, Engineering.md §10) |
| "VFX Graph ... is not installed in the project yet" | fact | WRONG | `Packages/manifest.json:18` `com.unity.visualeffectgraph` 17.6.0 |
| "The current shared layers are CPU `ParticleSystem`s" | fact | WRONG | shared layers are VFX Graphs in `Assets/Game/Art/VFX/Graphs` (`SharedVfxGraphs.cs:27`) |
| GlacialBloomPackage "spec v1.2" | file | VERIFIED | `Docs/Reference/GlacialBloomPackage/CLAUDE_SKILL.md:10` |
| Spike "built in the game as an exploration, uncommitted" (§1); "Uncommitted on George's machine" (§5) | fact | WRONG | `GroundBursts.cs`, `GlacialBloomSpell.cs`, `GlacialBloomVfx.cs`, `SceneBuilder.GlacialBloom.cs` and `Skill_GlacialBloom.asset` are all committed |
| `GroundBurst` shape, `BurstDelay`, `BurstRadius` | class/field | VERIFIED | `SkillDefinition.cs:20`; asset lines 539-540 |
| `GroundBursts` raises `Planted`, `Erupted` | class/event | VERIFIED | `GroundBursts.cs:56,64` |
| Nothing hit before eruption; it erupts even if the caster moves or dies | behaviour | VERIFIED | `GroundBursts.cs:10-12` |
| Pool of 6 casts, at most 3 full | number | VERIFIED | `GlacialBloomVfx.cs:23,27` |
| "the rest as one cluster mesh" | behaviour | WRONG | reduced casts play 35% of the particles (`GlacialBloomSpell.cs:368`) |
| Spike parts (vein layers, fern decal, shockwave, two lights, 8 layers, 16-shard skirt, 24-crystal bloom), "about 820 particles and 34 crystal meshes" | history | UNCHECKED | the spike's state is not in the repo; today's cast has one light, veins off (`SceneBuilder.GlacialBloom.cs:120`) and the fern decal at alpha 0 (`GlacialBloomSpell.cs:121`) |
| `Assets/Scenes/Showcase.unity` | file | VERIFIED | exists |
| Ice takes the spell's lights as glints, "body share 0.12 against the sun's 0.85" | number | VERIFIED | `GlacialBloomIceCrystal.shader:236,246`. The cast's crystals now use `IceShardParticle`, not this shader (`SceneBuilder.GlacialBloom.cs:100,155`) |
| §2 sequence player via `TickScheduler` as `ILateTickable`; "GlacialBloomVfx moves onto it and its allow-list entry is removed" | plan stated as agreed | WRONG | `GlacialBloomVfx` ticks in MonoBehaviour `Update` (`GlacialBloomVfx.cs:119`) and is still allow-listed (`ArchitectureTests.cs:71,177`) |
| FxProfile per-skill looks, recipes, hero additions (§2, §3.2) | class | WRONG | no `FxProfile` anywhere under `Assets/` |
| FX budgets "with a content check and a stress-test cast loop"; "Numbers in `GameRules`" | data/test | WRONG | `GameRules.asset` has no FX budget fields; no budget check or cast-loop test found |
| §3.1 "one VFX Graph per layer for the whole scene, each cast spawning into it" | architecture | WRONG | each pooled cast owns its own `VisualEffect` instances (`SceneBuilder.GlacialBloom.cs:187-201,352-412`; prefab copied ×6, `GlacialBloomVfx.cs:42`) |
| Per-particle attributes for glow, crack, melt and seed | architecture | WRONG | melt, tint and gloss are exposed properties per instance (`GlacialBloomSpell.cs:674-690`) |
| "the detonation's shockwave advects the field and the debris" | behaviour | WRONG | no shockwave: its renderer is never enabled (`GlacialBloomSpell.cs:386,508`) |
| Ice shading as a Shader Graph | asset | VERIFIED | `Assets/Game/Art/VFX/Shaders/SG_VfxIce.shadergraph`, `SG_VfxIceDebris.shadergraph` |
| Real 3D shard meshes | asset | VERIFIED | `ice_chunk_0..3` (`SceneBuilder.GlacialBloom.cs:202`) |
| Never cast shadows | behaviour | VERIFIED | `SceneBuilder.GlacialBloom.cs:266,325,338` |
| Measured: hoarfrost 2,392 | number | VERIFIED | `_crust = 2400` (`GlacialBloomSpell.cs:83`) |
| Measured: debris 1,716 | number | VERIFIED | bands 1300 + 380 + 36 (`SceneBuilder.GlacialBloom.cs:210-212`) |
| Measured: glints 30 | number | VERIFIED | `_glints = 30` (`GlacialBloomSpell.cs:106`) |
| Measured: "snow ~1,300" | number | WRONG (today) | snow now 2,400/s × 1.2 s plus powder, about 3,300 (`SceneBuilder.GlacialBloom.cs:394`). §7 itself says 3,300, so the ~5,600 / ~16,800 totals are stale |
| CPU particles "~26 (the spires)" | number | VERIFIED | 10 + 16 (`GlacialBloomSpell.cs:70,74`) |
| Lights "1 (shadowless) / 0" | number | VERIFIED | `SceneBuilder.GlacialBloom.cs:330-341` |
| Totals ~5,600 / ~16,800, draw calls, GPU and CPU ms | measurement | UNCHECKED | an editor measurement, not reproducible here |
| Budgets 6,000 / 40 / one light / about 1 ms; at once 18,000 / 100 / three | number | UNCHECKED | nothing in code or data holds them |
| Many at once: "35% of the particles, no flash" | behaviour | WRONG (part) | 35% verified (`GlacialBloomSpell.cs:368`). A far cast still flashes while fewer than 3 full casts play (`GlacialBloomVfx.cs:96-99`) |
| Big skills triggered by spammed ones | ruling D-063 | (ruling) | not replaced |
| §4 task order "(for Docs/BACKLOG.md)" | process/pointer | WRONG | `Docs/BACKLOG.md` does not exist |
| §5 "the three Glacial Bloom shaders" | count | WRONG | five `GlacialBloom*.shader` in `Assets/Game/Art/Shaders` |
| §7 "within 20 m ... 1.77 s ... 6.5 m ... cold damage" | numbers | VERIFIED | asset `Range: 20`, `BurstDelay: 1.77`, `BurstRadius: 6.5`, `DamageType: 2` = Cold (`DamageType.cs:11-15`) |
| References `Videos/NVIDIA/Path of Exile 2` (Frost Wall, Comet) | source | UNCHECKED | outside the repo |
| Timeline 0.30 / 1.27 / 1.77 | numbers | VERIFIED | `GlacialBloomSpell.cs:59,61,63` |
| Spire solidifies "in about 0.3 s" | number | VERIFIED | `_growTime 0.32` (:88) |
| "About 10 large spires packed within 1.3 m, about 16 smaller" | numbers | VERIFIED | :70,72,74 |
| Width "~0.5-0.6 of height" | number | VERIFIED | 0.85-1.1 × a 0.6 m-wide mesh (:77-78) |
| `Tools/vfx/make_ice_spires.py` | file | VERIFIED | exists |
| "~900 snow flakes" (lines 223, 288, 298) | number | WRONG | about 3,300 (`SceneBuilder.GlacialBloom.cs:394`), as line 253 of the same page says |
| Flash 0.08 s | number | VERIFIED | `SceneBuilder.GlacialBloom.cs:409` |
| Mist "thins to 40% by +0.2 s", halo "gone by about +1 s" | numbers | WRONG | burst mist alpha keys (0.04, 1), (0.35, 0.6); lifetime 1.4-2.6 s (`SceneBuilder.GlacialBloom.cs:378-379`): about 90% at +0.2 s, gone at 1.4-2.6 s |
| Ice lies about 2.6 s, then melts 4.4-5.8 | numbers | VERIFIED | `_meltStart 4.4`, `_meltTime 1.4` (:97-99) |
| Crater fades +2 to +4.5 s after the burst | numbers | VERIFIED | ground fade 3.8 to 6.27 (:65-66) |
| Ice melts +2.6 to +4 s | numbers | VERIFIED | same values |
| Flash light "decays in about 0.05 s" | number | VERIFIED | `exp(-22t)`, 1/e at 0.045 s (:113-114,645) |
| Comet frame timings (`comet.mp4` 60 fps, impacts 5.33 s / 9.00 s, Comet column) | source | UNCHECKED | capture outside the repo |
| `_to_delete/glacialbloom/review2/` | path | UNCHECKED | not in the repo |
| Debris: three instances of the mesh-debris graph | structure | VERIFIED | `SceneBuilder.GlacialBloom.cs:193-201` |
| "`VFX_MeshDebris.vfx`, Editor/VfxGraphs" | path | WRONG | graph is at `Assets/Game/Art/VFX/Graphs/VFX_MeshDebris.vfx` (`SharedVfxGraphs.cs:27`); `Editor/VfxGraphs` holds its builder |
| Four broken-lump meshes from `make_ice_spires.py` | file | VERIFIED | `make_ice_spires.py:9,137` (writes six; four used) |
| Debris "shaded by ... `SG_VfxIce`" | asset | WRONG | debris uses `SG_VfxIceDebris` (`SharedVfxGraphs.cs:68`; `SharedShaderGraphs.cs:23,118`); `SG_VfxIce` is the hoarfrost's |
| Fog "60 puffs of 2-4 m" | numbers | VERIFIED | `_burstMistPuffs 60`; Size 2.2-4 (`SceneBuilder.GlacialBloom.cs:378`) |
| Fog rolls out "to about 10 m" | number | UNCHECKED | emergent from speed and drag; not computed exactly |
| Snow "about 3,300 specks" | number | VERIFIED | 2,880 ring + up to 420 powder grains |
| Snow "thrown up 2-3 m" | number | UNCHECKED | emergent |
| Sway: pendulum "from 0.5 s, off on the floor" | behaviour | VERIFIED | `SharedVfxGraphs.cs:591-600` |
| Falls "at about 0.6 m/s" | number | VERIFIED | gravity 1.3 / drag 2.2 (`SceneBuilder.GlacialBloom.cs:388-390`) |
| Looks Glass, Melting ice, Glacier ice, Frosted; F10 | data/key | VERIFIED | `SceneBuilder.GlacialBloom.cs:218-221`; `IceLookSwitcher.cs:42` |
| Debris is "Frost 0.3 and gloss 0.92, so mostly clear" | number | WRONG | the cast wears look 0, "Glass" (Frost 0, gloss 0.99): `GlacialBloomVfx.cs:25,98`, `GlacialBloomSpell.cs:716-722`. 0.3/0.92 is "Frosted (before)" |
| Hoarfrost Frost 0.9 | number | VERIFIED | :137 |
| `MeltScale` height first; `Burst` event with the count | structure | VERIFIED | :465-468, 674-690 |
| Cluster snapped to the floor by a ray to the Ground layer | behaviour | VERIFIED | `GlacialBloomVfx.cs:15,94`; TagManager layer 6 = Ground |
| Cone "straight up from the middle, 55 degrees at the edge" | number | VERIFIED | `GlacialBloomSpell.cs:146-148,312` (0.7 m over 1 m = 55° above the floor) |
| Extra 1.5-4 m/s upward | number | VERIFIED | `SharedVfxGraphs.cs:95-96` |
| Debris "fountains up to about 3-4 m" | number | UNCHECKED | emergent |
| Jets 0.55-1.6x, moved every cast | number | VERIFIED | `SharedVfxGraphs.cs:111`; `GlacialBloomSpell.cs:462-466` |
| Weight 0.6-1.6 | number | VERIFIED | `SharedVfxGraphs.cs:120-121` |
| Bounce per shard 0.3-0.6 | number | VERIFIED | :160-161 |
| Band speeds: grains 0.5-1.6, chunks 0.8-1.25, lumps 0.85-1.15 | numbers | VERIFIED | `SceneBuilder.GlacialBloom.cs:210-212` |
| "bounce 0.45" | number | WRONG | no 0.45 bounce anywhere; per-shard 0.3-0.6 (`SharedVfxGraphs.cs:160-161`) |
| No bounce below 0.8 m/s, friction 5 a second, sleep below 0.25 m/s | numbers | VERIFIED | :166-167, 208 |
| Depth buffer only above 1 m/s; an exact floor plane when slower | behaviour | VERIFIED | :177, 184-191 |
| No rough-surface option | behaviour | VERIFIED | :152 |
| Debris shader writes no depth | behaviour | VERIFIED | `SharedShaderGraphs.cs:118` |
| Collision starts 0.06 s after the burst | number | VERIFIED | `GlacialBloomSpell.cs:46` |
| "a floor a metre down catches pieces that land off screen" | behaviour | WRONG | the plane runs through the effect's origin (`SharedVfxGraphs.cs:182-191`) |
| Seven sprite layers on `VFX_Sprites` / `VFX_SpritesAdditive`, `VfxSpriteLayer` | structure | VERIFIED | `GlacialBloomSpell.cs:283`; `SceneBuilder.GlacialBloom.cs:415-420` |
| Hoarfrost on `VFX_MeshField.vfx`, `Grow` carrying radius and lifetime | structure | VERIFIED | `GlacialBloomSpell.cs:736-743` |
| "Only the ~26 spires remain CPU-driven meshes (§10 allows a dozen or so)" | fact | VERIFIED | `_crystals` ParticleSystem; Engineering.md §10 ("a dozen crystals"). 26 is over the dozen |
| Line 294: hoarfrost on "Unity particle systems ... the hoarfrost moves to the GPU" | fact | WRONG | the hoarfrost is already GPU (`GlacialBloomSpell.cs:132`); line 290 of the page says so |
| Spire shader: micro-facet normals, thickness, refraction, subsurface glow | asset | VERIFIED | `GlacialBloomIceShardParticle.shader:20-41` |
| Ground: darkening disc, faint frost spray, hoarfrost as geometry | structure | VERIFIED | `SceneBuilder.GlacialBloom.cs:165-172` |
| One shadowless point light | structure | VERIFIED | `SceneBuilder.GlacialBloom.cs:330-341` |
| Builders `VfxGraphBuilder`, `SharedVfxGraphs`, `SharedShaderGraphs` in `Assets/Game/Editor/VfxGraphs` | path | VERIFIED | files exist |
| Tool assembly named `Unity.VisualEffectGraph.EditorTests` | asmdef | VERIFIED | `Assets/Game/Editor/VfxGraphs/Unity.VisualEffectGraph.EditorTests.asmdef` |
| That name is "a name VFX Graph, Shader Graph and URP editor all open their internals to" | fact | UNCHECKED | package sources not in this checkout |
| `VfxGraphProbe` | class | VERIFIED | `VfxGraphProbe.cs` |
| Traps (17.6): `SetOperandType`, `FindModelType(name, kind)`, `_` prefix, `DirectionBlend` 0, local space, `VFXComposedParticleOutput`, Back faces | API facts | VERIFIED | manifest 17.6.0; `SharedVfxGraphs.cs:104,89,71,642`; `VfxGraphBuilder.cs:48`. Back holds for the debris only (hoarfrost Both, `SharedShaderGraphs.cs:114`) |
| `m_SupportVFX` by reflection; one Custom Function over `VfxIce.hlsl` | code | VERIFIED | `SharedShaderGraphs.cs:48,131,165-170` |
| `Tools/vfx/` five scripts | files | VERIFIED | all present |
| Frost spray "angular cells must be a multiple of 8" | fact | VERIFIED | `make_frost_spray.py:43` |
| ffmpeg (winget), PIL sheets, Unity CLI `command eval` etc. | tooling | UNCHECKED | outside the repo |
| `ProfilerRecorder` "GPU Frame Time" and "Main Thread" | API | UNCHECKED (part) | "Main Thread" used in `MonsterStressTest.cs:104`; "GPU Frame Time" used nowhere |
| `VisualEffect.aliveParticleCount` | API | VERIFIED | `Assets/Tests/Performance.Tests/AliveCount.cs` |
| ARPG > Build Skill Test Room; F8 day/night; F10 looks | menu/keys | VERIFIED | `SceneBuilder.SkillTestRoom.cs`; `DaylightToggle.cs:43`; `IceLookSwitcher.cs:42` |
| Table: Launch "Cone from a floor disc (0 to 55 degrees off vertical)" | number | WRONG | 55° is above the floor, i.e. 35° off vertical (`GlacialBloomSpell.cs:146-148`) |
| Table: Jets; Weight/bounce; Friction; Rest; Depth collision; Collision start; Debris shader; Snow sway (8 rows) | numbers | VERIFIED (8) | as cited above; sway 0.3 / 2.4 (`SceneBuilder.GlacialBloom.cs:391`) |
| Judge rounds table (about 15 rounds, George's verdicts) | history | UNCHECKED | George's reviews; nothing in the repo records them |

Counted (each row once; the 8-row table line counts 8): **VERIFIED 71, WRONG 25, UNCHECKED 14.** One more row is a ruling (D-063), not a fact.

George's rulings on the page, none of them cited by number: D-060 (replaced), D-062, D-063, D-064, D-081, D-082,
D-083, D-084, D-085, D-086. The page's frame ("at the PoE 2 bar", "PoE 2 style", "Judged against the references", the
§8 method "match Comet's frame 3") rests on D-059 and D-690. Both are replaced, and the frame runs against the 11 Dec
decision.

### Problems

1. **It is a plan that was never built as written, kept as if it were the design.** These parts don't exist: the
   FxProfile recipe system, the `TickScheduler` sequence player, scene-wide layers, per-particle attributes, the
   shockwave advection, the GameRules budgets and the budget check. `GlacialBloomVfx` is still allow-listed.
2. **Stale against its own code.** 25 claims are wrong. Some contradict other lines of the same page: snow ~900
   against 3,300, and the hoarfrost both GPU and CPU.
3. **It runs against George's direction.** Glacial Bloom's look is "PoE 2-style" and paced frame by frame on Comet. The
   11 Dec decision makes effects the game's own. D-675 makes every current effect a placeholder, and D-381 sends
   Glacial Bloom's look to be redesigned. §0 and §3.1 build on PoE2 depth-buffer collision, which the client reading
   shows is rare (§17.7) and which Engineering.md §10 now rules against.
4. **It breaks Prose.md.**
   - 2.2: it copies numbers held in code and data (§7 and the settings table).
   - 2.3: its "The rules (held to every pass)" are rules written as prose.
   - 1.7, 1.8, 1.10: the task order, the open questions, the "Status/accepted plan" header and the lesson/judge-round
     history belong on the board.
   - 1.6: the engineering traps belong in Engineering.md, and the code comments already hold most of them.
5. **Old-studio process.**
   - "for Docs/BACKLOG.md" points at a page that doesn't exist.
   - It sends FX tasks to a definition of done, and §8 is "Written to seed a VFX skill" ("For the VFX skill: run an
     independent scored judge (the Dream Loop)").
   - Its pointers to `CLAUDE.md §6` and `PARKING_LOT.md` "Graphics upgrades" are dead.

### Verdict: RETIRE (git keeps it)

The page has no remaining purpose.

- The plan is unbuilt and superseded by D-675, D-381 and the 11 Dec decision.
- Every number in §7 that is true lives in `GlacialBloomSpell.cs`, `SceneBuilder.GlacialBloom.cs` and
  `SharedVfxGraphs.cs`, where the comments already say the same with George's dated words.
- The rest is history, lessons for a skill, or to-dos.

Before it goes, two things:

- Repoint its 26 pointers. Engineering.md §10's "the plan for skills" line and the code's "Docs/SkillFx.md §7"
  comments should point at nothing or at the code itself.
- If the VFX Graph 17.6 builder traps are wanted, move them as comments into `VfxGraphBuilder.cs`. They are engineering
  facts about Unity, not about this game.

Glacial Bloom's own look is a placeholder due for redesign (D-381, D-675). It needs no page until that redesign
exists.

---

## 2. Docs/SkillFxBrief.md

- **Lines:** 196. **Last changed:** 25 Oct 2026, 1 commit.
- **Usage:** 0 board sessions since 7 Dec; 21 files point at it, mostly skill specs and the old studio's research notes.
- **Purpose:** a template for what George hands over for a new skill's effects, stage by stage, with "if blank"
  defaults, two worked examples, and a brief-to-finished workflow.

### Checked statements

| Statement (short quote) | Kind | Status | Evidence |
|---|---|---|---|
| "built to Docs/Engineering.md §10 (George, 23 Oct 2026...)" | ruling D-059 (replaced by D-690, then D-832; superseded on 11 Dec) | VERIFIED (pointer) | Engineering.md §10 exists, "binding for every effect" |
| §10 summarised as "GPU for visuals, dense layers over hand placement, lit not glowing" | summary of a rule | WRONG | §10 now gives each element its PoE2 lighting case: "trails and sprites unlit, meshes lit". Elsewhere it restates instead of linking (Prose 2.1) |
| "Docs/SkillFx.md §7 (Glacial Bloom) is what a full brief turns into" | pointer | VERIFIED | exists (but see SkillFx verdict) |
| Generated files recorded "in Docs/Assets.md §5" | pointer | VERIFIED | `Docs/Assets.md:9` (generated art recorded in §5) |
| "it must pass the licence rules (CLAUDE.md §6)" | pointer | WRONG | `CLAUDE.md` is `@AGENTS.md`; the licences are `Docs/Assets.md` §1 and rule `r-8yk2` |
| "Codex image generation" | tool | VERIFIED | `Tools/imagegen/` (rule `r-ca8z`) |
| Gameplay shapes "Projectile, MeleeArc, Chain, Movement, GroundBurst" | enum | WRONG | `SkillShape` also has Beam, Wall, Debuff, Rift, Rain, RainStrip (`SkillDefinition.cs:6-`) |
| Elements "Cold, fire, lightning, physical, chaos" | enum | VERIFIED | `DamageType.cs:9-16` |
| Frequency tiers Spam / Regular / Big set "the density and budget tier" | rule/data | UNCHECKED | no code or data holds tiers or FX budgets |
| If-blank defaults: Big gets one soft light and a flash, Spam none; Big gets a small shake | defaults | UNCHECKED | held nowhere in code. Glacial Bloom's shake 0.35 (`GlacialBloomVfx.cs:32`) agrees but is not a tier rule |
| Fireball example: "speed 28 m/s, 1 projectile, explodes in a 1.5 m radius" | numbers | WRONG | `Skill_Fireball.asset`: ProjectileSpeed 20, ExplosionRadius 0.9. The page marks only the clip path as illustrative |
| Glacial Bloom example: `skill.glacial_bloom`, 6.5 m, 1.77 s, up to 20 m | numbers | VERIFIED | `Skill_GlacialBloom.asset` lines 15, 527, 539-540 |
| `icewall.mp4`, `comet.mp4`, `Videos/NVIDIA/...` | sources | UNCHECKED | outside the repo |
| Judged "in a dark and a bright scene (Engineering.md §10)" | pointer | VERIFIED | §10 "Budgets and checks" |

Counted: **VERIFIED 7, WRONG 4, UNCHECKED 3.**

### Problems

1. **The page is process.**
   - It covers how a piece of effect work is asked for, written up, approved and reviewed in rounds ("George gives the
     brief", "Claude writes ... George approves it").
   - Prose.md 1.8 and 1.9 put both on the board: a task's wanted/done-when, and how work moves.
   - `Docs/SkillBriefs/`, its save location, was never created. Nobody used the page in the board's sessions (0).
2. **Its defaults copy PoE2.**
   - It asks for "PoE 2 art paths" as references and defaults the palette to "PoE 2 restraint".
   - Since 11 Dec, effects are the game's own. `r-n3wx` makes a skill effect's content design.
3. **It restates Engineering.md §10 instead of linking it,** and the restatement is out of date. Its shape list and
   Fireball numbers are wrong.

### Verdict: RETIRE (git keeps it)

What it does is a task template, and that belongs on the board.

- If George still wants to hand over effect briefs, the board's effect-task template should carry the field list
  (feel, references and what to take from each, the numbers the look must match, stages, how it ends).
- The template must drop the PoE2 defaults and point at the skill's data for numbers, not copy them.
- The examples and the workflow should not be carried over.

---

## 3. Docs/VfxReference.md

- **Lines:** 140. **Last changed:** 25 Oct 2026, 1 commit.
- **Usage:** 2 board sessions since 7 Dec; 15 files point at it.
- **Purpose:** notes (23 Oct 2026) on how Path of Exile's ice effects are built, for the Skill FX work. The sources are
  George's extracted art folder, GGG's ExileCon talk and an artist's clips.

### Checked statements

| Statement (short quote) | Kind | Status | Evidence |
|---|---|---|---|
| "CLAUDE.md's rule on ripped game assets stands" | pointer | WRONG | `CLAUDE.md` is `@AGENTS.md`; the rule is `r-8yk2` |
| Extract `Documents/art`: "It is the PoE 2 client's art" | source | WRONG | `Docs/Reference/PoE2/README.md:98`: the extract's `art/` "is not" the client's; 518,351 of its 892,807 files are the first game's. D-805 and `r-rkqr`: no longer a source |
| `particles/monster_particles/act5_four` holds PoE 2's own effects | path | UNCHECKED | the client has `art/particles/monster_particles/act2_four` and `act3_four` (`rendering-graphs.csv:13`, `water-materials.csv`), but no committed reading names `act5_four` there; in the client, `act5_four` effects sit under `metadata/effects/spells/monsters_effects/act5_four/` |
| Each system an `_update` (simulation) and a `_render` (look) | structure | VERIFIED | client graph groups ParticlesUpdate and ParticlesRender (`rendering/17-effects-in-the-frame.md:34`; `rendering-graphs.csv`) |
| ExileCon talk; Gabriel Sanches clips | sources | UNCHECKED | outside the repo |
| §1 crystal texture sets (core, jagged ...) and the four-map table | fact about PoE | UNCHECKED | read from the extract's art (not a source); not in the client readings |
| Glacial Cascade's shard material stack | fact about PoE | UNCHECKED | same; Glacial Cascade is a first-game skill |
| §1 "For us": our crystal shader has "no micro-facet normal map, no inner glow map and no thickness" | fact about our game | WRONG | `GlacialBloomIceShardParticle.shader:20-41` has `_IceNormal` (micro-facet), `_IceMask` (R thickness, B inner glow) and `_InnerGlow` |
| §2 "DarkenTex" is "the second most used piece in the cold materials" | count | UNCHECKED | the client's `general/darkentex.fxgraph` is referenced by 22,224 materials (`rendering-graphs.csv`); no reading ranks it within cold materials |
| §3 "Most cold textures are small (64 to 256 pixels)" | count | UNCHECKED | extract art |
| §3 node names ScaleMoveUV, MuddleTex, SoftAlphaParticle, FadeEdges, HeightFade, Shimmer | names | VERIFIED | all present in `rendering-graphs.csv` / `materials-by-kind.csv` / `rendering-names.csv` |
| "Our particle shader already has noise distortion" | fact | VERIFIED | `Assets/Game/Art/Shaders/VfxParticle.shader` (the "add scrolling, shimmer" to-do appears done there too) |
| §4 flipbook sizes 11×11, 8×8, 5×5 | numbers | UNCHECKED | extract art |
| `Tools/vfx/bake_fire_puff.py` | file | VERIFIED | exists |
| §5 "ProjectiveCracks", "HeightTerrainProject" | names | VERIFIED | `rendering-graphs.csv`; `rendering/15-decals.md` |
| "our frost is a flat quad" | fact | VERIFIED | `SceneBuilder.GlacialBloom.cs:171` (now drawn at alpha 0) |
| §6 Glacial Cascade's rig and animation files | fact about PoE | UNCHECKED | extract art |
| "Glacial Bloom grows its crystals by scaling them in code" | fact | VERIFIED | `GlacialBloomSpell.cs:591-608` |
| §7 PoE2 particles "colliding with the ground through the depth buffer" | fact about PoE2 | WRONG | client §17.7: the ground plane is the common collider (9,670), the depth buffer 37 |
| §8 art direction from the clips (thin and sharp, restraint, colour, teal in Cold Snap) | observation | UNCHECKED | clips outside the repo |
| §9 Ice Caster crystals as `InfiniteParticles` with a 30° tilt and non-uniform scale | fact about PoE2 | UNCHECKED | the client has `gpuparticles/update/infiniteparticles.fxgraph` (marked unread); no reading names the Ice Caster |
| Ice surface: scattering colour (0.40-0.50, ...), gloss doubled | numbers | UNCHECKED | not in any client reading |
| "It needs the opaque (scene colour) texture, which our PC renderers already have on" | fact about our game | WRONG | `Assets/Settings/PC_RPAsset.asset:23` `m_RequireOpaqueTexture: 0` (the effects read the game's own frame copy, FrameOrder) |
| Impact debris: impulse about -147 ± 25, bounce 0.15, friction 0.24, rolling | numbers | UNCHECKED | the Wendigo graphs are marked "unread" in `rendering-graphs.csv` |
| "Smoke and mist are lit" (6×6 flipbooks, normal map, subsurface) | fact about PoE2 | UNCHECKED | no reading of those materials. By draw, 57% of PoE2's effect draws are unlit (`17-effects-in-the-frame.md:387-394`) |
| Sparkles at HDR 15 × scrolling Voronoi | numbers | UNCHECKED | not read |
| Ground frost decal, gloss 0.95 | number | UNCHECKED | not read |
| Shockwave blue (0.28, 0.63, 1), zoom-distortion sphere | numbers | UNCHECKED | not read |
| Units "radii of 35-60, velocities in the hundreds" | numbers | UNCHECKED | not read for these effects |

Counted: **VERIFIED 7, WRONG 5, UNCHECKED 17.**

### Problems

1. **Its main source is invalid.** Most of the page comes from George's 0.5.5.8 extract's `art/` folder, which the
   client census shows is mostly Path of Exile 1. It is no longer a source (D-805, `r-rkqr`). The "PoE 2" examples
   are largely first-game skills (Glacial Cascade, Cold Snap, Frost Bolt).
2. **Nothing numeric in §9 has been re-read from the client.** The committed client readings (`rendering/17`)
   contradict the page on collision. They also qualify it on lighting.
3. **Its "For us" lines are stale to-dos.** The ice shader now has normal, thickness and glow; the particle shader has
   distortion and scrolling. "Next pass" plans for Glacial Bloom belong on the board, if anywhere.
4. **It runs against George's direction.** It is a page of PoE techniques for our effects. Since 11 Dec the effects are
   the game's own. Engineering.md §10 holds the engineering rules, and the client readings hold what PoE2 does.
5. It cites a dead `CLAUDE.md` rule and records its writing date (history).

### Verdict: RETIRE (git keeps it)

- Its facts are either from a non-source, unchecked, or wrong about our own game.
- What PoE2 does is now read from the client into `Docs/Reference/PoE2/rendering/`.
- How our effects are built belongs in Engineering.md §10.
- What our effects look like is design for the VFX work, not copied.
- Any technique still wanted (darken-then-add, projected ground frost) should be re-read from the client into the
  rendering reading, or stated once in Engineering.md §10 (where "Darken, then add" and "The ground carries it"
  already are).
- Repoint its 15 pointers: Engineering.md §10's "Sources and detail" line and `SceneBuilder.GlacialBloom.cs:21`.

---

## What I could not check

- Every video or capture: `poe2skill.mp4`, `comet.mp4`, `icewall.mp4`, `Videos/NVIDIA`.
- George's extract (`Documents/art`).
- The spike's uncommitted state.
- Editor measurements: frame times, draw calls, live counts.
- Unity package internals.
- Motion values that only show at run time, such as how high the debris fountains or how far the fog rolls.

Run-time behaviour was judged from code and data only. No editor or play run was made.
