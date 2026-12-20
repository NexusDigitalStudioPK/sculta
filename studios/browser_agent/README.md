# Isolated Agent Chrome

This is a separate, persistent, headed Chrome/Chromium process controlled through Playwright's browser protocol. It never attaches to the user's everyday Chrome profile and never injects desktop mouse or keyboard events.

## Install

```powershell
py -m pip install -e ".[browser]"
# If Google Chrome is not installed:
py -m playwright install chromium
```

## Run as an MCP server

```powershell
$env:SCULTA_AGENT_CHROME_PROFILE = "$HOME\.sculta\chrome-agent-profile"
$env:SCULTA_STUDIOS_OUTPUT = "$HOME\ScultaEffects"
python -m studios.browser_agent.mcp_server
```

Or use the `sculta-agent-chrome` console command. Merge `integrations/bloxbot/mcp-config.json` into Bloxbot's MCP configuration.

## Tools

- `browser_start`: launch a separate headed window (minimized by default) and optionally navigate.
- `browser_status`: inspect current tab and persistent profile.
- `browser_navigate`, `browser_inspect`, `browser_click`, `browser_fill`, `browser_press`.
- `browser_screenshot`: save a screenshot under `SCULTA_STUDIOS_OUTPUT`.
- `browser_close`: close the browser process but preserve its profile.

The first launch may briefly create a window before the OS minimizes it. The agent then operates through Playwright without moving the physical pointer. Restore the separate window if a human needs to complete a login, CAPTCHA or consent prompt. Profile data is isolated from normal Chrome. Do not store credentials in agent prompts or source files.

The MCP server is a separate process from `sculta-effects-mcp`; this keeps browser lifecycle and permissions independent. Install the optional `browser` extra and register both servers.
