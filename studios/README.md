# Sculta Studios

Sculta's agent studios are standalone, dependency-free production tools that complement the Rust geometry kernel.

| Studio | Generates | Entry point |
|---|---|---|
| 3D Studio | Strict Sculta geometry, GLB source asset, PNG preview, SVG blueprint and verification manifest | `python3 -m studios.three_d.three_d_studio generate --script model.sculta --output-dir output/3d` |
| VFX Studio | Transparent animated flipbook PNGs, reusable effect manifests, optional engine config scaffolds | `python3 -m studios.vfx.vfx_studio generate --preset explosion --output-dir output/vfx/explosion` |
| SFX Studio | Pitch-adjustable procedural mono PCM WAV sound effects and metadata sidecars | `python3 -m studios.sfx.sfx_studio generate --preset impact --output-dir output/sfx/impact` |
| Creative Studio | One coordinated event bundle: Sculta 3D source/exports + layered VFX + layered SFX + SHA-256 manifest | `python3 -m studios.creative_studio --brief event.json --output-dir output/event` |

Both studios use Python's standard library only. Outputs are real files, not text-only prompts. See [the agent runbook](../docs/agent-vfx-sfx-studios.md) and the individual studio READMEs.

These generators are deterministic for a given preset, settings, and seed. They are practical procedural starting points that agents can iterate on; they do not replace a full DCC particle simulator, sound-design workstation, or engine runtime.

See the [unified Creative Studio Agent Skill](../skills/sculta-creative-studio/SKILL.md) for the complete 3D + VFX + SFX workflow.
