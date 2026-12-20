# Any-agent integration

`mcp-config.json` connects any MCP-capable agent to the same Sculta Effects project system. Agent-specific skills are under `skills/sculta-effects-pipeline`; they follow create → author → render → inspect actual media → critique → patch → rerender → compare → human approval. The unified Effects MCP exposes native image preview blocks and immutable visual comparison sheets to vision-capable agents.

Run the human UI alongside MCP when artists need manual editing:

```bash
python -m studios.effects_pipeline.server --host 127.0.0.1 --port 8765
```

Use one shared `SCULTA_STUDIOS_OUTPUT` folder for the agent and UI processes.


## Isolated background Chrome

Install `python -m pip install -e ".[browser]"` and, if needed, `python -m playwright install chromium`. The adjacent `mcp-config.json` also registers `sculta-agent-chrome`. It launches a separate persistent Chrome/Chromium profile, minimized by default, and drives it through Playwright rather than the user's physical mouse or normal Chrome session. See `../../studios/browser_agent/README.md`.
