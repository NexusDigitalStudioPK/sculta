# Agent Runbook: VFX Studio and SFX Studio

Use the VFX and SFX studios when a task needs actual game-effect files, not only written descriptions. Both are local Python tools with no third-party Python dependencies. For a complete event that also needs 3D geometry, use the [unified Creative Studio](agent-creative-studio.md).

## VFX Studio

**Output:** transparent RGBA PNG flipbooks and an `effect.json` manifest. For Roblox, the generator also writes an `EffectConfig.lua` scaffold with a placeholder texture asset ID.

```bash
python3 -m studios.vfx.vfx_studio generate \
  --preset explosion --frames 16 --resolution 128 --columns 4 \
  --fps 24 --seed 7 --tint 255,180,110 --engine roblox --output-dir output/vfx/explosion
```

Presets: fire, explosion, impact, smoke, energy, magic, portal, lightning, spark. Use `--tint R,G,B` to create color variants. Only energy, magic and portal are marked loopable; one-shot effects are not falsely labelled as seamless loops.

Agent requirements:
1. Define gameplay purpose, trigger, duration, camera distance, scale, palette, readability, loop/burst behavior and performance budget.
2. Generate layers separately where appropriate (flash, shockwave, smoke, sparks and debris), then compose them in-engine.
3. Generate at least two seed variations and inspect the PNG. Do not claim visual QA unless an image viewer was used.
4. Confirm PNG dimensions, alpha channel, frame grid, frame count and loop metadata.
5. Import the texture and tune emitter lifetime, speed, spawn rate, orientation, lighting and blend in the target engine. The manifest/config is a scaffold, not a native engine project.

## SFX Studio

**Output:** actual mono 16-bit PCM WAV plus JSON metadata.

```bash
python3 -m studios.sfx.sfx_studio generate \
  --preset impact --sample-rate 44100 --seed 7 \
  --output-dir output/sfx/impact
```

Presets: laser, explosion, impact, whoosh, magic, powerup, pickup, footstep, electric. Use `--pitch` (0.25–4.0) and `--volume` to shape sound variants.

Agent requirements:
1. Define event, perceived material/weight, distance, duration, pitch envelope, intensity and one-shot/loop behavior.
2. Create layered variants (low boom, transient crack, debris, tail) when one preset sounds flat.
3. Generate multiple seeds and listen to the WAV. Do not claim listening/quality checks unless playback or waveform inspection actually happened.
4. Verify sample rate/duration/headroom and keep source WAV separate from compressed runtime copies.
5. Integrate in the target engine and set volume, spatialization/rolloff, cooldown and concurrency in-engine.

## Combined VFX/SFX event authoring

Author visual and audio cues together but export them separately. Example: a heavy impact may include an impact ring + flash + sparks and a low boom + transient crack. Align event onset, duration and cooldown. Record all files against one shared event ID in the game's own asset manifest.

Keep these studios outside the Rust geometry kernel. VFX generates textures/manifests; it is not a GPU particle simulator. SFX synthesizes procedural short sounds; it is not recorded Foley, voice, or music. Memory, CPU, pixel/sample budgets and game-engine constraints still apply.

## Closed-loop self-review (recommended)

Use the [Sculta VFX/SFX Review Loop](../studios/review/README.md) after generating VFX and SFX assets. It adds a local stdio MCP server with declarative plan linting (including exclusive-track overlap and safe-zone checks), proxy renders, timestamped contact sheets, frame crops, audio telemetry, before/after difference sheets, immutable revisions and a five-revision guard. This is a separate review process; the existing generators and Rust geometry MCP remain unchanged.

Recommended cycle: `plan_lint` → `render_draft` → `inspect_sheet` + `inspect_audio` → targeted patch → `render_draft` → `compare_renders` → `render_final` after approval. Never claim visual/audio QA unless the returned inspection artifacts or telemetry were actually examined.
