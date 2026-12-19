# Sculta Studios

Sculta's agent studios are standalone, dependency-free production tools that complement the Rust geometry kernel. Keep VFX/SFX pipelines outside sculta-core and the compact MCP schema.

| Studio | Generates | Entry point |
|---|---|---|
| 3D Studio | Sculta geometry source, GLB/preview/blueprint when CLI is present, verification manifest | python3 -m studios.three_d.three_d_studio generate --script model.sculta --output-dir output/3d |
| VFX Studio | Effect-specific transparent flipbook PNG, playback manifest, per-frame QA and HTML preview | python3 -m studios.vfx.vfx_studio generate --preset explosion --output-dir output/vfx/explosion |
| SFX Studio | Layered procedural mono PCM WAV, component stems, signal QA and engine metadata | python3 -m studios.sfx.sfx_studio generate --preset impact --output-dir output/sfx/impact |
| Creative Studio | One coordinated event bundle with geometry, VFX, SFX, per-file hashes and review status | python3 -m studios.creative_studio --template heavy-impact --engine roblox --output-dir output/event |
| Template Catalog | Browse, inspect and copy curated gameplay-event briefs | python3 -m studios.template_catalog list |

The current library provides 18 VFX presets, 39 SFX recipes and 14 full-event templates. All Python studios use the standard library only. See docs/agent-vfx-sfx-studios.md and the individual studio READMEs.

These generators create real files, but they remain procedural starting assets. VFX is an offline texture/flipbook renderer, not a live GPU particle simulator. SFX is synthesis, not recorded Foley or music. Engine profiles are integration metadata, not complete native engine projects. The event manifest keeps a manual-review-required status until visual inspection and audio audition are performed.

Use skills/sculta-effects-director/SKILL.md for the cross-studio art-direction workflow; use the dedicated VFX, SFX and Creative Studio skills for specialist tasks.
