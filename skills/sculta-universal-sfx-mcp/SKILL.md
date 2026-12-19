---
name: sculta-universal-sfx-mcp
description: Author engine-neutral multi-layer game-audio recipes using Sculta's headless SFX MCP, band-limited oscillators, ADSR, frequency sweeps, per-layer WAV stems and objective signal QA.
---

# Sculta Universal SFX MCP

Read docs/agent-universal-vfx-sfx-mcp.md and docs/effects-quality-standard.md.

Connect python -m studios.sfx.mcp_server or use the combined zipapp. Use eval, inspect, tx and export. Keep sound.json as the portable source of truth.

## Recipe design

- Schema: sculta.sfx/1.
- 1–8 independent named layers.
- Select sine/triangle/square/saw oscillator, linear/exponential frequency sweep, gain, ADSR envelope, white/pink noise and low/high-pass filter.
- filter.cutoffEnd is an optional cutoff sweep; choose values below actual Nyquist.
- Saw/square oscillators use polyBLEP edge correction and frequency is capped at 0.45 times sample rate.
- Export the mix and request stems to preserve independent layer WAVs.
- Use deterministic seed and documented sample rate/master level.

## Audio review

Check peak/RMS/limiter engagement, DC offset, zero-crossing rate, silence and band-energy telemetry. A clean numeric report only says the waveform met objective checks. Listen to every important stem and the master at matched levels, both solo and against the intended game mix. If listening did not occur, state that review gate remains open.

The output is mono 16-bit PCM procedural sound, not recorded Foley, voice, music or a complete middleware project. Spatialization, attenuation, concurrency and mixer routing must be set in the actual engine.
