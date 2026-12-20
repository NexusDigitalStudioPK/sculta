# Bloxbot integration: Sculta Effects Studio

This folder is a Bloxbot-ready panel adapter and MCP tool configuration. The Sculta repository does **not** contain the Bloxbot application source tree, so this integration supplies the embeddable UI component and agent contract to mount in Bloxbot instead of pretending to patch a separate application that is not present here.

## 1. Install Sculta Effects

From the Sculta repository root:

```bash
python -m pip install -e .
```

## 2. Start the built-in artist panel

```bash
# Windows PowerShell
$env:SCULTA_STUDIOS_OUTPUT = "$HOME\\ScultaEffects"
$env:SCULTA_EFFECTS_MAX_PROJECT_BYTES = "4294967296"
$env:SCULTA_EFFECTS_MAX_UPLOAD_BYTES = "2147483648"
$env:SCULTA_EFFECTS_MIN_MEDIA_BYTES = "50000000"
python -m studios.effects_pipeline.server --host 127.0.0.1 --port 8765
```

Open `http://127.0.0.1:8765`. It is a local-first studio; it refuses a LAN/public bind unless `SCULTA_EFFECTS_API_TOKEN` is configured.

## 3. Connect the Bloxbot agent

Merge `mcp-config.json` into Bloxbot's MCP server configuration. If Bloxbot runs in a separate process/container, make sure both processes use the same absolute `SCULTA_STUDIOS_OUTPUT` path and the same repository/package version.

The consolidated MCP exposes project, layer, render-job, result, human-import, review and ZIP64 tools. Read `agent-instructions.md` and load `../../skills/sculta-bloxbot-effects/SKILL.md` into Bloxbot's agent instructions.

## 4. Mount the panel

Copy `ScultaEffectsPanel.tsx` into Bloxbot's frontend and add it as an Asset Tools / Effects tab:

```tsx
import ScultaEffectsPanel from "./ScultaEffectsPanel";

export function EffectsTab() {
  return <ScultaEffectsPanel endpoint="http://127.0.0.1:8765" height="calc(100vh - 120px)" />;
}
```

The iframe is the same UI the user can open separately. Do not create a second Bloxbot-only project database; the local Sculta project folder is the source of truth.

## 5. Agent hand-off contract

The agent must use `create_project → add_layer(VFX) → add_layer(SFX) → render_project → get_job → get_result`. `get_result` returns the VFX and SFX groups together, plus all asset checksums, sizes, URLs, QA, and the synchronized event mixdown. Use `export_project` for large multi-file deliveries.

The actual Bloxbot source repository was not available in this Sculta checkout. This adapter is ready to mount; copying the TSX component and MCP config into that separate frontend is the remaining Bloxbot-app-specific installation step.


## 6. Optional isolated Agent Chrome

For agent-driven web research and browser tasks, install the separate browser extra:

```powershell
py -m pip install -e ".[browser]"
# Only needed when branded Google Chrome is not installed:
py -m playwright install chromium
```

The MCP config above also registers `sculta-agent-chrome`. Its browser process uses a dedicated persistent profile (default `~/.sculta/chrome-agent-profile`) and starts minimized. It uses Playwright browser-protocol input, not Windows mouse/keyboard automation, so it does not take over the user's normal Chrome window or physical pointer. Restore the separate window when a human needs to sign in or solve a CAPTCHA. See [isolated Chrome documentation](../../studios/browser_agent/README.md).


## Mandatory 50 MB final-media rule

Every generated final media file must individually be at least **50,000,000 bytes (50 MB)**. This applies to final VFX atlases/flipbooks, generated audio masters, every generated audio stem, event mixdowns, and supported final video/3D deliverables. Preview-only images/HTML, manifests, reports, scripts, adapters and imported human-created source files are exempt. The rule is enforced in both standalone VFX/SFX generators and the unified Effects Pipeline through `studios.media_policy`; MCP configs set `SCULTA_EFFECTS_MIN_MEDIA_BYTES=50000000` (override only deliberately). An undersized generated file is a failed deliverable. Never append dummy bytes, duplicate content, inflate metadata or otherwise pad files. Increase genuine resolution/detail, frame content, audio duration/quality or model detail, then render again. ZIP/source packages are software distribution artifacts, not media assets, and are not subject to the 50 MB-per-media-file floor. Human visual review, audio audition and target-engine validation remain mandatory.
