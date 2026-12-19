# Sculta VFX Studio

The VFX Studio creates effect-specific transparent RGBA flipbooks and engine-integration metadata. It is an offline CPU texture renderer, not a realtime GPU particle simulator.

## Quickstart

    python3 -m studios.vfx.vfx_studio generate --preset explosion --frames 24 --resolution 128 --columns 4 --fps 24 --seed 7 --engine roblox --tint 255,170,95 --output-dir output/vfx/explosion

## Presets

Combat/destruction: explosion, impact, shockwave, spark, muzzle_flash, dust.

Nature/atmosphere: fire, smoke, water_splash, poison.

Magic/energy: energy, magic, portal, lightning, shield, heal.

Movement: projectile_trail, ice_burst.

## Real outputs

- Preset flipbook PNG with straight RGBA transparency.
- effect.json with playback, grid, blending, emitter defaults and platform integration profiles.
- quality_report.json with per-frame visible coverage, alpha bounds and frame-change data.
- preview.html for playback and frame scrubbing.
- EffectConfig.lua when the selected engine is Roblox (placeholder texture ID must be replaced).

## Layer design

A recognizable event uses different layer roles and timing. For a heavy hit, use a very brief contact flash, a thin fast shockwave, broad slow dust and small fast debris. For a lightning strike, combine the main bolt, branches and a ground response. For water, separate the crown, droplets and surface ripple. Do not use one orange explosion sheet for unrelated effects.

## Quality and engine integration

Roblox flipbook playback has one special timing rule: OneShot mode derives the per-frame speed from particle Lifetime and ignores FlipbookFramerate. The Roblox scaffold therefore sets particle lifetime to frames / effective FPS for one-shot presets (looping presets retain the emitter lifetime range). Roblox caps FlipbookFramerate at 30 FPS. The exported atlas includes per-frame transparent gutters to reduce texture-frame bleed under filtering; always inspect the imported result in Studio.


Generate multiple seeds for hero effects. Open preview.html and inspect the PNG on both dark and bright backgrounds. Read quality_report.json, but remember its coverage metrics are not an aesthetic score. Investigate every review warning and reject unreadable, clipped or flickering results.

Target engine profiles are supplied for Roblox ParticleEmitter flipbooks, Unity Texture Sheet Animation, Unreal Niagara sprite flipbooks, Godot GPUParticles2D and web Canvas2D/WebGL. These profiles are mapping guidance, not native engine projects. Blend settings in the manifest must match the actual material/shader.

## Safety and limits

- Maximum 64 frames, 512 pixels per tile and 32 megapixels per sheet.
- The CPU generator creates atlas textures; it does not simulate real particle physics, collisions, lighting or volumetric fluids.
- Engine profiles do not create native prefabs, Niagara systems, scenes or Roblox places.
- A report marked pass only means the simple automated frame checks passed. A person/agent must still inspect the preview before final approval.

Official Roblox reference: https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter and https://create.roblox.com/docs/effects/particle-emitters.

For complete event bundles, start with the event recipes in studios/templates and the Creative Studio.
