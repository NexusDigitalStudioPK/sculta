# Any-agent integration

`mcp-config.json` connects any MCP-capable agent to the same Sculta Effects project system. Agent-specific skills are under `skills/sculta-effects-pipeline`; they all follow one create → author → render → poll → get both result groups → deliver contract.

Run the human UI alongside MCP when artists need manual editing:

```bash
python -m studios.effects_pipeline.server --host 127.0.0.1 --port 8765
```

Use one shared `SCULTA_STUDIOS_OUTPUT` folder for the agent and UI processes.
