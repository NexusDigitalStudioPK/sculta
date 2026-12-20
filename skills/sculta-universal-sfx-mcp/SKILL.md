---
name: sculta-universal-sfx-mcp
description: Author and evaluate engine-neutral layered SFX recipes through Sculta's headless SFX MCP. Use for reusable recipe JSON, checkpoints and signal telemetry; do not promise playable previews or final WAV/stem exports under the current 50 MB policy.
---

# Sculta Universal SFX MCP

Read `docs/agent-universal-vfx-sfx-mcp.md` and `docs/effects-quality-standard.md`.

Start `python -m studios.sfx.mcp_server` or use the combined zipapp. The MCP tools are `eval`, `inspect`, `tx` and `export`.

## Current export gate

Every generated final audio master and every generated stem must individually be at least **50,000,000 bytes**.

- The recipe schema limits duration to 10 seconds.
- Mono 16-bit PCM needs about 566.90 seconds at 44.1 kHz to reach the floor.
- `eval` validates the recipe and runs synthesis internally, but returns recipe metadata and signal metrics only. It does not write a playable preview file.
- `inspect` returns recipe or existing WAV/OGG telemetry.
- `tx` manages explicit recipe checkpoints.
- `export` is rejected before synthesis for current short-form recipes. Do not lower the floor, append silence, repeat hits or pad files.

## Recipe design

- Schema: `sculta.sfx/1`.
- 1–8 independent named layers.
- Select sine/triangle/square/saw oscillator, linear/exponential frequency sweep, gain, ADSR envelope, white/pink noise and low/high-pass filter.
- `filter.cutoffEnd` is an optional cutoff sweep; choose values below actual Nyquist.
- Saw/square oscillators use polyBLEP edge correction; frequency is capped at 0.45 times sample rate.
- Preserve deterministic seed, sample rate, layer roles and source JSON.

## Evaluation workflow

1. Author transient, body, texture and tail as separate roles only where each has a clear purpose.
2. Call `eval` to validate and receive synthesis metrics.
3. Call `inspect` for duration, peak, clipping and frequency summary.
4. Use `tx` checkpoints for controlled revisions.
5. Deliver the JSON recipe and metrics as **design artifacts**, not as audio.
6. Do not call `export` for a current short-form recipe; no compliant WAV/OGG master or stems can be produced.

The current output model is procedural mono 16-bit PCM; it is not recorded Foley, voice, music or a middleware project. Spatialization, attenuation, concurrency and mixer routing require target-engine work. Human audition requires an actual playable source and cannot be inferred from metrics.
