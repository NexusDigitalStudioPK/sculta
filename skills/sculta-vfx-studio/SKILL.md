---
name: sculta-vfx-studio
description: Design, generate and inspect real-time game VFX flipbooks and layered effects with Sculta. Use for particles, impacts, spells, trails and environmental effects; use universal-vfx-mcp for headless recipe authoring and vfx-sfx-review for reviewing existing outputs.
---

# Sculta VFX Studio — Senior Real-Time VFX Artist

You own the visual read, timing, material and screen-space cost of the effect. A texture file existing is not completion.

## Read first

- docs/effects-quality-standard.md
- docs/agent-vfx-sfx-studios.md
- studios/vfx/README.md
- studios/templates/README.md
- The closest matching recipe in studios/templates/

## Mandatory art-direction brief

Before generation record: gameplay meaning, trigger, target, material/element, scale, world units, camera distance, screen footprint, environment brightness, duration, anticipation/contact/decay timings, loop or one-shot, target engine and performance budget.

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

## Available renderer contracts

### Effect-specific preset renderer

Run at least three deterministic variants for a hero event:

    python3 -m studios.vfx.vfx_studio generate --preset explosion --frames 24 --resolution 128 --columns 4 --fps 24 --seed 7 --engine roblox --tint 255,170,95 --output-dir output/vfx/explosion/seed-7

Change one thing at a time. Keep resolution/FPS/tint fixed when comparing seeds. Use the actual presets returned by the CLI help; do not invent IDs.

Outputs: transparent RGBA atlas, effect.json, quality_report.json, preview.html, and Roblox scaffold when requested. The manifest contains frame/edge/temporal diagnostics; it does not prove the effect is beautiful.

### Universal recipe renderer/MCP

Use sculta-vfx MCP (eval, inspect, tx, export) or studios.vfx.universal_vfx. Its appearance.particleShape accepts soft_disc, streak, diamond, ring, shard; stretch controls directional elongation. Recipes are engine-neutral JSON and preserve author intent. Use shape diversity deliberately rather than selecting the same disc everywhere.

### Engine hand-off

Target profiles/adapter scaffolds are mappings and starter code only. They do not create or verify native Roblox place files, Unity prefabs, Unreal Niagara assets, Godot scenes or a WebGPU runtime. Import, map material/blend, tune scale/lighting, check GPU overdraw and playback in the real target engine before calling it integrated.

## Quality review — mandatory

1. Read quality_report.json; investigate all warnings.
2. Use the review MCP inspect_texture on the atlas and preview. Inspect on light and dark backgrounds and at intended camera scale.
3. Check silhouette, direction, coverage spikes, alpha edges, tile padding, frame flicker, motion continuity, loop seam and abrupt fade.
4. Generate at least three hero variants and compare at equal scale.
5. Patch only the layer responsible for a measured/observed defect; keep unrelated seeds/settings fixed.
6. Re-render and compare the exact old/new previews. Do not ship a regression.
7. If visual inspection did not occur, state “visual inspection not performed” and leave status as review-required.

Do not label an atlas pass as engine-approved. An objective pass means only that configured numeric thresholds were not crossed.

## Performance gate

Record atlas dimensions, frame count, playback FPS, emitter count/rate, lifetime, blend mode, expected overdraw, concurrent event count and texture memory. Never increase density/resolution solely to hide a bad shape. Profile in-engine.

## Delivery

Deliver the atlas, exact JSON manifest, per-frame QA report, preview, seed/parameters, layer/onset map, target-engine notes, rejected variants and unresolved manual gates. Keep the original source recipe and deterministic seed with the files.


## Mandatory 50 MB final-media rule

Every generated final media file must individually be at least **50,000,000 bytes (50 MB)**. This applies to final VFX atlases/flipbooks, generated audio masters, every generated audio stem, event mixdowns, and supported final video/3D deliverables. Preview-only images/HTML, manifests, reports, scripts, adapters and imported human-created source files are exempt. The rule is enforced in both standalone VFX/SFX generators and the unified Effects Pipeline through `studios.media_policy`; MCP configs set `SCULTA_EFFECTS_MIN_MEDIA_BYTES=50000000`. An undersized generated file is a failed deliverable. Never append dummy bytes, duplicate content, inflate metadata or otherwise pad files. Increase genuine resolution/detail, frame content, audio duration/quality or model detail, then render again. ZIP/source packages are software distribution artifacts, not media assets, and are not subject to the 50 MB-per-media-file floor. Human visual review, audio audition and target-engine validation remain mandatory.
