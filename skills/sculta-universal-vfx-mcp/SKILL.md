---
name: sculta-universal-vfx-mcp
description: Author engine-neutral particle/VFX recipes through Sculta's headless VFX MCP. Use when the user asks for portable JSON recipes, particle budgets or atlas export; use vfx-studio for broader visual art direction and review.
---

# Sculta Universal VFX MCP

Read docs/agent-universal-vfx-sfx-mcp.md and docs/effects-quality-standard.md.

Connect python -m studios.vfx.mcp_server or build the combined zipapp. Use eval, inspect, tx and export as an explicit transaction sequence; do not use the preset CLI as a substitute for an engine-neutral source recipe. The universal recipe renderer has a 16-megapixel safety budget and the encoded PNG must still pass the 50,000,000-byte final-media gate. Pixel count is not a size guarantee. If validation fails, the rejected PNG is removed; do not try to recover or rename an undersized file.

## Recipe requirements

- Schema: sculta.vfx/1.
- Define duration/FPS/frame count/resolution/grid.
- Define emitter count/rate, shape, lifetime, position, radius, velocity range, acceleration and drag.
- Define alpha/additive blend, normalized size curve and RGBA color curve.
- Choose particleShape: soft_disc, streak, diamond, ring or shard; use stretch only for directional elongation.
- Preserve event ID, deterministic seed and exact source recipe.

Use streak for fast directional projectiles/air, shard for angular debris, ring for shock/rune edges, diamond for stylized glints and soft_disc for soft motes/smoke-like sprites. A recipe still needs a deliberate shape/palette/timing composition; changing the shape name alone does not create a good effect.

## Review/export

inspect and the manifest provide coverage, frame-delta and edge warnings. Use the review MCP inspect_texture on exported atlases. Inspect thumbnail read, timing, clipping, alpha edges and material. The renderer is deterministic CPU sprite/flipbook output, not a physical fluid simulator or GPU particle system.

Adapter files are starter mappings only. Import and validate actual material, playback, scale and performance in Roblox, Unity, Unreal, Godot or Three.js before claiming integration. A recipe evaluation or JSON manifest is not a final atlas receipt.


## Mandatory 50 MB final-media rule

Every generated final media file must individually be at least **50,000,000 bytes (50 MB)**. This applies to final VFX atlases/flipbooks, generated audio masters, every generated audio stem, event mixdowns, and supported final video/3D deliverables. Preview-only images/HTML, manifests, reports, scripts, adapters and imported human-created source files are exempt. The rule is enforced in both standalone VFX/SFX generators and the unified Effects Pipeline through `studios.media_policy`; MCP configs set `SCULTA_EFFECTS_MIN_MEDIA_BYTES=50000000`. An undersized generated file is a failed deliverable. Never append dummy bytes, duplicate content, inflate metadata or otherwise pad files. Increase genuine resolution/detail, frame content, audio duration/quality or model detail, then render again. ZIP/source packages are software distribution artifacts, not media assets, and are not subject to the 50 MB-per-media-file floor. Human visual review, audio audition and target-engine validation remain mandatory.
