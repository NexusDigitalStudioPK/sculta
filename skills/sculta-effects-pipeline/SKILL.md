---
name: sculta-effects-pipeline
description: Operate Sculta's shared persistent VFX/SFX project through its MCP tools: create projects, add/edit layers, render, poll jobs, inspect results and export. Use for agent-side audiovisual production; use effects-human-studio for manual UI work and bloxbot-effects only for Bloxbot setup.
---

# Sculta Effects Pipeline

Use the unified `sculta-effects` MCP for persistent agent-side VFX projects. The browser artist UI and agents share the same project files, source assets, timeline, jobs and result manifest.

## Read first

- `docs/effects-pipeline-architecture.md`
- `docs/effects-quality-standard.md`
- `skills/sculta-vfx-studio/SKILL.md`
- `skills/sculta-sfx-studio/SKILL.md`
- `skills/sculta-vfx-sfx-review/SKILL.md`
- Read `integrations/bloxbot/agent-instructions.md` only when operating through Bloxbot.
- Read `skills/sculta-agent-chrome/SKILL.md` only when a separate browser session is actually needed.

## Mandatory capability preflight

Do this before creating a project or writing files:

1. Identify whether the request needs generated VFX, generated SFX, imported human audio, or a mix.
2. **Generated SFX is currently blocked.** The preset renderer caps at 20 seconds and the universal recipe exporter at 10 seconds. At 44.1 kHz mono 16-bit PCM, 50,000,000 bytes requires about 566.90 seconds. Both renderers reject before writing a final file. The universal SFX `eval` tool returns recipe/signal metrics, not a playable audio preview. Do not add generated SFX layers expecting a successful final render; do not run the full combined pipeline for a generated-SFX request.
3. If the user supplies a human-created audio source, it can be imported, but imported-source exemption does not exempt the generated event mixdown. The mixdown must still be at least 50,000,000 bytes. If it cannot meet that floor, do not render/export a final package.
4. VFX generation is conditional, not guaranteed. The effect-specific renderer supports 2–64 frames, 32–2048 pixels per frame, and a default 32,000,000-pixel sheet budget (configurable within its hard limits). Encoded PNG size depends on actual image complexity and compression. A quality profile named `preview` does not bypass the final PNG size gate. Only proceed when the user accepts that the actual encoded file must pass; never promise a pass from dimensions alone.
5. If a required category is blocked, stop before `create_project`. Explain which category can be prepared as a recipe/plan and which cannot be delivered as final media. Ask whether to proceed with the feasible subset only when that changes the requested deliverable.

## Production workflow — VFX-only or preflight-approved projects

1. Call `effects_catalog`; select a suitable template/preset and inspect its parameters.
2. Call `create_project` with project name, target engine, quality profile and event duration.
3. Add VFX layers with `add_layer`. Keep each layer's silhouette, material role and onset distinct. Use `update_layer` to refine and `remove_layer` to remove weak layers.
4. For human-created files, use `import_asset_path` or the local artist UI. Preserve the source master; never silently replace it.
5. Call `render_project`; poll `get_job` until a terminal state. A queued/running response is not completion.
6. Always call `get_result`. Check status, non-empty asset groups, byte counts, SHA-256, warnings and every per-file size receipt.
7. Call `inspect_result`. Inspect returned native image blocks visually; metrics and filenames alone are insufficient.
8. Critique against the brief. Patch only the responsible layer, render again, poll, fetch the result and inspect again.
9. Call `compare_inspections` with the before/after report paths. Inspect visual differences and metric deltas. Record improvements and regressions.
10. Keep human visual approval, human matched-level audio audition and target-engine testing separate. Automated inspection never sets human approval.
11. Call `export_project` only after all generated files pass size gates and the human review state is honestly reported.

## Result acceptance

The unified result schema is `sculta.effects-result/1`. Check `vfx[]`, `sfx[]`, layer timings, source type, warnings, file receipts, mixdown and `review.visual` / `review.audio` / `humanApproval`.

- A failed render, empty required group or missing final asset is a failed deliverable.
- If only VFX was requested, state that SFX was deliberately omitted.
- Never claim a generated SFX master or stem exists when the current renderer rejected it.
- A human-imported source is not a generated asset; label it as imported in the report.

## Media and storage rules

Every generated final media file must individually be at least **50,000,000 bytes**. This includes each final VFX atlas, generated audio master, generated stem and event mixdown. Preview HTML, JSON manifests/reports and imported human-created source files are exempt. Never pad, duplicate, append silence or inflate metadata.

Default project quota is 4 GiB and per-upload limit 2 GiB; the environment variables are `SCULTA_EFFECTS_MAX_PROJECT_BYTES` and `SCULTA_EFFECTS_MAX_UPLOAD_BYTES`. The media floor is `SCULTA_EFFECTS_MIN_MEDIA_BYTES` (default `50000000`). The size floor is a delivery constraint, not a quality guarantee.

## Target engines

Generated adapter notes are handoff metadata, not native engine projects. Actual shader/material setup, playback, attenuation, concurrency, memory and camera-distance performance require testing in Roblox Studio, Unity, Unreal, Godot or the deployed web runtime. Never say “engine verified” without that test.
