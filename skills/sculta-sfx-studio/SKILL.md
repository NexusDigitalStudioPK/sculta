---
name: sculta-sfx-studio
description: Design and evaluate material-specific game-audio concepts and procedural SFX recipes with Sculta. Use for sound briefs, layer architecture, recipe validation and audio QA planning; do not claim final synthesis/export while current renderers cannot meet the 50 MB floor.
---

# Sculta SFX Studio

Own the sound identity, transient, body, texture, tail, spectral position, perceived distance and repeat behaviour. A recipe or clean peak meter is not an audible finished sound.

## Read first

- `docs/effects-quality-standard.md`
- `docs/agent-vfx-sfx-studios.md`
- `studios/sfx/README.md`
- `studios/templates/README.md`
- The closest SFX/event recipe under `studios/templates/`

## Sound brief

Record event, material, mass, speed, distance, listener/camera, gameplay priority, trigger/onset, intended duration, pitch direction, repeat rate, positional/UI role and surrounding mix. Write one sentence describing the sound identity and how it changes over time.

## Sound architecture

Use only layers with an audible purpose:

1. **Transient:** contact, click, snap, crack, blade edge or ignition.
2. **Body:** mass, resonance and low/mid weight.
3. **Texture:** grit, debris, electrical fizz, fluid, wind, cloth or breath.
4. **Tail:** ring, falling debris, space, resonance or dissipating air.

Keep transient attack and body distinct. Avoid multiple identical low booms. Leave frequency and headroom for gameplay sounds, music and dialogue.

## Current capability gate — read before calling tools

The repository's final-media policy requires each generated audio master and each generated stem to be at least **50,000,000 bytes**.

- The preset renderer in `studios.sfx.sfx_studio` is capped at 20 seconds. It rejects final generation before writing.
- The universal recipe exporter is capped at 10 seconds. It rejects export before synthesis.
- Mono 16-bit PCM needs about **566.90 seconds at 44.1 kHz** or **520.84 seconds at 48 kHz** to reach the floor. Compression does not make the current short-form WAV export path compliant.
- The universal SFX MCP `eval` validates and synthesizes the recipe internally but returns metadata/metrics only; it does **not** produce a playable preview file. `inspect` reports recipe or existing WAV/OGG metrics. `export` is currently blocked by the size gate.
- Do not run the short preset CLI command expecting a deliverable. Do not claim that a sound was generated, previewed or auditioned. No playable output means no human listening approval.

## Available recipe workflow

When the user wants a sound design specification or a reusable procedural recipe rather than a final WAV:

1. Create a `sculta.sfx/1` recipe with distinct transient/body/texture/tail roles, ADSR envelopes, filter motion, sample rate, duration and deterministic seed.
2. Call universal SFX MCP `eval` to validate the recipe and obtain synthesis metrics.
3. Call `inspect` on the recipe/project to inspect duration, peak, clipping and frequency summary.
4. Use `tx` checkpoints when making iterative recipe changes; change one meaningful parameter at a time.
5. Do not call `export` for a short-form recipe under the current policy. It will reject it.
6. Deliver the recipe JSON and measured metadata as **design artifacts**, not as an audio file. State that no playable preview or final WAV/stems were produced.

For an existing user-provided WAV/OGG, use `inspect` with its path for telemetry and ask a human to audition it in an audio player/DAW at matched perceived level. Imported human-created audio is not a Sculta-generated output.

## Audio QA when playable audio exists

1. Inspect sample rate, duration, peak, RMS/LUFS where available, crest factor, DC offset, clipping, silence, transient timing and spectral balance.
2. Audition master and important stems at matched perceived level. Check transient clarity, weight without mud, harshness, clicks, unintended silence, tail truncation and repeated-event fatigue.
3. Compare candidates both solo and in the intended mix; do not choose the loudest version.
4. Use review MCP `inspect_audio` and `compare_audio` for telemetry only. They do not replace listening.
5. Patch the layer responsible for an observed defect and rerender only when a compliant renderer is available.
6. If no human listening occurred, mark audition as **not performed**.

## Engine handoff

Mono is a sensible source format for positional effects. Configure rolloff, attenuation, spatialization, concurrency and mixer routing in the target engine. Engine metadata is guidance, not proof of setup.

## Delivery status

Separate these states: `recipe_authored`, `recipe_evaluated`, `playable_audio_available`, `human_auditioned`, `final_export_passed`, and `engine_verified`. Never collapse them into a generic “done”.

A long-form sustained-audio renderer with real continuous content, bounded memory use, cancellation and per-stem size validation is required before generated final SFX delivery can be supported. Never lower the 50 MB floor or pad/loop short hits to satisfy it.
