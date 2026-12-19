# SFX Studio

Synthesize real, deterministic game sound effects as mono PCM WAV files. Python's standard library only.

## Quickstart

```bash
python3 -m studios.sfx.sfx_studio generate \
  --preset impact --sample-rate 44100 --seed 7 \
  --output-dir output/sfx/impact
```

Outputs: `impact.wav` (actual 16-bit PCM audio) and `impact.json` (duration, sample rate, seed and synthesis metadata).

Presets: `laser`, `explosion`, `impact`, `whoosh`, `magic`, `powerup`, `pickup`, `footstep`, `electric`.

Use `--duration`, `--volume`, `--sample-rate` and `--seed` to create variations. Audition before shipping. Layer components for richer events (for example low explosion boom + debris ticks + air tail).
