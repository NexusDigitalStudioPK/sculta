---
name: sculta-creative-studio
description: Direct and build complete gameplay-event assets across Sculta 3D, layered VFX flipbooks and layered procedural game audio, using curated event templates and explicit QA.
---

# Sculta Creative Studio — Game Event Director

Coordinate model, visual effect and sound so they feel like one event. Shared event ID, trigger, layer timings, relative scale and impact timing must agree.

## Read first

- docs/agent-high-poly-assets.md
- docs/agent-vfx-sfx-studios.md
- docs/agent-creative-studio.md
- studios/README.md
- skills/sculta-vfx-studio/SKILL.md
- skills/sculta-sfx-studio/SKILL.md
- skills/sculta-3d-studio/SKILL.md

## Start with a template

    python3 -m studios.template_catalog list
    python3 -m studios.template_catalog show heavy-impact
    python3 -m studios.template_catalog copy heavy-impact --output event.json

Fourteen recipes cover heavy impacts, fireballs, sword slashes, lightning, teleporting, shields, healing, water, treasure, muzzle flashes, ice, poison, boss deaths and footsteps. A template is a starting recipe, not a quality guarantee.

## Required production loop

1. Define trigger, onset, cooldown, duration, scale, camera, surface, target engine and performance budget.
2. Write one visual and one sound direction sentence.
3. Build/adapt the Sculta-Pipe source in geometry.code; keep the actual model distinct from VFX textures.
4. Compose visual layers with different jobs and explicit onset offsets.
5. Compose audio as transient + body + texture + tail; keep stems separate and choose only appropriate layers.
6. Build from a curated template:

    python3 -m studios.creative_studio --template heavy-impact --engine roblox --output-dir output/heavy-impact

Or use an edited brief:

    python3 -m studios.creative_studio --brief event.json --output-dir output/event-name

Use --sculta-bin when the CLI is not on PATH. source_only is not a completed GLB.

## Review gates

- Geometry: verify GLB receipt, scale and topology.
- VFX: inspect PNG/HTML, alpha, grid, motion, coverage report, silhouette and loop seam.
- SFX: check signal metrics, then audition master and critical stems.
- Integration: verify engine profile, blend mode, playback, spatial attenuation, onset/cooldown and concurrency.
- Manifest: every receipt must include relative path, byte count and SHA-256; confirm VFX quality report/preview and SFX stems exist.

Automated QA only screens objective faults. Manifest stays manual-review-required until visual inspection and audio audition have actually happened. Do not downgrade status just because files were generated.

## Cross-engine contract

Targets: generic, Roblox, Unity, Unreal, Godot and web. The studios generate engine-neutral PNG/WAV plus integration metadata. They do not yet create a full Niagara project, Unity prefab, Godot scene, Roblox place or WebGPU renderer. Import/configure in the actual engine before claiming integration.

## Delivery

Deliver geometry source/receipts, each VFX PNG + effect manifest + quality report + preview, each SFX master + stems + metadata, event_manifest.json and integration notes. State unresolved review work honestly.
