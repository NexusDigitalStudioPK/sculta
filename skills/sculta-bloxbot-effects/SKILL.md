---
name: sculta-bloxbot-effects
description: Bloxbot-specific workflow for built-in VFX/SFX creation through Sculta's shared Effects MCP and embedded human artist studio.
---

# Bloxbot + Sculta Effects

Read `integrations/bloxbot/agent-instructions.md` and follow `skills/sculta-effects-pipeline/SKILL.md`. Bloxbot must use the unified Effects MCP for a complete audiovisual event; do not return only text prompts or create disconnected VFX/SFX projects.

Always execute: `effects_catalog` → `create_project` → VFX `add_layer` → SFX `add_layer` → `render_project` → `get_job` until terminal → **`get_result`**. Inspect both `vfx[]` and `sfx[]` result groups, their asset receipts, sizes, hashes, timing, warnings and the shared mixdown. Use `export_project` ZIP64 for large packages.

Mount `integrations/bloxbot/ScultaEffectsPanel.tsx` as an Asset Tools / Effects tab, or open the same browser panel at `http://127.0.0.1:8765`. Human artists can import their own recordings, textures, project files and 3D sources; these become layers in the same project Bloxbot edits.

Bloxbot must never fake a missing result group, mark human review itself or confuse automated QA with target-engine approval. Report render status, visual review, audio audition and engine integration separately.
