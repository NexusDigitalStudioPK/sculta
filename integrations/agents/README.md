# Any-agent integration

`mcp-config.json` connects any MCP-capable agent to the same Sculta Effects project system. Agent-specific skills are under `skills/sculta-effects-pipeline`; they follow create → author → render → inspect actual media → critique → patch → rerender → compare → human approval. The unified Effects MCP exposes native image preview blocks and immutable visual comparison sheets to vision-capable agents.

Run the human UI alongside MCP when artists need manual editing:

```bash
python -m studios.effects_pipeline.server --host 127.0.0.1 --port 8765
```

Use one shared `SCULTA_STUDIOS_OUTPUT` folder for the agent and UI processes.


## Isolated background Chrome

Install `python -m pip install -e ".[browser]"` and, if needed, `python -m playwright install chromium`. The adjacent `mcp-config.json` also registers `sculta-agent-chrome`. It launches a separate persistent Chrome/Chromium profile, minimized by default, and drives it through Playwright rather than the user's physical mouse or normal Chrome session. See `../../studios/browser_agent/README.md`.


## Mandatory 50 MB final-media rule

Every generated final media file must individually be at least **50,000,000 bytes (50 MB)**. This applies to final VFX atlases/flipbooks, generated audio masters, every generated audio stem, event mixdowns, and supported final video/3D deliverables. Preview-only images/HTML, manifests, reports, scripts, adapters and imported human-created source files are exempt. The rule is enforced in both standalone VFX/SFX generators and the unified Effects Pipeline through `studios.media_policy`; MCP configs set `SCULTA_EFFECTS_MIN_MEDIA_BYTES=50000000` (override only deliberately). An undersized generated file is a failed deliverable. Never append dummy bytes, duplicate content, inflate metadata or otherwise pad files. Increase genuine resolution/detail, frame content, audio duration/quality or model detail, then render again. ZIP/source packages are software distribution artifacts, not media assets, and are not subject to the 50 MB-per-media-file floor. Human visual review, audio audition and target-engine validation remain mandatory.


### Important SFX compatibility limit under the 50 MB rule

Uncompressed mono 16-bit WAV requires about **566.90 seconds at 44.1 kHz** or **520.84 seconds at 48 kHz** to reach 50,000,000 bytes. The current short-form preset renderer is capped at 20 seconds and the universal recipe exporter at 10 seconds. They therefore cannot currently produce a compliant final SFX master/stem under this rule; export is rejected before writing undersized audio. Do not lower the floor, append silence, loop duplicate hits or pad files. A long-form, genuinely sustained audio renderer is required before final SFX delivery can be supported. Recipe evaluation/preview remains available, but it is not a final deliverable.
