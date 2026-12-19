---
name: sculta-sfx-studio
description: Create procedural game sound effects as actual WAV assets with Sculta's SFX Studio, including impacts, explosions, lasers, whooshes, magic, powerups, pickups, footsteps and electricity.
---

# Sculta SFX Studio

Read `docs/agent-vfx-sfx-studios.md` and `studios/sfx/README.md` first.

Generate a real PCM audio file:

```bash
python3 -m studios.sfx.sfx_studio generate --preset impact --sample-rate 44100 --seed 7 --output-dir output/sfx/impact
```

Presets: `laser`, `explosion`, `impact`, `whoosh`, `magic`, `powerup`, `pickup`, `footstep`, `electric`.

The tool writes a mono 16-bit PCM `.wav` and a JSON metadata sidecar. Set `--duration`, `--volume`, `--sample-rate` and `--seed` to create variations.

## Production rules

- Define event purpose, material/weight, distance, timing, pitch, intensity and loop/one-shot behavior.
- Layer transient, body and tail components for richer signature sounds.
- Generate variations, listen and select the strongest. Verify duration, sample rate and headroom.
- Integrate volume, spatial falloff and concurrency in the target engine.
- Do not claim to have listened to a sound if it was only generated.
