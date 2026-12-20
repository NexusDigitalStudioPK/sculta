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


## Mandatory 50 MB final-media rule

Every generated final media file must individually be at least **50,000,000 bytes (50 MB)**. This applies to final VFX atlases/flipbooks, generated audio masters, every generated audio stem, event mixdowns, and supported final video/3D deliverables. Preview-only images/HTML, manifests, reports, scripts, adapters and imported human-created source files are exempt. The rule is enforced in both standalone VFX/SFX generators and the unified Effects Pipeline through `studios.media_policy`; MCP configs set `SCULTA_EFFECTS_MIN_MEDIA_BYTES=50000000` (override only deliberately). An undersized generated file is a failed deliverable. Never append dummy bytes, duplicate content, inflate metadata or otherwise pad files. Increase genuine resolution/detail, frame content, audio duration/quality or model detail, then render again. ZIP/source packages are software distribution artifacts, not media assets, and are not subject to the 50 MB-per-media-file floor. Human visual review, audio audition and target-engine validation remain mandatory.


### Important SFX compatibility limit under the 50 MB rule

Uncompressed mono 16-bit WAV requires about **566.90 seconds at 44.1 kHz** or **520.84 seconds at 48 kHz** to reach 50,000,000 bytes. The current short-form preset renderer is capped at 20 seconds and the universal recipe exporter at 10 seconds. They therefore cannot currently produce a compliant final SFX master/stem under this rule; export is rejected before writing undersized audio. Do not lower the floor, append silence, loop duplicate hits or pad files. A long-form, genuinely sustained audio renderer is required before final SFX delivery can be supported. Recipe evaluation/preview remains available, but it is not a final deliverable.
