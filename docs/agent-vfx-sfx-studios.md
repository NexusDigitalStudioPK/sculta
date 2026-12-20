# Agent Runbook: Sculta VFX Studio and SFX Studio

Use these studios when a game needs actual VFX texture/audio files, not just a description. Read docs/effects-quality-standard.md before generating or approving assets. For an event that also needs a model, start with the unified Creative Studio and a curated event template.

## Use the shared production pipeline first

For complete audiovisual work, the shared human/agent Effects Pipeline is now the default surface. It owns persistent projects, a shared VFX/SFX timeline, source-file imports, render jobs, one result contract containing both categories, the event mixdown and ZIP64 delivery. See [Effects Pipeline architecture](effects-pipeline-architecture.md) and [Effects Pipeline skill](../skills/sculta-effects-pipeline/SKILL.md). Use the standalone CLI sections below for lower-level rendering or specialized one-off generation, not as a substitute for project/result handoff.

Human editor: `python -m studios.effects_pipeline.server --host 127.0.0.1 --port 8765`.
Agent MCP: `python -m studios.effects_pipeline.mcp_server`.

Agents must always call `get_result` after `get_job` completes, and inspect both VFX and SFX result groups. Large binaries are stored on disk and returned as references/ZIP64 exports.

## 1. Diagnose the existing quality problem

Avoid a generic one-preset-for-everything workflow. A recognisable game event has:
- a silhouette and readable timing for its VFX;
- a transient, body, material texture and tail for its sound;
- distinct layer roles and onset timing;
- an engine-specific blend, playback, attenuation and concurrency setup.

The effect-specific VFX renderer has dedicated procedural composition paths for fire, smoke/dust/poison, lightning, magic/portal, energy/shield, water, ice and impact families. Fire/smoke/poison use deterministic multi-scale density fields; lightning retains a stable seed topology across frames; cyclic strands use periodic phase motion. QA now reports edge coverage, bounding boxes, frame deltas and loop seams. This remains an offline CPU flipbook renderer, not a GPU fluid/particle simulation. The universal VFX MCP additionally supports soft discs, directional streaks, diamonds, rings and shards as particle shapes.

The SFX synth now uses multi-voice recipes with independent exponential or ADSR envelopes, frequency/filter sweeps, filtered noise, formant-like and inharmonic partials, modulation and polyBLEP band-limited saw/square oscillators. It exports separate WAV stems and reports richer spectral/temporal signal telemetry. The universal recipe MCP can also export per-layer stems. This is still procedural synthesis, not recorded Foley or music.

## 2. VFX Studio

Example:

    python3 -m studios.vfx.vfx_studio generate --preset explosion --frames 24 --resolution 128 --columns 4 --fps 24 --seed 7 --tint 255,170,95 --engine roblox --output-dir output/vfx/explosion

Presets:
- Combat/destruction: explosion, impact, shockwave, spark, muzzle_flash, dust.
- Nature/atmosphere: fire, smoke, water_splash, poison.
- Magic/energy: energy, magic, portal, lightning, shield, heal.
- Movement: projectile_trail, ice_burst.

Outputs:
- Transparent straight-alpha RGBA flipbook PNG.
- effect.json with frame grid, loop, blend, emitter suggestions and profiles for Roblox, Unity, Unreal, Godot and web.
- quality_report.json with per-frame coverage, bounding boxes, edge coverage, frame deltas and loop-seam difference.
- preview.html with frame playback/scrubbing.
- EffectConfig.lua Roblox configuration scaffold with placeholder texture ID.

### VFX composition rules

Heavy impact should normally separate a short contact flash, fast thin pressure ring, wider slower dust and fast ballistic debris. Fireball should separate flame core, moving trail, detonation and embers. Lightning should have the primary bolt, secondary forks and ground response. Water should have a crown, droplets and ripple. A long-lived portal should keep a stable readable outer ring while its internal ribbons/motes animate.

Use at least three seed variants for a hero effect. Keep the other variables constant while comparing. Select readable silhouette and temporal motion, not maximum brightness.

### VFX review gate

Check effect.json and quality_report.json, then open the preview/PNG. Look for tile clipping, transparent padding, silhouette, visible frame-to-frame motion, loop seam, coverage spikes and blend mismatch. Coverage QA is only a coarse diagnostic. A pass does not mean the effect looks good. A review status or warning requires investigation. If no image viewer is available, state visual inspection was not performed.

## 3. SFX Studio

Example:

    python3 -m studios.sfx.sfx_studio generate --preset impact_metal --duration 0.42 --sample-rate 44100 --seed 19 --pitch 0.92 --volume 0.72 --engine roblox --output-dir output/sfx/metal-impact

Preset families include:
- Combat: laser, explosion, impact, gunshot, sword_slash, sword_clash, shield_block, damage, death, ricochet.
- Movement: whoosh, dash, jump, land, footstep, footstep_grass, footstep_gravel, footstep_metal.
- Magic/elemental: magic, powerup, electric, teleport, portal_open, heal, water_splash, thunder, wind, ice, poison, monster_growl.
- Rewards/UI: pickup, coin, chest, ui_click, ui_confirm, ui_error.
- Materials: impact_wood, impact_metal, impact_stone.

Outputs:
- Mixed mono 16-bit PCM WAV.
- Individual component stems in a named subdirectory.
- Metadata with layer/mix peak, RMS, DC offset, crest factor, quality warnings and engine profiles.

### SFX composition rules

Use transient for the exact attack, body for weight, texture for material and tail for resonance/decay. Do not put every layer at full volume. Avoid frequency masking and redundant sub layers. Create seed/pitch alternatives and compare at matched loudness.

### SFX review gate

Read signal metrics, then actually audition the master and important stems. Listen for attack, body weight, material, tail, clipping, clicks and masking. Signal metrics do not prove sonic quality. If playback is unavailable, mark audition not performed. Use review MCP compare_audio for telemetry comparisons, but still audition both versions at matched level. Do not call synthesized results professional Foley, recorded ambience or music.

## 4. Reusable event templates

Browse recipes:

    python3 -m studios.template_catalog list
    python3 -m studios.template_catalog show heavy-impact
    python3 -m studios.template_catalog copy heavy-impact --output event.json

The catalogue now contains 34 templates across combat, magic, elemental, movement, reward and ambience events. New recipes include charged-heavy-slam, void-rift, crystal-shatter, fire-breath, earthquake, arcane-parry, rare-loot-drop, dash-afterimage, boss-phase-transition, lightning-chain, poison-spit, ice-spell-cast, shield-break, underwater-bubbles, weapon-ricochet, charged-fireball, monster-roar, heal-resurrection, stealth-cloak and ambient-campfire.

Build without preparing a JSON file:

    python3 -m studios.creative_studio --template heavy-impact --output-dir output/heavy-impact

Templates are editable starting recipes. Their geometry field contains only a placeholder anchor; replace it with the actual event model source.

## 5. Engine integration contract

The studios target generic, Roblox, Unity, Unreal, Godot and web. Output PNG/WAV assets plus profile metadata; they do not create a native project/prefab/system/scene.

- Roblox: import the atlas and map grid/mode/FPS/blending to ParticleEmitter texture-sheet properties. Include transparent gutters between atlas cells to reduce filtering bleed. Roblox OneShot mode derives frame speed from particle Lifetime and ignores FlipbookFramerate, so the generated scaffold sets the particle Lifetime to frames / effective FPS; Loop mode uses the configured FPS. Roblox documents a maximum flipbook rate of 30 FPS. Use Sound attached to BasePart or Attachment for spatial playback; calibrate rolloff and concurrency in Studio.
- Unity: use Texture Sheet Animation and the matching material blend. Use AudioSource spatialBlend and project attenuation/mixer settings.
- Unreal: use the atlas in a Niagara sprite renderer and configure material blending. Route audio through an Audio Component, Sound Attenuation and Concurrency assets.
- Godot: map atlas playback to GPUParticles2D animation; use AudioStreamPlayer3D for world sounds.
- Web: step atlas frames in Canvas2D/WebGL; use Web Audio source nodes and PannerNode for spatial sounds.

Official references:
- Roblox ParticleEmitter: https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter
- Roblox Sound: https://create.roblox.com/docs/reference/engine/classes/Sound
- Unity Texture Sheet Animation: https://docs.unity3d.com/Manual/PartSysTextureSheetAnimationModule.html
- Unity AudioSource: https://docs.unity3d.com/ScriptReference/AudioSource.html
- Unreal Niagara: https://dev.epicgames.com/documentation/en-us/unreal-engine/niagara-overview-for-unreal-engine
- Unreal MetaSounds: https://dev.epicgames.com/documentation/en-us/unreal-engine/metasounds-the-next-generation-sound-sources-in-unreal-engine
- Godot GPUParticles2D: https://docs.godotengine.org/en/stable/classes/class_gpuparticles2d.html
- Godot AudioStreamPlayer3D: https://docs.godotengine.org/en/stable/classes/class_audiostreamplayer3d.html
- Web Audio PannerNode: https://developer.mozilla.org/en-US/docs/Web/API/PannerNode

## 6. Research-informed quality standard

Use docs/effects-quality-standard.md as the acceptance contract. It links current VFX turbulence/temporal-coherence and procedural-audio research. Do not claim the CPU renderer implements a published physical simulation; it borrows design principles and remains an approximation.

## 7. Unified Creative Studio

The Creative Studio builds a model source/export, VFX layers, SFX masters/stems and a shared event_manifest.json. Geometry status must be handled honestly: generated requires a non-empty GLB receipt; source_only means only the script is present.

The event manifest includes per-file SHA-256/size receipts, effect quality reports, previews, SFX stems, engine profiles and manual-review-required status. Do not mark the package fully approved until the VFX preview was inspected and the sound was auditioned.


## Mandatory 50 MB final-media rule

Every generated final media file must individually be at least **50,000,000 bytes (50 MB)**. This applies to final VFX atlases/flipbooks, generated audio masters, every generated audio stem, event mixdowns, and supported final video/3D deliverables. Preview-only images/HTML, manifests, reports, scripts, adapters and imported human-created source files are exempt. The rule is enforced in both standalone VFX/SFX generators and the unified Effects Pipeline through `studios.media_policy`; MCP configs set `SCULTA_EFFECTS_MIN_MEDIA_BYTES=50000000` (override only deliberately). An undersized generated file is a failed deliverable. Never append dummy bytes, duplicate content, inflate metadata or otherwise pad files. Increase genuine resolution/detail, frame content, audio duration/quality or model detail, then render again. ZIP/source packages are software distribution artifacts, not media assets, and are not subject to the 50 MB-per-media-file floor. Human visual review, audio audition and target-engine validation remain mandatory.


### Important SFX compatibility limit under the 50 MB rule

Uncompressed mono 16-bit WAV requires about **566.90 seconds at 44.1 kHz** or **520.84 seconds at 48 kHz** to reach 50,000,000 bytes. The current short-form preset renderer is capped at 20 seconds and the universal recipe exporter at 10 seconds. They therefore cannot currently produce a compliant final SFX master/stem under this rule; export is rejected before writing undersized audio. Do not lower the floor, append silence, loop duplicate hits or pad files. A long-form, genuinely sustained audio renderer is required before final SFX delivery can be supported. Recipe evaluation/preview remains available, but it is not a final deliverable.
