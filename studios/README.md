# Sculta Studios

Sculta's agent studios are standalone, dependency-free production tools that complement the Rust geometry kernel.

| Studio | Generates | Entry point |
|---|---|---|
| VFX Studio | Transparent animated flipbook PNGs, reusable effect manifests, optional engine config scaffolds | `python3 -m studios.vfx.vfx_studio generate --preset explosion --output-dir output/vfx/explosion` |
| SFX Studio | Procedural mono PCM WAV sound effects and metadata sidecars | `python3 -m studios.sfx.sfx_studio generate --preset impact --output-dir output/sfx/impact` |

Both studios use Python's standard library only. Outputs are real files, not text-only prompts. See [the agent runbook](../docs/agent-vfx-sfx-studios.md) and the individual studio READMEs.

These generators are deterministic for a given preset, settings, and seed. They are practical procedural starting points that agents can iterate on; they do not replace a full DCC particle simulator, sound-design workstation, or engine runtime.
