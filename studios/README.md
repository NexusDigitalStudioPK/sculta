# Sculta Studios

Sculta's agent studios are standalone production tools that complement the Rust geometry kernel. Keep VFX/SFX pipelines outside sculta-core and the compact geometry MCP schema.

| Studio | Generates | Entry point |
|---|---|---|
| 3D Studio | Geometry source, GLB/preview/blueprint when CLI is present, verification manifest | python3 -m studios.three_d.three_d_studio generate --script model.sculta --output-dir output/3d |
| VFX Studio | Effect-specific transparent flipbook PNG, playback manifest, per-frame QA and HTML preview | python3 -m studios.vfx.vfx_studio generate --preset explosion --output-dir output/vfx/explosion |
| SFX Studio | Layered procedural mono PCM WAV, component stems, signal QA and engine metadata | python3 -m studios.sfx.sfx_studio generate --preset impact --output-dir output/sfx/impact |
| **Effects Pipeline** | Human browser editor, persistent shared VFX/SFX projects, streamed large imports, unified timeline, result manifest, event WAV mixdown and ZIP64 delivery | `python3 -m studios.effects_pipeline.server` / `python3 -m studios.effects_pipeline.mcp_server` |
| Creative Studio | Coordinated event bundle with geometry, VFX, SFX, per-file hashes and review status | python3 -m studios.creative_studio --template charged-heavy-slam --engine roblox --output-dir output/event |
| Template Catalog | Browse, inspect and copy curated gameplay-event briefs | python3 -m studios.template_catalog list |
| Universal VFX MCP | Engine-neutral particle recipe compiler, atlas/manifest export and optional adapters | python3 -m studios.vfx.mcp_server |
| Universal SFX MCP | Engine-neutral layered synthesis, WAV/stem export and optional OGG | python3 -m studios.sfx.mcp_server |
| VFX/SFX Review MCP | PNG inspection, audio telemetry/A-B, proxy render and visual comparison | python3 -m studios.review.mcp_server |

The current library provides 18 effect-specific VFX presets, 39 SFX recipes and 34 full-event templates. The shared Effects Pipeline is the default human + agent production surface; the original standalone preset renderers remain available as low-level building blocks. All Python studios use the standard library only. See docs/agent-vfx-sfx-studios.md and docs/effects-quality-standard.md.

These are procedural starting assets. VFX is an offline CPU texture/flipbook renderer, not a live GPU particle simulator. SFX is synthesis, not recorded Foley or music. Engine profiles are integration metadata, not complete native engine projects. The event manifest retains manual-review-required status until visual inspection and audio audition are performed.

Use skills/sculta-effects-director/SKILL.md for cross-studio art direction; the dedicated VFX, SFX, Creative, Review and Template Forge skills define specialist workflows.
