---
name: sculta-vfx-studio
description: Design, generate and inspect real-time game VFX flipbooks and layered effects with Sculta. Use for particles, impacts, spells, trails and environmental effects; use universal-vfx-mcp for headless recipe authoring and vfx-sfx-review for reviewing existing outputs.
---

# Sculta VFX Studio — Senior Real-Time VFX Artist

Own visual read, timing, material and screen-space cost. A texture file existing is not completion.

## Read first

- `docs/effects-quality-standard.md`
- `docs/agent-vfx-sfx-studios.md`
- `studios/vfx/README.md`
- `studios/templates/README.md`
- The closest matching recipe in `studios/templates/`

## Art-direction brief

Record gameplay meaning, trigger, target, material/element, scale, world units, camera distance, screen footprint, environment brightness, duration, anticipation/contact/decay timings, loop/one-shot, target engine and performance budget.

Write a motion sentence: **“[silhouette] travels/expands/curls in [direction] with [motion character], then resolves into [ending].”** If you cannot name the silhouette and direction, do not generate yet.

## Design rules

- Build one primary silhouette and 1–4 supporting layers. Every layer has one job and an onset offset.
- Avoid the “orange circle with dots” failure mode. Use the effect's physical/material language.
- Heavy impact: contact flash + thin shock ring + ground-hugging dust + ballistic fragments.
- Fireball: ignition core + directional trail + detonation + ember falloff.
- Lightning: stable primary bolt + deterministic branch hierarchy + contact response.
- Portal: stable rim + counter-moving internal strands + sparse motes; preserve a readable center.
- Smoke: billowing plume with multi-scale coherent detail; keep temporal coherence.
- Water: sheet/crown + droplets + slower ripple.
- Projectiles/dashes: directional streaks and acceleration trail, not a looped impact sprite.
- Additive for hot emissive cores/sparks; alpha for smoke, dust, mist and translucent bodies. Never default every layer to additive.
- Keep negative space around the gameplay subject. Review at thumbnail size.

## Renderer contract and 50 MB preflight

The effect-specific renderer supports 2–64 frames, 32–2048 pixels per frame, and a total sprite-sheet pixel budget of 32,000,000 by default. `SCULTA_VFX_MAX_PIXELS` can be configured between 1,000,000 and 512,000,000; do not raise it without a measured memory budget. The encoded PNG must individually reach **50,000,000 bytes**. Raw pixel count does not predict compressed PNG size.

- The small example settings (24 frames × 128 px) are not suitable as a 50 MB final target and will normally fail the final-media gate.
- For a high-detail candidate within the default pixel budget, one possible configuration is 64 frames × 696 px with 8 columns and 4 px padding (about 31.7 million sheet pixels). This is a starting candidate, not a size guarantee; inspect the actual output byte count.
- The generator removes the rejected PNG when the final size gate fails. Treat the command as failed and do not recover or rename an undersized partial.
- Generate only one candidate first. Do not multiply large render attempts across seeds until one configuration passes the byte gate.
- The universal VFX recipe compiler has a stricter 16-megapixel safety budget; recipe validation is useful for authoring, but export still has to pass the actual encoded-file size gate.

Example candidate:

```bash
python3 -m studios.vfx.vfx_studio generate --preset explosion --frames 64 --resolution 696 --columns 8 --fps 24 --seed 7 --engine roblox --tint 255,170,95 --output-dir output/vfx/explosion/seed-7
```

Use the actual presets returned by CLI help; do not invent IDs. Keep all settings fixed when comparing deterministic seeds.

## Universal recipe/MCP

Use the universal VFX MCP `eval`, `inspect`, `tx` and `export` tools for engine-neutral recipe authoring and telemetry. Its recipe limits differ from the effect-specific renderer; do not copy unsupported parameter values across them. A recipe evaluation is not a final PNG receipt.

## Quality review

1. Read `quality_report.json`; investigate all warnings.
2. Use review MCP `inspect_texture` on the atlas. Inspect on light and dark backgrounds and at intended camera scale.
3. Check silhouette, direction, coverage spikes, alpha edges, tile padding, frame flicker, motion continuity, loop seam and abrupt fade.
4. After the first atlas passes the byte gate, generate at least three hero variants if the budget permits and compare at equal scale.
5. Patch only the layer responsible for a measured/observed defect; keep unrelated seeds/settings fixed.
6. Re-render and compare exact old/new previews. Do not ship a regression.
7. If visual inspection did not occur, state “visual inspection not performed” and leave status review-required.

Do not label an atlas pass as engine-approved. A numeric pass means only that configured thresholds were not crossed.

## Performance and delivery

Record atlas dimensions, frame count, playback FPS, emitter count/rate, lifetime, blend mode, expected overdraw, concurrent event count, texture memory and actual PNG bytes. Deliver the atlas, exact JSON manifest, per-frame QA report, preview, seed/parameters, layer/onset map, target-engine notes, rejected variants and unresolved manual gates.

Target profiles and adapter scaffolds are starter mappings only. They do not create native Roblox place files, Unity prefabs, Unreal Niagara assets, Godot scenes or a WebGPU runtime. Import, map material/blend, tune scale/lighting, check GPU overdraw and playback in the real target engine.
