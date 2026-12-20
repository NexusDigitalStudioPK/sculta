---
name: sculta-creative-studio
description: Plan and coordinate a complete gameplay-event package spanning 3D geometry, VFX and SFX under one event identity and manifest. Use for cross-domain briefs and handoff planning; preflight current render limits before attempting generation.
---

# Sculta Creative Studio

Coordinate geometry, visual effects and sound so they describe the same gameplay event. Use one event ID, one trigger, a shared timeline and consistent material/scale. Do not start a multi-stage build until every required output category passes its capability and delivery preflight.

## Read first

- `docs/effects-quality-standard.md`
- `docs/agent-high-poly-assets.md`
- `docs/agent-vfx-sfx-studios.md`
- `docs/agent-creative-studio.md`
- `studios/README.md`
- `skills/sculta-3d-studio/SKILL.md`
- `skills/sculta-vfx-studio/SKILL.md`
- `skills/sculta-sfx-studio/SKILL.md`
- `skills/sculta-vfx-sfx-review/SKILL.md`

## Mandatory preflight

1. Resolve the requested outputs: final GLB, final VFX atlas, final audio masters/stems, shared timeline and engine handoff.
2. Check that the Sculta CLI exists before promising a GLB. Without it, 3D Studio returns `source_only`; a source script is not a model.
3. Check VFX generation constraints and require the encoded PNG to pass the 50,000,000-byte gate. Atlas dimensions alone do not guarantee the compressed file size.
4. **Stop if the package requires generated SFX.** The current preset renderer is capped at 20 seconds and the universal exporter at 10 seconds, while 50 MB mono 16-bit WAV requires about 566.90 seconds at 44.1 kHz. Both final export paths reject before writing. The current `studios.creative_studio` build order writes geometry first, then VFX, then attempts SFX; running it without this preflight leaves partial files and then fails. Do not invoke it for a final combined package under current constraints.
5. The Creative Studio CLI has no human-audio import path. Supplying a recorded SFX does not make that CLI capable of substituting it. Use the shared Effects Pipeline's import path only as a separately planned workflow, and remember its generated event mixdown must still meet 50 MB.
6. If any required category is blocked, return the event brief, shared timing plan and per-domain handoff tasks only. Ask whether the user wants the feasible subset (for example, 3D + VFX without generated audio) before creating outputs.

## Template discovery

```bash
python3 -m studios.template_catalog list
python3 -m studios.template_catalog show void-rift
python3 -m studios.template_catalog copy void-rift --output event.json
```

Templates are editable starts, not proof that every downstream renderer can complete the event.

## Generation when preflight passes

The current CLI entry point is:

```bash
python3 -m studios.creative_studio --template charged-heavy-slam --engine roblox --output-dir output/charged-heavy-slam
# or
python3 -m studios.creative_studio --brief event.json --output-dir output/event-name
```

After execution, inspect the returned manifest and each receipt. The process exit code alone is insufficient: `geometryStatus=source_only` means no GLB exists. Require an actual non-empty GLB receipt and independently verify each generated media file's byte count and SHA-256.

## Required manifest

Track each asset path, byte count, SHA-256, source recipe, seed, event layer, onset offset, duration, format, target-engine mapping and QA status. Keep geometry source and actual export receipt (or explicit `source_only`); each VFX PNG/effect manifest/per-frame quality report/preview; each SFX recipe/metrics report and an explicit `not_generated` status when no audio file exists; shared event timeline and target-engine notes; rejected variants and review evidence.

## Review gates

- Geometry: actual GLB receipt, strict/topology evidence and round-trip import where possible.
- VFX: actual PNG receipt, image inspection, thumbnail read, alpha, edge clipping, frame motion and loop seam.
- SFX: recipe metrics are not audible QA. Require a playable master/stems and matched-level human audition before subjective approval.
- Timing: visual contact and transient onset agree; loop/one-shot and cooldown match gameplay.
- Engine: check actual material/shader, texture atlas, particle scale, audio attenuation and concurrency.

Do not mark approved from an asset manifest or automated pass. Human visual/audio review and target-engine testing are separate gates.
