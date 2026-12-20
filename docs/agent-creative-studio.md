# Sculta Creative Studio: Unified 3D + VFX + SFX Pipeline

For human/agent VFX/SFX projects use the shared Effects Pipeline (`docs/effects-pipeline-architecture.md`) as the project and result source of truth; Creative Studio remains the coordinated model+event bundle builder.\n\nRead docs/effects-quality-standard.md and the dedicated VFX/SFX/Review skills before generation or approval.

Use one event brief to coordinate the model, VFX and SFX for a gameplay event. All assets share one event ID and are recorded in event_manifest.json with relative paths, byte counts and SHA-256 hashes.

## Fast start with a template

    python3 -m studios.template_catalog list
    python3 -m studios.creative_studio --template heavy-impact --engine roblox --output-dir output/heavy-impact

Or copy and customize a brief:

    python3 -m studios.template_catalog copy heavy-impact --output /tmp/my-event.json
    python3 -m studios.creative_studio --brief /tmp/my-event.json --output-dir output/my-event

Thirty-four templates are included. They contain multiple VFX/SFX layers and a minimal geometry placeholder; replace it with the actual model source.

## What the runner generates

1. Saves Sculta-Pipe geometry source and invokes strict CLI export when a Sculta executable is available.
2. Generates every VFX layer as a transparent flipbook PNG, effect manifest, quality report and preview.
3. Generates each SFX master WAV plus independent layer stems and signal metadata.
4. Writes one event_manifest.json with all asset hashes, engine profiles, event timing and a manual-review-required QA status.
5. Writes a Roblox GameEvent.lua configuration scaffold when engine is roblox.

## Engine targets

generic, roblox, unity, unreal, godot and web. The profiles contain integration mappings, not complete native engine projects. Import and tune materials, particle systems, attenuation, audio concurrency and event timing in the target engine.

## Geometry status

- generated: Sculta CLI returned success and a non-empty GLB exists.
- source_only: model source is saved but CLI/export was unavailable.
- failed, timeout or incomplete: no verifiable GLB; fix before claiming a complete model package.

Pass --sculta-bin /path/to/sculta when the binary is not on PATH. Timeout accepts 1–1800 seconds.

## QA gates

- Geometry: GLB exists, scale and topology reviewed.
- VFX: open preview.html, inspect alpha and frame motion, verify tile grid and loop; inspect quality_report.json warnings.
- SFX: inspect signal metrics, audition master and important stems, check transient/body/tail balance.
- Integration: confirm engine material blend, playback grid, event onset, spatial rolloff, concurrency and cooldown.
- Manifest: all sources, previews, reports, masters and stems have valid relative receipts and hashes.

Automated checks cannot verify aesthetics or sonic quality. The event manifest must remain manual-review-required until a visual review and audio audition occur. Never mark it approved just because files were generated.


## Mandatory 50 MB final-media rule

Every generated final media file must individually be at least **50,000,000 bytes (50 MB)**. This applies to final VFX atlases/flipbooks, generated audio masters, every generated audio stem, event mixdowns, and supported final video/3D deliverables. Preview-only images/HTML, manifests, reports, scripts, adapters and imported human-created source files are exempt. The rule is enforced in both standalone VFX/SFX generators and the unified Effects Pipeline through `studios.media_policy`; MCP configs set `SCULTA_EFFECTS_MIN_MEDIA_BYTES=50000000`. An undersized generated file is a failed deliverable. Never append dummy bytes, duplicate content, inflate metadata or otherwise pad files. Increase genuine resolution/detail, frame content, audio duration/quality or model detail, then render again. ZIP/source packages are software distribution artifacts, not media assets, and are not subject to the 50 MB-per-media-file floor. Human visual review, audio audition and target-engine validation remain mandatory.
