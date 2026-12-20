# Sculta Effects Pipeline

One persistent VFX/SFX project workspace for human artists, Bloxbot and any MCP-capable agent. The browser editor and unified MCP share the same project documents, timeline layers, file library, render jobs, result manifest and ZIP64 export.

## Run the human studio

    python -m studios.effects_pipeline.server --host 127.0.0.1 --port 8765

Open http://127.0.0.1:8765.

## Run the unified MCP

    python -m studios.effects_pipeline.mcp_server

Or install the package and use `sculta-effects-mcp` / `sculta-effects-studio` commands. One MCP includes project, layer, render, poll, get-both-results, automated inspection, visual iteration comparison, human-review recording and ZIP64-export tools.

## Portable zipapp

    python scripts/build_universal_studios_zipapp.py
    python dist/sculta-studios.pyz studio --port 8765
    python dist/sculta-studios.pyz effects

Also available: `vfx` and `sfx` MCP servers from the same bundle.

## Large-file configuration

- `SCULTA_STUDIOS_OUTPUT`: shared disk root.
- `SCULTA_EFFECTS_MAX_PROJECT_BYTES`: default 4 GiB.
- `SCULTA_EFFECTS_MAX_UPLOAD_BYTES`: default 2 GiB.
- `SCULTA_EFFECTS_ALLOWED_IMPORT_ROOTS`: extra local source paths agents may import.
- `SCULTA_VFX_MAX_PIXELS`: per-atlas megapixel budget (default 32, maximum 512).
- `SCULTA_EFFECTS_API_TOKEN`: bearer token for non-loopback server deployment.

Media is streamed to disk, SHA-256 hashed and returned as URLs/receipts; binary payloads are not embedded in model messages. ZIP64 export contains the project source, imported originals, rendered media, stems, mixdown, manifests and reviews.

Read [pipeline architecture](../../docs/effects-pipeline-architecture.md), the [agent production skill](../../skills/sculta-effects-pipeline/SKILL.md), the [human artist skill](../../skills/sculta-effects-human-studio/SKILL.md) and Bloxbot integration docs.

For the isolated agent browser (optional Playwright dependency):

    python -m pip install -e ".[browser]"
    python -m playwright install chromium   # only if Chrome is not installed
    python -m studios.browser_agent.mcp_server

The portable zipapp also exposes `python dist/sculta-studios.pyz browser`; install the `browser` extra alongside it. See [Agent Chrome](../browser_agent/README.md).

## Closed-loop media review

1. Render the project and poll `get_job` until it is `completed`.
2. Call `get_result` to obtain the exact asset receipts and URLs.
3. Call `inspect_result` to run the Review Studio's deterministic PNG and WAV inspections. It verifies each asset against its render SHA-256 receipt and saves a JSON report under the project's `reviews/` folder.
4. Inspect the returned visual preview URLs and audition the returned audio assets. Automated telemetry is not artistic judgement.
5. Patch the relevant recipe/layer with `update_layer`, render again, and inspect the new result. Each report is immutable and tied to the render's asset hashes.
6. Only a human reviewer may call `record_review` to mark both visual and audio review approved. The automated inspection tool always preserves `humanApproval: false`.

If a custom `SCULTA_STUDIOS_OUTPUT` directory is outside the current Sculta workspace, Review Studio's path boundary prevents inspection; the tool records a warning rather than weakening path isolation. Keep the output directory under the workspace root for the integrated review loop.
