---
name: sculta-universal-vfx-mcp
description: Author engine-neutral VFX JSON recipes with Sculta's headless VFX MCP, validate particle budgets and curves, render distinct particle shapes and export portable atlases/adapters.
---

# Sculta Universal VFX MCP

Read docs/agent-universal-vfx-sfx-mcp.md and docs/effects-quality-standard.md.

Connect python -m studios.vfx.mcp_server or build the combined zipapp. Use eval, inspect, tx and export as an explicit transaction sequence; do not use the preset CLI as a substitute for an engine-neutral source recipe.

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

Adapter files are starter mappings only. Import and validate actual material, playback, scale and performance in Roblox, Unity, Unreal, Godot or Three.js before claiming integration.
