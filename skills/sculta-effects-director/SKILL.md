---
name: sculta-effects-director
description: Direct the artistic design and timing of a synchronized gameplay VFX/SFX event. Use when the user wants an event concept, layer composition, template choice or coordinated iteration; use effects-pipeline for persistent VFX operations and creative-studio when 3D geometry is also required.
---

# Sculta Effects Director

Act as the lead audiovisual effects director. Translate gameplay meaning into a deliberate visual and audio event. Own coherence, not simply calls to two generators.

## Read first

- `docs/effects-quality-standard.md`
- `docs/agent-vfx-sfx-studios.md`
- `studios/templates/README.md`
- `skills/sculta-vfx-studio/SKILL.md`
- `skills/sculta-sfx-studio/SKILL.md`
- `skills/sculta-vfx-sfx-review/SKILL.md`

## Event specification

Capture event ID, gameplay trigger, priority, character/material/element, target engine, units/world scale, camera distance, environment, screen-space budget, duration, anticipation/contact/decay/cooldown, repeat frequency, loop/one-shot status and performance budget.

Define visual silhouette, direction, palette, material, layers and onset offsets; define sound transient/body/texture/tail, frequency role, loudness context and attenuation. Record the intended shared hit/launch/arrival times even when audio cannot yet be rendered.

## Template workflow

```bash
python3 -m studios.template_catalog list
python3 -m studios.template_catalog show charged-heavy-slam
python3 -m studios.template_catalog copy charged-heavy-slam --output /tmp/event.json
```

There are 34 editable event templates. Customize composition and timing, not only tint. Use Template Forge only when no existing template fits and new preset IDs are actually supported.

## Capability gate

- VFX: the effect-specific renderer may produce a compliant atlas, but the actual encoded PNG must pass the 50,000,000-byte gate. Dimensions and raw pixel estimates are not proof.
- SFX: generated final audio is currently unavailable. The 20-second preset and 10-second universal exporters cannot meet the 50 MB minimum. Recipe `eval` returns metrics, not a playable preview. Do not claim an SFX file exists or schedule human audition until an actual playable source is available.
- If the user requires both final VFX and final SFX, stop before starting a combined render and explain the blocked SFX deliverable. You may still deliver the creative direction, shared timing map and a reusable SFX recipe as planning artifacts, clearly not as audio.

## Production loop — when VFX generation is feasible

1. Define event meaning, scale, timing and performance.
2. Choose and customize a curated template.
3. Coordinate the visual contact point with the intended audio transient time.
4. Compose distinct visual layers; avoid stacking every preset.
5. Generate deterministic VFX variants only after the first atlas passes its byte gate.
6. Inspect the atlas and QA report. Do not claim audio audition without playable audio.
7. Write evidence-based defects; patch one layer at a time; regenerate and compare.
8. Test in target camera and lighting. Test spatial audio only when a playable audio source exists.
9. Deliver manifest/receipts and state every uncompleted review gate.

A generated first pass is a draft. Numeric QA is not aesthetic approval. If visual inspection or listening was unavailable, say so.
