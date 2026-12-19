# Sculta SFX Studio

Create deterministic procedural game sounds with a mixed mono PCM WAV, editable per-layer stems and objective signal metadata. The generator uses Python's standard library only.

## Quickstart

    python3 -m studios.sfx.sfx_studio generate --preset impact_metal --duration 0.42 --sample-rate 44100 --seed 19 --pitch 0.92 --volume 0.72 --engine roblox --output-dir output/sfx/metal-impact/seed-19

Generate several hero variants with different deterministic seeds. Compare them at matched perceived level.

## Preset catalogue

- Combat: laser, explosion, impact, gunshot, sword_slash, sword_clash, shield_block, damage, death, ricochet.
- Movement: whoosh, dash, jump, land, footstep, footstep_grass, footstep_gravel, footstep_metal.
- Magic/elemental: magic, powerup, electric, teleport, portal_open, heal, water_splash, thunder, wind, ice, poison, monster_growl.
- Reward/UI: pickup, coin, chest, ui_click, ui_confirm, ui_error.
- Materials: impact_wood, impact_metal, impact_stone.

## Sound architecture

Build from roles: transient for event timing, body for weight, texture for material identity, tail for decay/resonance. Avoid frequency masking, redundant low-frequency layers and full-spectrum noise in every layer.

Selected recipes now use explicit ADSR sustain/release, formant-like layers, swept one-pole filter motion and controlled modulation. Saw/square oscillators use polyBLEP band-limiting and the renderer caps frequency relative to the sample-rate Nyquist limit. These techniques improve control but do not replace listening.

## Outputs

- Mixed mono 16-bit PCM WAV.
- Separate component WAV stems in a named layer directory.
- JSON metadata with seed, pitch, volume, recipe settings, peak/RMS, DC offset, crest factor, transient/spectral telemetry, pre-limiter drive and quality warnings.
- Engine integration guidance.

The universal recipe compiler additionally exports one WAV per named layer when the stems format is requested, and records filter sweeps and band-energy telemetry.

## Quality gate

Inspect master and stem telemetry, then actually audition master and important stems. Check attack, body weight, material, tail, clicks, clipping, masking, excessive sub/treble and repeat fatigue. Compare variants at matched levels, solo and in the intended mix. Peak/RMS pass does not imply a good sound.

The output is procedural synthesis, not recorded Foley, voice, music or a complete middleware project. Mono positional audio is intentional; the target engine must spatialize it. Set attenuation, concurrency, cooldown, mixer routing and final volume in the real game.
