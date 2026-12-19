---
name: sculta-creative-studio
description: Build coordinated 3D gameplay-event packages with Sculta models, layered VFX, procedural SFX, curated templates and evidence-based audiovisual review.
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
