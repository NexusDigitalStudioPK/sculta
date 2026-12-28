# Roblox production integration research — 2026-12-28

**Scope:** Sculta's 3D, VFX, SFX and coordinated Creative Studio workflows for Roblox.
**Review date:** 2026-12-28.
**Change type:** Research and production guidance only; no generator or user asset modified.

## Executive decision

Keep the current generators dependency-free and keep Roblox-specific adapters separate from generic asset generation. The most important recent platform changes are already represented by open, unmerged work in this repository: PR #9 adds a native `ParticleEmitter2D` exporter; PR #10 adds modular Roblox Audio API export; PR #11 wires the Roblox audio/UI-particle workflows into agent skills; PR #12 adds structural GLB inspection; PR #13 records project handoff. Do not duplicate those implementations. Review and test those PRs before treating the capabilities as part of `main`.

This report records the additional platform status and production gates that are not yet covered by those focused PRs.

## Official Roblox changes and integration decisions

| Area | Verified platform status | Sculta decision |
|---|---|---|
| **UI VFX** | `ParticleEmitter2D` became fully released and publishable on **2026-12-09**. It is parented to a `GuiObject`, uses UI offset units, and supports image/spritesheet particles, emission regions, motion, lifetime appearance, blending and flipbooks. | PR #9 is the correct separate adapter. Do not retrofit UI particles into the existing 3D `ParticleEmitter` flipbook generator; retain the UI-vs-world distinction in skills and tests. |
| **World VFX** | Secondary Detail textures, Warp textures and Alpha Erosion were announced as **Studio Beta** on **2026-12-04**. The announcement explicitly said newly created effects could not be published during beta. | Do not emit these beta-only properties in production configs or mark them publishable. Keep the current transparent flipbook fallback; revisit only after Roblox announces general release. |
| **3D asset workflow** | Roblox's Quality Mode for Texture Generation was announced out of beta in the Nov 30–Dec 4 recap. It supports preserving original UVs, using mesh normal maps and improving hierarchy reliability. | Treat generated textures as source assets requiring import review; preserve UVs/hierarchy and inspect material/normal-map results in Studio. PR #12's GLB structural gate is useful but is not visual QA or proof of successful Roblox import. |
| **Game audio** | The modular Audio API work is already covered by PRs #10 and #11. Version 751 release notes add in-viewport visualizations for `AudioEmitter` and `Sound`, and fix `AudioPlayer:Cancel()` so it restores the state before a scheduled play. | Keep the modular `AudioPlayer` + `Wire` routing adapters. Add Studio viewport visualization to the manual spatial-audio review checklist; test cancellation around scheduled playback. Do not revive legacy SoundGroup-based authoring as the default. |
| **Terrain** | Custom Terrain Materials are fully launched and publishable with up to **62** custom materials when Expanded Terrain is enabled. On **2026-12-15**, Roblox said the client-side performance improvements rolled back after launch were still targeted for early January. Separately, Material Slots API and `VoxelBuffer` are available only within Expanded Terrain / SDF Terrain Early Access. | Custom materials are a viable production target; do not claim the rolled-back client performance improvements are live. Keep SDF terrain, virtual texturing, projected decals and `VoxelBuffer` behind explicit Early Access detection/instructions; do not make them required output dependencies. |
| **Physics** | The Next Generation Physics Solver entered Studio Beta on **2026-12-02**. Roblox says it is opt-in for Studio testing and that performance optimization is not complete; beta guidance warns it may currently be slower than the existing solver. | Do not change live-game defaults or claim a performance win. Test the same representative mechanisms with the property enabled and disabled; prioritize character motion, vehicles, collisions and constraint-heavy assemblies. |
| **Performance** | Creator Hub particle guidance emphasizes transparent overdraw, low particle rates, flipbook memory, reuse of textures and testing on low-memory/mobile clients. Version 751 also includes a targeted physics performance fix for zero-effective-air-density fluid-force parts. | Add measurable budgets to future runtime adapters: peak visible particles, transparent layers, texture memory, audio voices and physics assemblies. Profile on actual target devices; do not convert one release-note fix into a general performance claim. |

### Release-state guardrails

- **Released:** `ParticleEmitter2D`; Custom Terrain Materials; Roblox modular Audio API objects; Texture Generation Quality Mode.
- **Beta / Early Access:** ParticleEmitter Detail/Warp/Alpha Erosion; Next Generation Physics Solver; SDF Terrain, virtual texturing, projected decals and SDF `VoxelBuffer` workflow.
- **Not verified as generally rolled out:** the client-side terrain performance improvements that Roblox said were being retargeted for early January 2027.

These distinctions matter to the generated output: a valid Lua scaffold is not necessarily publishable, and an Early Access feature must not silently become a production dependency.

## Peer-reviewed research synthesis

1. **Fukaya, Daylamani-Zad & Agius (2025), “Intelligent Generation of Graphical Game Assets,” ACM Computing Surveys 57(5), DOI: [10.1145/3708499](https://doi.org/10.1145/3708499).** The systematic review frames graphical asset generation as a quality, diversity, data and evaluation problem—not merely prompt-to-mesh generation. Applied here: keep deterministic inputs/seeds, structural validation, visual review and target-engine import checks as separate evidence gates. A structurally valid GLB is necessary but insufficient.
2. **Hendrikx et al. (2013), “Procedural Content Generation for Games: A Survey,” ACM TOMM 9(1), DOI: [10.1145/2422956.2422957](https://doi.org/10.1145/2422956.2422957).** The taxonomy spans content from low-level bits and geometry through spaces, systems, scenarios and design. Applied here: the coordinated event manifest is a useful cross-layer abstraction, but event timing, gameplay purpose and authored constraints must remain explicit rather than being inferred from asset appearance.
3. **Plans & Morelli (2012), “Experience-Driven Procedural Music Generation for Games,” IEEE Transactions on Computational Intelligence and AI in Games 4(3), DOI: [10.1109/TCIAIG.2012.2212899](https://doi.org/10.1109/TCIAIG.2012.2212899).** This peer-reviewed work explores adapting procedural music to player experience. It supports investigating context-aware audio variation, but does not validate Sculta's current short-effect synthesizer or justify automatically generated adaptive music. Keep the current SFX scope to short, deterministic game cues.
4. **Zhang (2020), “Implementation and Optimization of Particle Effects based on Unreal Engine 4,” Journal of Physics: Conference Series 1575, 012187, DOI: [10.1088/1742-6596/1575/1/012187](https://doi.org/10.1088/1742-6596/1575/1/012187).** The paper discusses profiling, LOD, GPU particle launchers and material instruction cost. Its engine-specific results must not be copied as Roblox performance numbers; the transferable lesson is to profile effects and reduce unnecessary work at the target runtime.

**Evidence limitation:** These papers inform workflow and evaluation principles; they do not benchmark Sculta, Roblox Studio, or the generated assets. No paper was found here that justifies a new numeric Roblox-specific triangle, particle, terrain-voxel or audio-voice budget.

## Repository impact and next actions

1. Review PRs [#9](https://github.com/NexusDigitalStudioPK/sculta/pull/9), [#10](https://github.com/NexusDigitalStudioPK/sculta/pull/10), [#11](https://github.com/NexusDigitalStudioPK/sculta/pull/11), [#12](https://github.com/NexusDigitalStudioPK/sculta/pull/12) and [#13](https://github.com/NexusDigitalStudioPK/sculta/pull/13) as separate unmerged changes. Their existence is not evidence that their tests passed or that Roblox Studio runtime validation occurred.
2. For VFX, run `python -m unittest studios.vfx.test_vfx_studio studios.vfx.test_roblox_ui_particles` after PR #9 is incorporated. In Studio, separately validate a UI burst on a `GuiObject` and a world-space flipbook on an Attachment; profile on a low-end mobile device.
3. For audio, run the SFX and Roblox audio exporter tests after PR #10 is incorporated. In Studio, inspect the AudioEmitter visualization and test scheduled `AudioPlayer` cancellation and spatial rolloff.
4. For 3D, run the full studio test discovery after PR #12 is incorporated, then import representative GLBs through Roblox Studio and review importer warnings, materials, normals, collision fidelity and RenderFidelity.
5. For terrain and physics, maintain optional/manual compatibility notes until their beta/early-access APIs are generally released. Build repeatable side-by-side physics and terrain streaming test places before proposing generator code.

## Sources

### Official Roblox sources
- [Full Release: UI Particles — update dated 2026-12-09](https://devforum.roblox.com/t/full-release-ui-particles/4996850)
- [ParticleEmitter Detail, Warp and Alpha Erosion — Studio Beta, 2026-12-04](https://devforum.roblox.com/t/studio-beta-particleemitter-secondary-detail-texture-warp-and-alpha-erosion-effects/5016333)
- [Weekly Recap: November 30–December 4, 2026](https://devforum.roblox.com/t/weekly-recap-november-30-december-4-2026/5016804)
- [Weekly Recap: December 14–18, 2026](https://devforum.roblox.com/t/weekly-recap-december-14-%E2%80%93-18-2026/5038569)
- [Custom Terrain Materials and Performance — December 15 update](https://devforum.roblox.com/t/full-launch-publish-games-with-custom-terrain-materials-and-performance-improvements/4950620)
- [Next Generation Physics Solver — Studio Beta, 2026-12-02](https://devforum.roblox.com/t/studio-beta-next-generation-physics-solver-a-more-stable-foundation-for-physics/5012672)
- [Creator Hub release notes](https://create.roblox.com/docs/release-notes)
- [Creator Hub 2D particle emitters](https://create.roblox.com/docs/ui/2D-particle-emitters)
- [Creator Hub particle emitter performance guidance](https://create.roblox.com/docs/effects/particle-emitters)
- [Creator Hub terrain documentation](https://create.roblox.com/docs/parts/terrain)
- [Creator Hub Audio Objects](https://create.roblox.com/docs/audio/objects)

### Peer-reviewed research
- Fukaya et al. (2025), ACM Computing Surveys, [DOI 10.1145/3708499](https://doi.org/10.1145/3708499).
- Hendrikx et al. (2013), ACM TOMM, [DOI 10.1145/2422956.2422957](https://doi.org/10.1145/2422956.2422957).
- Plans & Morelli (2012), IEEE Transactions on Computational Intelligence and AI in Games, [DOI 10.1109/TCIAIG.2012.2212899](https://doi.org/10.1109/TCIAIG.2012.2212899).
- Zhang (2020), Journal of Physics: Conference Series, [DOI 10.1088/1742-6596/1575/1/012187](https://doi.org/10.1088/1742-6596/1575/1/012187).
