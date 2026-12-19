# Sculta SFX Studio

Create layered, deterministic procedural game sounds with a mixed mono PCM WAV, editable layer stems and objective signal metadata. The generator uses Python's standard library only.

## Quickstart

    python3 -m studios.sfx.sfx_studio generate --preset impact_metal --duration 0.42 --sample-rate 44100 --seed 19 --pitch 0.92 --volume 0.72 --engine roblox --output-dir output/sfx/metal-impact

## Preset catalogue

Combat: laser, explosion, impact, gunshot, sword_slash, sword_clash, shield_block, damage, death, ricochet.

Movement: whoosh, dash, jump, land, footstep, footstep_grass, footstep_gravel, footstep_metal.

Magic/elemental: magic, powerup, electric, teleport, portal_open, heal, water_splash, thunder, wind, ice, poison, monster_growl.

Reward/UI: pickup, coin, chest, ui_click, ui_confirm, ui_error.

Materials: impact_wood, impact_metal, impact_stone.

## Real outputs

- One mixed mono 16-bit PCM WAV.
- Separate component WAV stems in a preset_layers directory (for example contact crack, low body, surface grit or metallic tail).
- JSON metadata with per-layer settings, seed, volume, pitch, sample rate, duration, peak, RMS, DC offset, crest factor, clipping diagnostics, quality warnings and integration profiles.

The sound is procedural synthesis, not recorded Foley, voice, music or a complete middleware project. Mono positional audio is intentional: the target engine should spatialize it.

## Sound design

Build the sound from roles: transient for exact event timing, body for weight, texture for material identity, tail for decay/resonance. Avoid frequency masking and redundant low-frequency layers. Generate multiple seed/pitch versions and compare at matched loudness. Keep UI and positional audio routes separate.

## Engine profiles

Metadata includes starting guidance for Roblox Sound, Unity AudioSource, Unreal Audio Components, Godot AudioStreamPlayer3D and Web Audio PannerNode. Treat the distances as tuning starting points; calibrate to the scale and acoustic mix of the actual game. Profiles do not create native middleware assets.

## Quality and limits

Peak/RMS/DC/crest checks are automated diagnostics, not listening. Audition the master and important stems before shipping. Set engine-side attenuation, concurrency, cooldown, mixer routing and volume. The synth supports a 1,000,000-sample budget per requested voice render and mono sample rates from 8 kHz to 48 kHz. It does not replace professionally recorded Foley or a dedicated sound-design workstation.

For coordinated gameplay sounds and visuals, use studios/templates and Sculta Creative Studio.
