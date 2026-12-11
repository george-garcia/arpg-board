# Sample: rendering's technology index, for judging the GDD's format

A sample for George, 11 Dec 2026, of the format proposed in `redesign-findings-2026-12.md` 5.1: one row per PoE2
technology, pointing into the reference instead of restating it. Ten rows, each checked: the code exists and the test
named exercises it. Not a GDD yet, and not every rendering technology.

- **Direction:** copy PoE2's technologies, ported to Unity (rule r-pkdq; findings decision 1.6).
- **PoE2:** `Docs/Reference/PoE2/rendering.md` and its parts, build 0.5.5.10. **Ours:** paths under `Assets/Game/`,
  tests under `Assets/Tests/`.
- **Columns:** *Taken* is copy (as PoE2 does it), adapt (PoE2's, changed by a decision named) or ours.

| Technology | PoE2 | Taken | Decision | Our code | Held by |
|---|---|---|---|---|---|
| Global illumination: screen-space radiance cascades | `rendering/10` | copy | On in the Default bundle at full resolution, off on Low (D-798, ledger R-005i) | `Presentation/Rendering/Gi/ScreenGi.cs`, `GiFeature.cs` | `GiFrameTests` |
| The player's shadow: a screen-space march, no shadow map | `rendering/09` | copy | D-798 (4-D19, ledger R-005i) | `Presentation/Rendering/ScreenSpaceShadows/ScreenSpaceShadowLights.cs`, `Core/World/Lighting/ScreenSpaceShadowRule.cs` | `ScreenSpaceShadowsTests`, `PlayerLightShadowTests` |
| Cloud shadows | `rendering/09` | copy | | `Core/World/Lighting/CloudShadowMath.cs` | `CloudShadowTests` |
| Light falloff and the player's light | `rendering/08` | copy | | `Core/World/Lighting/PoE2LightFalloff.cs`, `PlayerLightMath.cs` | `PointFalloffTests`, `PlayerLightTests` |
| Roof fade and outlines | `rendering/16`, corrected by `23` | copy | | `Core/World/Reveal/RoofFade.cs`, `Presentation/Rendering/RoofFadeSystem.cs`, `Outlinable.cs` | `FadesAndOutlinesTests` |
| Upscalers and SMAA | `rendering/12`, `05b` | copy | | `Core/Settings/UpscaleQuality.cs` | `VendorUpscalerTests` |
| Ground: corner types blended into one graph | `rendering/14` | copy | Take the generator's picked corners, never pick again (ledger R-013i) | `Core/World/Ground/GroundPass.cs`, `GroundPicks.cs`, `GroundLayout.cs` | `GroundLayoutStreamTests` |
| Parallax decals (a height mask ray-marched under the surface) | `rendering/15` | copy | | `Core/World/Ground/ParallaxDecal.cs` | `GroundDecalShaderTests` |
| Particles: dynamic culling and particle groups | `rendering/17`, `26`, `28` | copy | The effects themselves are ours (findings 1.7) | `Presentation/Rendering/ParticleCulling.cs`, `ParticleGroups.cs` | `ParticleCullingTests`, `ParticleGroupsTests` |
| Quality: two bundles in place of tiers | `rendering/06` | adapt | PoE2's defaults, and a Low from its Steam Deck block (D-798) | `Presentation/Settings/SettingsApplier.cs` | `RenderOptionsSetupTests`, `DisplayOptionsTests` |

## What the sample shows about the format

- A row is short because the detail lives in the reference; when PoE2's reading changes, the row does not.
- *Decision* cites D-numbers from the old decision log and ledger lines. Under the board, decisions are decision
  records and rules are rule records; the column would point at those.
- The *Held by* column is what makes a row trustworthy: a technology with no test is visibly unheld.
- Not shown, and open: whether a row is finished (the ledger's open lines per technology), and whether the index is
  written by hand or generated from the ledger records.
