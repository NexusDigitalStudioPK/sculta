---
name: sculta-agent-chrome
description: Run isolated, persistent browser research or web automation for Sculta workflows. Use when a task requires a dedicated agent browser session; do not use for ordinary web research that needs no browser interaction or to control the user's everyday Chrome.
---

# Sculta Agent Chrome

Use the `sculta-agent-chrome` MCP server for browser tasks requiring page navigation, inspection, clicking, filling forms or screenshots.

## Workflow

1. Call `browser_start` with `minimized=true` (default). Use `url` only for an HTTP(S) page.
2. Call `browser_status` and `browser_inspect` before interacting.
3. Use `browser_navigate`, `browser_click`, `browser_fill` and `browser_press` as needed.
4. Capture screenshots with `browser_screenshot`; outputs must stay under `SCULTA_STUDIOS_OUTPUT`.
5. Call `browser_close` when the task is complete if the browser should not remain open. The profile persists.

## Isolation

This is a separate headed Chrome/Chromium process with a dedicated profile at `SCULTA_AGENT_CHROME_PROFILE` (default `~/.sculta/chrome-agent-profile`). It does not connect to the user's normal Chrome profile, does not inject OS-level mouse/keyboard events and does not move the physical pointer. The window starts minimized by default; the user may restore it for manual authentication, CAPTCHA or consent.

## Safety

- Do not access saved passwords, unrelated profile files or browser secrets.
- Do not submit purchases, send messages, publish content, delete data or perform other consequential actions without explicit user confirmation.
- Never claim an action succeeded unless the browser result confirms it.
- Respect website access controls and rate limits.
