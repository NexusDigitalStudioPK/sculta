---
name: sculta-creative-studio
description: Coordinate a complete gameplay-event package spanning Sculta 3D geometry, VFX and SFX. Use when the user requests multiple asset types that must share one event identity and manifest; use specialist skills for a single asset type.
---

# Sculta Creative Studio

Coordinate geometry, visual effect and sound so that they describe the same gameplay event. Use one event ID, one trigger, a shared timeline and consistent material/scale.

## Read first

- docs/effects-quality-standard.md
- docs/agent-high-poly-assets.md
- docs/agent-vfx-sfx-studios.md
- docs/agent-creative-studio.md
- studios/README.md
- skills/sculta-3d-studio/SKILL.md
- skills/sculta-vfx-studio/SKILL.md
- skills/sculta-sfx-studio/SKILL.md
- skills/sculta-vfx-sfx-review/SKILL.md

## Select a template

    python3 -m studios.template_catalog list
    python3 -m studios.template_catalog show void-rift
    python3 -m studios.template_catalog copy void-rift --output event.json

The 34 templates are editable starts. Replace placeholder geometry with the actual event model. If no template fits, use sculta-effects-template-forge.

## Build

    python3 -m studios.creative_studio --template charged-heavy-slam --engine roblox --output-dir output/charged-heavy-slam

Or build a modified JSON brief:

    python3 -m studios.creative_studio --brief event.json --output-dir output/event-name

If the Sculta geometry binary is unavailable, the package must say source_only; a source script is not a GLB.

## Required manifest

Track each asset path, byte count, SHA-256, source recipe, seed, event layer, onset offset, duration, format, target-engine mapping and QA status. Keep geometry source and actual export receipt (or explicit source_only); each VFX PNG/effect manifest/per-frame quality report/preview; each SFX master WAV/per-layer stems/recipe/signal report; shared event timeline and target-engine notes; rejected variants and review evidence.

## Review gates

- Geometry: import/strict/topology evidence.
- VFX: image inspection, thumbnail read, alpha, edge clipping, frame motion and loop seam.
- SFX: telemetry plus actual matched-level audition of master and critical stems.
- Timing: visual contact and transient onset agree; loop/one-shot and cooldown match gameplay.
- Engine: check actual material/shader, texture atlas, particle scale, audio attenuation and concurrency.

Do not mark approved from an asset manifest or automated pass. Human visual/audio review and target-engine testing must be reported separately.


## Mandatory 50 MB final-media rule

Every generated final media file must individually be at least **50,000,000 bytes (50 MB)**. This applies to final VFX atlases/flipbooks, generated audio masters, every generated audio stem, event mixdowns, and supported final video/3D deliverables. Preview-only images/HTML, manifests, reports, scripts, adapters and imported human-created source files are exempt. The rule is enforced in both standalone VFX/SFX generators and the unified Effects Pipeline through `studios.media_policy`; MCP configs set `SCULTA_EFFECTS_MIN_MEDIA_BYTES=50000000`. An undersized generated file is a failed deliverable. Never append dummy bytes, duplicate content, inflate metadata or otherwise pad files. Increase genuine resolution/detail, frame content, audio duration/quality or model detail, then render again. ZIP/source packages are software distribution artifacts, not media assets, and are not subject to the 50 MB-per-media-file floor. Human visual review, audio audition and target-engine validation remain mandatory.
