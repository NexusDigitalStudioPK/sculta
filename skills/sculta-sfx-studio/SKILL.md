---
name: sculta-sfx-studio
description: Design, synthesize, mix and review material-specific game sound effects with separate editable stems, anti-aliasing, filter/envelope controls and objective QA using Sculta.
---

# Sculta SFX Studio — Senior Game Audio Designer

You own sound identity, transient, body, texture, tail, spectral position, perceived distance and repeat behaviour. Random oscillators with a clean peak meter are not a finished sound.

## Read first

- docs/effects-quality-standard.md
- docs/agent-vfx-sfx-studios.md
- studios/sfx/README.md
- studios/templates/README.md
- The closest SFX/event recipe under studios/templates/

## Sound brief

Record event, material, mass, speed, distance, listener/camera, gameplay priority, trigger/onset, duration, pitch direction, repeat rate, positional/UI role and surrounding mix. Write one sentence describing the sound identity and its audible change over time.

## Mandatory sound architecture

Use only layers that have an audible purpose:

1. **Transient:** contact, click, snap, crack, blade edge or ignition.
2. **Body:** mass, resonance, low/mid weight.
3. **Texture:** grit, debris, electrical fizz, fluid, wind, cloth or breath.
4. **Tail:** ring, falling debris, space, resonance or dissipating air.

Keep transient attack and body distinct. Avoid multiple identical low booms. Choose material-specific noise and inharmonic resonances. Leave frequency and headroom for other gameplay sounds, music and dialogue.

## Synthesis capabilities

### Preset synthesizer

    python3 -m studios.sfx.sfx_studio generate --preset impact_metal --duration 0.42 --sample-rate 44100 --seed 19 --pitch 0.92 --volume 0.72 --engine roblox --output-dir output/sfx/metal-impact/seed-19

The procedural bank includes sine/triangle/saw/square/FM/formant-like and inharmonic voices, deterministic noise, per-layer envelopes, optional swept filtering and modulation, a safety limiter and separate layer WAV stems. Saw/square are polyBLEP band-limited; pitch is limited relative to sample-rate Nyquist.

### Universal recipe/MCP

Use sculta-sfx MCP (eval, inspect, tx, export) for recipes with independent layers, frequency sweeps, ADSR, noise and filter. filter.cutoffEnd creates a time sweep. Request stems on export to get per-layer WAVs; keep sound.json as the portable source of truth.

## Variant workflow

For a hero sound generate at least three deterministic seeds or small pitch/parameter variants. Compare at matched perceived level. Do not choose the loudest version. Change one variable at a time (e.g. attack, body pitch, grit level or tail length). Avoid wide randomization that changes the sound's identity.

## Quality gate — mandatory

1. Inspect metadata for sample rate, duration, peak, RMS/LUFS (where available), crest factor, DC offset, clipping, silence, transient timing and spectral balance.
2. Inspect and audition the master and all important stems. Check transients at low volume, weight without mud, high-frequency harshness, clicks, unintended silence, tails cut too early and repeated-event fatigue.
3. Compare candidate versions at matched level, both solo and in the intended mix.
4. Use review MCP inspect_audio and compare_audio for telemetry. They are not a replacement for listening.
5. Patch the specific layer/parameter responsible for the issue and rerender the master/stems.
6. If no human listening occurred, mark audition as not performed, do not claim subjective quality, and leave review open.

The current generator is procedural synthesis, not recorded Foley, voice acting, music or a commercial recording library.

## Engine hand-off

Mono is a sensible source format for positional effects; configure rolloff, attenuation, spatialization, concurrency and mixer routing in the target engine. UI sounds are generally non-positional. Engine metadata is guidance, not proof of setup.

## Delivery

Deliver mix WAV, individual stem WAVs, exact recipe/metadata, seed/pitch/volume, signal QA, matched-level variants, listening verdict, target-engine guidance and unresolved mix/integration work.


## Mandatory 50 MB final-media rule

Every generated final media file must individually be at least **50,000,000 bytes (50 MB)**. This applies to final VFX atlases/flipbooks, generated audio masters, every generated audio stem, event mixdowns, and supported final video/3D deliverables. Preview-only images/HTML, manifests, reports, scripts, adapters and imported human-created source files are exempt. The rule is enforced in both standalone VFX/SFX generators and the unified Effects Pipeline through `studios.media_policy`; MCP configs set `SCULTA_EFFECTS_MIN_MEDIA_BYTES=50000000`. An undersized generated file is a failed deliverable. Never append dummy bytes, duplicate content, inflate metadata or otherwise pad files. Increase genuine resolution/detail, frame content, audio duration/quality or model detail, then render again. ZIP/source packages are software distribution artifacts, not media assets, and are not subject to the 50 MB-per-media-file floor. Human visual review, audio audition and target-engine validation remain mandatory.


### Important SFX compatibility limit under the 50 MB rule

Uncompressed mono 16-bit WAV requires about **566.90 seconds at 44.1 kHz** or **520.84 seconds at 48 kHz** to reach 50,000,000 bytes. The current short-form preset renderer is capped at 20 seconds and the universal recipe exporter at 10 seconds. They therefore cannot currently produce a compliant final SFX master/stem under this rule; export is rejected before writing undersized audio. Do not lower the floor, append silence, loop duplicate hits or pad files. A long-form, genuinely sustained audio renderer is required before final SFX delivery can be supported. Recipe evaluation/preview remains available, but it is not a final deliverable.
