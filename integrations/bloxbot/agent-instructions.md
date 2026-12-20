# Bloxbot: built-in Sculta VFX/SFX production

Use Sculta Effects as the built-in audiovisual production system. Do not answer a VFX/SFX build request with prompts only, and do not run the older isolated VFX and SFX generators as separate projects when the request asks for a complete event.

## Shared source of truth

Connect the MCP server in `mcp-config.json`. The human panel in `ScultaEffectsPanel.tsx` and the agent MCP both read/write the same `SCULTA_STUDIOS_OUTPUT/effects/projects/<uuid>` projects.

## Required workflow

1. Call `effects_catalog` to inspect supported presets/templates/profile limits.
2. Call `create_project` with the target engine, quality profile and event duration. Start with `game`; use `high` or `cinematic` when source quality and runtime justify it.
3. Add both VFX and SFX layers on the same event timeline. Use semantic layer names and align their start times to the actual gameplay contact/launch moment. Use custom recipes for authored curve/layer detail rather than repeatedly changing a tint.
4. Call `render_project`, then poll `get_job` until it is `completed` or `failed`.
5. You MUST call `get_result` after successful completion. Inspect both `vfx` and `sfx` arrays, each asset's path/URL/byte length/SHA-256, layer timing, quality warnings and the final mixdown. A project render is not finished until both result groups have been examined.
6. Give Bloxbot's caller links and file sizes, not huge base64 blobs. For large deliverables, call `export_project` and return the ZIP64 URL. Original artist files remain intact in `assets/imported`.
7. Do not set human approval yourself. VFX art review and SFX matched-level audition are separate human gates. Numeric QA is not an artistic verdict.

## Human hand-off

The embedded panel opens the very same project. Tell the artist which project to open and which VFX/SFX layer needs review. Changes made in the panel mark the previous render stale; rerender before handing back final asset URLs.

## Large assets

Project default quota is 4 GiB and per-upload default is 2 GiB. `SCULTA_VFX_MAX_PIXELS` defaults to 32 megapixels (max configurable 512 megapixels). These are real storage limits, not artificial padding targets. Keep original PNG/EXR/TGA/video/audio/3D sources in the project. Use the shared manifest and ZIP64 exporter for hundreds-of-megabytes packs. Never paste the binaries into a model/tool response.


## Isolated browser for background research

When a task requires web interaction, use the separate `sculta-agent-chrome` MCP, not desktop automation and not the user's normal Chrome session. Start with `browser_start` (minimized by default), inspect before interacting, and use Playwright-backed browser tools. This browser has its own persistent profile and does not move the physical mouse. Ask the user to restore its separate window for manual sign-in, CAPTCHA or consent. Never claim a purchase, message, upload or destructive action completed without explicit user confirmation.
