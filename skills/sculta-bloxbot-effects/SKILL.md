---
name: sculta-bloxbot-effects
description: Connect Bloxbot to Sculta's shared Effects MCP and artist panel. Use when configuring Bloxbot's effects tab, MCP settings or shared project handoff; delegate actual VFX/SFX production steps to sculta-effects-pipeline.
---

# Bloxbot + Sculta Effects

This is the Bloxbot integration adapter, not a second copy of the full effects-production workflow.

## Setup

1. Read `integrations/bloxbot/README.md` and `integrations/bloxbot/agent-instructions.md`.
2. Configure the Bloxbot MCP connection from `integrations/bloxbot/mcp-config.json`; preserve the explicit `SCULTA_EFFECTS_MIN_MEDIA_BYTES=50000000` setting.
3. Mount `integrations/bloxbot/ScultaEffectsPanel.tsx` in the Asset Tools / Effects tab, or open the local panel at the documented address.
4. Confirm Bloxbot and the human artist UI point to the same Sculta Effects service and persistent project store.
5. For every actual generation task, follow `skills/sculta-effects-pipeline/SKILL.md` exactly. Do not duplicate or weaken its render, poll, result, inspect, compare and approval gates.

## Integration boundary

- The repository provides the MCP config, mountable panel adapter and agent instructions; it does not contain Bloxbot's full application source.
- A panel adapter is not proof that the external app has mounted it successfully.
- Human-created source imports remain distinct from generated outputs.
- Report MCP connection, panel mounting, render completion, visual inspection, human audio audition and target-engine validation as separate statuses.

## Media policy

Every generated final media file must individually be at least **50,000,000 bytes**. Preview-only files, manifests/reports and imported human-created sources are exempt. Never pad or duplicate content. The shared pipeline currently rejects short-form SFX final exports that cannot meet the floor; consult the pipeline skill for the exact limitation and never claim a compliant final SFX file was produced when it was not.
