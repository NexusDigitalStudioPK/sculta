---
name: sculta-sfx-studio
description: Act as a senior game-audio sound designer and create layered, editable procedural PCM WAV effects with stems, signal QA and engine spatial-audio guidance.
---

# Sculta SFX Studio — Game Audio Director

Create a recognizable game sound, not a random oscillator. Design transient, body, texture, tail, spectral balance, material, pitch movement, perceived distance and mix context.

## Read first

- docs/agent-vfx-sfx-studios.md
- studios/sfx/README.md
- studios/templates/README.md
- Matching event recipe under studios/templates/

## Available sound families

- Combat: laser, explosion, impact, gunshot, sword_slash, sword_clash, shield_block, damage, death, ricochet
- Movement: whoosh, dash, jump, land, footstep, footstep_grass, footstep_gravel, footstep_metal
- Magic/elemental: magic, powerup, electric, teleport, portal_open, heal, water_splash, thunder, wind, ice, poison, monster_growl
- Reward/UI: pickup, coin, chest, ui_click, ui_confirm, ui_error
- Material impacts: impact_wood, impact_metal, impact_stone

The synth creates procedural sounds. It does not produce recorded Foley, voice acting, music or a complete middleware project.

## Sound design — mandatory

1. Define event, material, mass, speed, distance, gameplay priority, duration, pitch direction, tail length, repeat rate and positional/UI role.
2. Choose a reference description in words; do not imitate a copyrighted recording exactly.
3. Build separate roles: transient (trigger/contact), body (weight), texture (surface grit/crackle/air/liquid), tail (resonance/debris/decay).
4. Use individual stems to shape balance. Do not stack every available recipe.
5. Avoid frequency masking: multiple huge low booms usually create mud, not power.
6. Use small seed/pitch variation for repeating footsteps, hits and pickups.

## Generate

    python3 -m studios.sfx.sfx_studio generate --preset impact_metal --duration 0.42 --sample-rate 44100 --seed 19 --pitch 0.92 --volume 0.72 --engine roblox --output-dir output/sfx/metal-impact

Outputs:
- Mono 16-bit PCM master WAV
- Individual layer WAV stems under a preset_layers folder
- JSON metadata with recipe, metrics and engine profiles

Generate at least three seed/pitch variants for hero sounds. Compare at matched playback level; do not choose the loudest only because it is louder.

## Quality gate

Automated metrics are not listening. Check the transient is clear at low volume; body has weight without mud; highs are not painful; tail decays without clicks; there is no unintended clipping, abnormal DC offset or near-silent output; stems have matching duration/sample rate; repeat rate will not overwhelm the mix.

Read quality status and investigate every warning. Then actually audition master and important stems. When playback is unavailable say audition not performed. A clean peak/RMS report does not prove the sound is pleasing.

Mono is intentional for positional effects so the engine can spatialize it. UI cues are usually non-positional.

## Engine hand-off

- Roblox: attach Sound to BasePart or Attachment for positional effects; tune rolloff and concurrency.
- Unity: use AudioSource with spatialBlend=1 for positional effects, plus project attenuation and mixer routing.
- Unreal: Audio Component with project Sound Attenuation and Sound Concurrency settings.
- Godot: AudioStreamPlayer3D; set unit size/range to world scale.
- Web: AudioBufferSourceNode into PannerNode; UI cues usually bypass 3D panning.

The engine profile is guidance, not a live engine setup or native middleware asset.

## Delivery

Return master WAV, stems, metadata and signal QA. State preset, seed, pitch, volume and target engine. Explicitly report whether audition occurred and which layers need revision.
