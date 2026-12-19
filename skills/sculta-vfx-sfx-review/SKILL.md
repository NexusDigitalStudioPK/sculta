---
name: sculta-vfx-sfx-review
description: Run a closed-loop, evidence-driven VFX/SFX quality review for generated game effects. Use after creating a VFX flipbook, SFX WAV, or combined event, when an agent must inspect output, identify defects, patch only affected layers, compare revisions, and render a final export.
---

# Sculta VFX/SFX Self-Review Skill

Use the local MCP server `sculta-vfx-sfx-review` from the repository root. It requires Python 3.10+, FFmpeg and FFprobe; it has no third-party Python dependencies.

## Non-negotiable review loop

1. **Plan and lint first.** Create a declarative JSON render plan and call `plan_lint`. Never pass arbitrary shell commands. Resolve all missing assets, invalid timing, exclusive-track overlaps, safe-zone violations, stream-type errors and unsafe paths before rendering.
2. **Render a proxy.** Call `render_draft` for a 480p, 15fps preview. The tool stores an immutable revision.
3. **Inspect what was rendered.** Call `inspect_sheet` and examine the returned PNG. Use `frame_at` for a 1:1 crop when text, edges, alpha fringes, alignment or particle details are unclear.
4. **Inspect audio numerically.** Call `inspect_audio` for each source WAV and the final mix. Review integrated LUFS, true/sample peak, RMS, silence windows, clipping and transient timestamps. Do not claim to have listened to audio; this tool provides telemetry, not human listening.
5. **Critique with evidence.** State the exact observed issue and its timestamp/region. Separate measured facts from aesthetic judgement. Avoid generic "improve quality" patches.
6. **Patch narrowly.** Change only the layer or parameter implicated by the inspection. Keep seeds and all unrelated parameters fixed so the next render is comparable.
7. **Re-render and compare.** Call `render_draft` again, then `compare_renders(before, after)`. Inspect the before/after/difference panel and JSON duration/size delta. Reject a revision if it regresses a previously correct property.
8. **Stop and export.** Maximum five recorded revisions per source project. Do not spin on negligible differences. Call `render_final` only after review approval.

## Tool contracts

- `plan_lint({script})`: checks a workspace-relative `input_video`, start/end range, audio layers and still-image overlays.
- `render_draft({script, output?})`: low-resolution proxy.
- `inspect_sheet({file, fps?, columns?})`: timestamped contact sheet as MCP image content.
- `inspect_audio({file})`: structured audio telemetry.
- `compare_renders({before, after})`: side-by-side and 4× amplified pixel-difference image plus media deltas.
- `render_final({script, output?})`: full-quality deterministic export.
- `frame_at({file, at, crop_box?})`: optional cropped frame image.

## Plan format

```json
{
  "input_video": "assets/source/impact-shot.mp4",
  "start": 0,
  "end": 4.5,
  "audio": [
    {"path": "output/sfx/impact/impact.wav", "start": 0.12, "volume": 0.9}
  ],
  "overlays": [
    {"path": "output/vfx/flash/flash.png", "start": 0, "end": 0.25,
     "x": "(W-w)/2", "y": "(H-h)/2"}
  ]
}
```

All paths must remain inside the repository workspace. Overlay files are still images; animated flipbook playback and engine-specific particle systems must be validated in the target engine. This review engine does not replace in-engine QA.
