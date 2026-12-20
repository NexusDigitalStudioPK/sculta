# Universal VFX and SFX MCP Studios

Sculta exposes two dependency-free, headless stdio MCP servers for engine-neutral effect recipes. They complement the effect-specific preset CLI and remain outside the Rust geometry kernel.

## Install and connect

Requires Python 3.10+. From the repository root:

    python -m pip install .

MCP config:

    {
      "mcpServers": {
        "sculta-vfx": { "command": "sculta-vfx-mcp" },
        "sculta-sfx": { "command": "sculta-sfx-mcp" }
      }
    }

A combined zipapp is available:

    python scripts/build_universal_studios_zipapp.py
    python dist/sculta-studios.pyz vfx
    python dist/sculta-studios.pyz sfx

The zipapp is a Python archive, not a native executable. Set SCULTA_STUDIOS_OUTPUT to a writable root (default ./sculta-output). Server paths are confined to this directory.

## Architecture and tool contract

Both servers expose eval, inspect, tx and export. Explicit project_id/checkpoint_id handles make transactions independent of hidden client state.

| Tool | VFX | SFX |
|---|---|---|
| eval | Validate/simulate recipe; return project_id, seed and frame QA | Validate/synthesize recipe; return project_id and audio diagnostics |
| inspect | Recipe quality, PNG dimensions/alpha metadata | Recipe or WAV/OGG signal metrics |
| tx | checkpoint, rollback, commit, reset | checkpoint, rollback, commit, reset |
| export | Flipbook, JSON, four-view preview, optional adapter | Mix WAV, JSON, optional OGG and per-layer stems |

Source of truth: effect.json for VFX, sound.json for SFX.

## Universal VFX recipe

Schema: sculta.vfx/1. Defines duration/FPS/frame count/resolution/grid; emitter rate, burst, lifetime, shape, position, spawn radius, velocity range, acceleration and drag; plus blend mode and normalized size/RGBA curves.

The appearance particleShape can be soft_disc, streak, diamond, ring or shard. Stretch controls directional elongation. Use a coherent motion direction and distinct material shape. The renderer is a deterministic CPU sprite/flipbook renderer; it does not implement fluid dynamics, collision physics or GPU particles.

Exports include straight-alpha RGBA flipbook PNG, four-view preview, effect.json and optional starter adapters for Roblox, Godot, Unity, Unreal and Three.js. These adapters map only a subset of the recipe and do not create native project assets.

Example recipe: ../examples/universal-studios/vfx/energy-burst.json.

## Universal SFX recipe

Schema: sculta.sfx/1. Each of 1–8 layers can define sine/triangle/square/saw oscillator, linear/exponential pitch sweep, gain, ADSR envelope, white/pink noise and low/high-pass filter. Optional cutoffEnd animates filter cutoff over the event.

Saw/square use polyBLEP edge correction; frequency is capped at 0.45 times sample rate. The renderer applies a safety limiter and reports peak/RMS, DC offset, zero-crossing rate, silence ratio, band-energy distribution and limiter/pre-limiter values.

Default exports include mono signed 16-bit PCM WAV and sound.json. Add the stems export format to write one true WAV per named recipe layer. Optional OGG Vorbis requires FFmpeg with libvorbis.

These are procedural game sounds, not recorded Foley, voices or music. Numeric telemetry is not subjective listening approval.

Example recipe: ../examples/universal-studios/sfx/heavy-impact.json.

## Mandatory review

Use docs/effects-quality-standard.md and the sculta-vfx-sfx-review skill. Inspect every VFX preview/atlas with the review MCP inspect_texture, review temporal/edge QA, inspect SFX telemetry and audition master/stems at matched level. An automated pass does not certify art or sound. Profiles/adapters are integration guidance; verify actual material, playback, attenuation, concurrency and performance in the target engine.


## Mandatory 50 MB final-media rule

Every generated final media file must individually be at least **50,000,000 bytes (50 MB)**. This applies to final VFX atlases/flipbooks, generated audio masters, every generated audio stem, event mixdowns, and supported final video/3D deliverables. Preview-only images/HTML, manifests, reports, scripts, adapters and imported human-created source files are exempt. The rule is enforced in both standalone VFX/SFX generators and the unified Effects Pipeline through `studios.media_policy`; MCP configs set `SCULTA_EFFECTS_MIN_MEDIA_BYTES=50000000` (override only deliberately). An undersized generated file is a failed deliverable. Never append dummy bytes, duplicate content, inflate metadata or otherwise pad files. Increase genuine resolution/detail, frame content, audio duration/quality or model detail, then render again. ZIP/source packages are software distribution artifacts, not media assets, and are not subject to the 50 MB-per-media-file floor. Human visual review, audio audition and target-engine validation remain mandatory.


### Important SFX compatibility limit under the 50 MB rule

Uncompressed mono 16-bit WAV requires about **566.90 seconds at 44.1 kHz** or **520.84 seconds at 48 kHz** to reach 50,000,000 bytes. The current short-form preset renderer is capped at 20 seconds and the universal recipe exporter at 10 seconds. They therefore cannot currently produce a compliant final SFX master/stem under this rule; export is rejected before writing undersized audio. Do not lower the floor, append silence, loop duplicate hits or pad files. A long-form, genuinely sustained audio renderer is required before final SFX delivery can be supported. Recipe evaluation/preview remains available, but it is not a final deliverable.
