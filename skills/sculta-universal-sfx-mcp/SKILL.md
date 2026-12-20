---
name: sculta-universal-sfx-mcp
description: Author engine-neutral layered SFX recipes through Sculta's headless SFX MCP. Use when the user asks for reusable recipe JSON, stems or signal telemetry; use sfx-studio for broader sound design and human audition.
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


## Mandatory 50 MB final-media rule

Every generated final media file must individually be at least **50,000,000 bytes (50 MB)**. This applies to final VFX atlases/flipbooks, generated audio masters, every generated audio stem, event mixdowns, and supported final video/3D deliverables. Preview-only images/HTML, manifests, reports, scripts, adapters and imported human-created source files are exempt. The rule is enforced in both standalone VFX/SFX generators and the unified Effects Pipeline through `studios.media_policy`; MCP configs set `SCULTA_EFFECTS_MIN_MEDIA_BYTES=50000000`. An undersized generated file is a failed deliverable. Never append dummy bytes, duplicate content, inflate metadata or otherwise pad files. Increase genuine resolution/detail, frame content, audio duration/quality or model detail, then render again. ZIP/source packages are software distribution artifacts, not media assets, and are not subject to the 50 MB-per-media-file floor. Human visual review, audio audition and target-engine validation remain mandatory.
