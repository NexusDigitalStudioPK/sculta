---
name: sculta-bloxbot-effects
description: Connect Bloxbot to Sculta's shared Effects MCP and artist panel. Use when configuring Bloxbot's effects tab, MCP settings or shared project handoff; delegate actual VFX/SFX production steps to sculta-effects-pipeline.
---

# Bloxbot + Sculta Effects

Read `integrations/bloxbot/agent-instructions.md` and follow `skills/sculta-effects-pipeline/SKILL.md`. Bloxbot must use the unified Effects MCP for a complete audiovisual event; do not return only text prompts or create disconnected VFX/SFX projects.

Always execute: `effects_catalog` → `create_project` → VFX `add_layer` → SFX `add_layer` → `render_project` → `get_job` until terminal → **`get_result`**. Inspect both `vfx[]` and `sfx[]` result groups, their asset receipts, sizes, hashes, timing, warnings and the shared mixdown. Use `export_project` ZIP64 for large packages.

Mount `integrations/bloxbot/ScultaEffectsPanel.tsx` as an Asset Tools / Effects tab, or open the same browser panel at `http://127.0.0.1:8765`. Human artists can import their own recordings, textures, project files and 3D sources; these become layers in the same project Bloxbot edits.

Bloxbot must never fake a missing result group, mark human review itself or confuse automated QA with target-engine approval. Report render status, visual review, audio audition and engine integration separately.


## Mandatory 50 MB final-media rule

Every generated final media file must individually be at least **50,000,000 bytes (50 MB)**. This applies to final VFX atlases/flipbooks, generated audio masters, every generated audio stem, event mixdowns, and supported final video/3D deliverables. Preview-only images/HTML, manifests, reports, scripts, adapters and imported human-created source files are exempt. The rule is enforced in both standalone VFX/SFX generators and the unified Effects Pipeline through `studios.media_policy`; MCP configs set `SCULTA_EFFECTS_MIN_MEDIA_BYTES=50000000`. An undersized generated file is a failed deliverable. Never append dummy bytes, duplicate content, inflate metadata or otherwise pad files. Increase genuine resolution/detail, frame content, audio duration/quality or model detail, then render again. ZIP/source packages are software distribution artifacts, not media assets, and are not subject to the 50 MB-per-media-file floor. Human visual review, audio audition and target-engine validation remain mandatory.


### Important SFX compatibility limit under the 50 MB rule

Uncompressed mono 16-bit WAV requires about **566.90 seconds at 44.1 kHz** or **520.84 seconds at 48 kHz** to reach 50,000,000 bytes. The current short-form preset renderer is capped at 20 seconds and the universal recipe exporter at 10 seconds. They therefore cannot currently produce a compliant final SFX master/stem under this rule; export is rejected before writing undersized audio. Do not lower the floor, append silence, loop duplicate hits or pad files. A long-form, genuinely sustained audio renderer is required before final SFX delivery can be supported. Recipe evaluation/preview remains available, but it is not a final deliverable.
