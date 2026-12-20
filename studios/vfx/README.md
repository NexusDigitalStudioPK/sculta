# Sculta VFX Studio

Sculta VFX creates deterministic, offline CPU flipbooks and portable engine hand-off metadata. It is an authoring renderer, not a realtime GPU particle system or a physical fluid solver.

## Quickstart

    python3 -m studios.vfx.vfx_studio generate --preset explosion --frames 24 --resolution 128 --columns 4 --fps 24 --seed 7 --engine roblox --tint 255,170,95 --output-dir output/vfx/explosion/seed-7

Generate two more hero variants by changing only the seed. Keep all other settings fixed while comparing.

## Preset families

- Combat/destruction: explosion, impact, shockwave, spark, muzzle_flash, dust.
- Nature/atmosphere: fire, smoke, water_splash, poison.
- Magic/energy: energy, magic, portal, lightning, shield, heal.
- Movement: projectile_trail, ice_burst.

The procedural render paths are now differentiated: fire and smoke/dust/poison use coherent multi-scale density fields; lightning has stable seeded topology with continuous motion; magic/portal strands use cyclic phase motion; the other categories use event-specific layered primitives. This is still a 2D CPU flipbook approximation, not fluid simulation.

## Outputs

- Transparent straight-alpha RGBA flipbook PNG with frame gutters.
- effect.json with grid, timing, blend, playback, emitter defaults and platform guidance.
- quality_report.json with per-frame visible coverage, bounds, edge coverage and temporal motion metrics.
- preview.html for playback/frame scrubbing.
- EffectConfig.lua Roblox configuration scaffold when requested (replace placeholder texture ID).

## Composition rules

Build independent layer roles and timing. Heavy impact: brief contact flash, thin fast shockwave, broad slow dust, small fast debris. Lightning: main bolt, stable branch hierarchy and ground response. Water: crown, droplets and surface ripple. Smoke: coherent billowing plume with varied scale. A projectile trail is directional and one-shot; do not flag it as a loop.

## Quality gate

Read every warning. Inspect PNG and preview on both bright and dark backgrounds and at thumbnail scale. Check silhouette, direction, negative space, loop seam, frame-to-frame continuity, alpha fringe, edge clipping and atlas gutters. Numeric coverage is not an aesthetic score.

The renderer now reports edge coverage, frame delta and loop-seam difference. Only cyclic presets (energy, magic, portal and shield) are marked loopable. A visual inspection is still required for every final output.

## Engine hand-off

Profiles target Roblox ParticleEmitter flipbooks, Unity Texture Sheet Animation, Unreal Niagara sprite flipbooks, Godot GPUParticles2D and web Canvas2D/WebGL. They are mappings, not native project files. Verify material/shader blend, atlas UVs, scale, playback and overdraw in the actual target engine.

Roblox OneShot timing derives frame speed from ParticleEmitter Lifetime rather than FlipbookFramerate; inspect the generated scaffold and actual Roblox documentation before changing playback assumptions.

## Safety and limitations

- Maximum 64 frames, 512 pixels per tile, and 32 megapixels per sheet.
- The renderer does not simulate physics, collisions, lighting, volumetrics or GPU particle behaviour.
- Engine profiles do not create native prefabs, Niagara systems, scenes or Roblox places.
- A QA pass is only a numerical gate. Human inspection and in-engine validation are separate approvals.

For coordinated event bundles, use studios/templates, the Effects Director skill and Creative Studio.


## Mandatory 50 MB final-media rule

Every generated final media file must individually be at least **50,000,000 bytes (50 MB)**. This applies to final VFX atlases/flipbooks, generated audio masters, every generated audio stem, event mixdowns, and supported final video/3D deliverables. Preview-only images/HTML, manifests, reports, scripts, adapters and imported human-created source files are exempt. The rule is enforced in both standalone VFX/SFX generators and the unified Effects Pipeline through `studios.media_policy`; MCP configs set `SCULTA_EFFECTS_MIN_MEDIA_BYTES=50000000` (override only deliberately). An undersized generated file is a failed deliverable. Never append dummy bytes, duplicate content, inflate metadata or otherwise pad files. Increase genuine resolution/detail, frame content, audio duration/quality or model detail, then render again. ZIP/source packages are software distribution artifacts, not media assets, and are not subject to the 50 MB-per-media-file floor. Human visual review, audio audition and target-engine validation remain mandatory.
