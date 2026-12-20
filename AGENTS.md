# Using Sculta with AI Agents

Sculta is a ~1.7 MB native (~0.8 MB WASM) pure-Rust headless 3D polyhedral modeling engine built so any LLM or coding agent can create, inspect, and export watertight 3D models in milliseconds with minimal token overhead.

---

## 1. Connect via MCP (`sculta-mcp`) — Recommended

`sculta-mcp` is a stateful stdio JSON-RPC 2.0 server with **4 tools** totaling **~1,000 `o200k` tokens** (including the compact `Sculta-Pipe` syntax spec and advertised topic ops), with full Native ↔ WASM parity, automatic zero-token-when-clean lint on `eval`, and optional `--log <path>` / `SCULTA_MCP_LOG` JSONL session journaling.

Build the binary once:
```bash
cargo build --release
```

Add to your MCP client config (Claude Code, Cursor, Codex, Antigravity, etc.) — either zero-install via npm (`sculta-3d`) or pointing directly at the compiled native binary:
```json
{
  "mcpServers": {
    "sculta": {
      "command": "npx",
      "args": ["-y", "-p", "sculta-3d", "sculta-mcp"]
    }
  }
}
```

> Also see [`docs/agent-setup.md`](docs/agent-setup.md) for an agent-driven interactive setup runbook and [`SKILL.md`](SKILL.md) for a compact, drop-in Agent Skill file ready for LLM skill loaders.

### Exposed Tools
| Tool | Purpose |
|---|---|
| `eval` | Execute transactional `Sculta-Pipe` code (`strict: true` auto-rolls back any non-manifold result); scalar variables persist across `eval` calls; delta-first `observe()` collapses unchanged healthy parts on >2-part incremental edits and emits `sync:` only when prior renders/exports go stale. Pass `out: ["preview.png", "part.glb", ...]` (with optional `scene`, `size`, `view`) to build, render, and export in **1 turn**. |
| `inspect` | Inspect scene invariants without mutating state, drill into one part with compiled CAD facts (`part: "name"` — invariants, sync status, planes, cylindrical bores/bosses, symmetry, `min`/`p01`/`med` wall thickness), run deterministic Layer A craftsmanship lint + pairwise assembly contact graph (`lint: true`), or load a progressive spec (`topic`: `deform`, `curves`, `uv`, `remesh`, `scene`). |
| `tx` | O(1) copy-on-write state control: `checkpoint`, `rollback`, `undo`, `reset` (rolls back both geometry and scalar variables). |
| `export` | Export to `.glb` (glTF 2.0 Y-up, PBR + UVs via `unwrap()`), analytic B-Rep `.step` (AP214), `.3mf`, `.stl`, `.obj`, `.svg` blueprint, `.blend` (via Blender bridge), or render a zero-GPU studio `.png` preview (`~20–75 KB` in ~2.8 ms). Supports `paths: [...]` batching, `scene: true` multi-part export/render, and `view: "quad\|front\|back\|right\|left\|top\|iso"`. |

---

## 2. Use via Shell / Unix CLI (`sculta`)

If your agent already has a shell tool, you don't even need MCP—pipe scripts directly into `sculta`:

```bash
# 1. Read the compact zero-shot language spec (~485 o200k tokens) and optional topics
sculta spec
sculta spec --topic deform   # also: curves, uv, remesh, scene

# 2. Build, verify watertightness + zero-overhead critique, export CAD/mesh, and render a 4-view preview in ~15 ms
#    (Add --scene for multi-part scripts so ALL named parts export/render together!)
sculta eval --strict --critique --scene --out part.glb --render preview.png --draw blueprint.svg <<'EOF'
flange = box(4, 2, 0.4)
  | mat("steel", color=(0.55, 0.68, 0.85), metallic=0.9, roughness=0.25)
  | cut(cyl(0.5, 1))
  | cut(cyl(0.25, 1), at=[(-1.4,-0.5,0), (-1.4,0.5,0), (1.4,-0.5,0), (1.4,0.5,0)])
section(flange, 0.0)
EOF

# 3. Standalone deterministic geometric lint + pairwise assembly contact graph
sculta lint --json script.sculta
```

Example compact diagnostic returned to the agent (~85 tokens):
```text
OK [6.92ms] parts=1
- flange: V=265 F=546 WT=ok NM=0 B=0 g=5 vol=2.576 bbox=[-2.00,-1.00,-0.20]..[2.00,1.00,0.20] size=[4.00,2.00,0.40]
  tags: back(2) bottom(196) front(2) left(2) right(2) side(146) top(196)
diff: +flange (vol=2.576)
query: section(part, z=0.000): loops=6 area=6.4393 perim=21.4096 xy=[-2.000,-1.000]..[2.000,1.000] size=[4.000,2.000]
```

### Export two named parts in one GLB

The pin sits on the base. Use `--scene` to export both parts together.

```bash
sculta eval --strict --scene --out assembly.glb <<'EOF'
units("mm")
base = box(40, 30, 5, z0=0)
pin = cyl(2, 10, z0=5)
EOF
```

For the same export over MCP, pass these arguments to `eval` in a fresh session.

```json
{
  "code": "units(\"mm\")
base = box(40, 30, 5, z0=0)
pin = cyl(2, 10, z0=5)",
  "strict": true,
  "scene": true,
  "out": ["assembly.glb"]
}
```

Open `assembly.glb` in a glTF viewer. The scene tree should contain two independently selectable mesh nodes, `base` and `pin`. Exporting one merged mesh is a separate workflow ([#68](https://github.com/wrong-nebula/sculta/issues/68)).

---

## 3. Token-Efficient Agent Loop

1. **Batch Into 1 Turn With Fused `eval(out=[...])`**: Write the complete part or assembly parametrically and pass `out: ["preview.png", "assembly.glb", "blueprint.svg"]` (with `scene: true`, `view: "iso"|"quad"`) directly to `eval` to build, render, and export in a single tool call (`6.0 -> 1.0` median turns). Use persistent scalars, `def name(p1, p2=default) = expr` macros, `[expr for i in range(n)]` list comprehensions, `gear(...)`, `tan`/`atan`/`atan2`, and `%`/`floor`/`min`/`max`/`clamp`/`pow`/`rand(i, seed)` for grids and repeatable scatters. Prefix temporary helpers with `_` (`_tmp = ...`); use `del("name")` to remove stale parts.
2. **Verify Invariants, Contacts & Critique**: Check `WT=ok NM=0 B=0`, `size=[x,y,z]`, `vol`, and Euler genus `g` in the delta-first diff (on >2-part edits, unchanged healthy parts collapse to one line). Use `inspect({ part: "name" })` to drill into one part (-82% tokens) or `inspect({ lint: true })` / CLI `--critique` to detect floating shells, paper-thin walls, grazing gaps, and volumetric part interpenetration (0 extra tokens on clean builds).
3. **Skip Routine Checkpoints & Watch `sync:` Staleness**: `eval(strict=true)` auto-rolls back on any error or non-manifold result. Only call `tx(action="checkpoint", tag="v1")` before genuinely exploratory edits. If `sync: rev=rN render=rM(stale) export=rM(stale)` appears after an edit, re-export before finishing.
4. **Preview Multi-Part Assemblies Cleanly**: Render a `quad` (`Front / Right / Top / Iso`) or single (`iso`/`front`/`top`) studio preview via `eval(out=["preview.png"], scene=true, view="iso")` or `export(paths=["preview.png", "scene.glb"], scene=true)` in ~2.8 ms with zero GPU. `scene: true` renders all named scene parts together with their materials — do not boolean-merge a dummy assembly just to preview.

---

## 4. Zero-Syntax-Error Constrained Decoding (GBNF)

For local or self-hosted inference engines (`llama.cpp`, `vLLM`, `XGrammar`), export the formal GBNF grammar directly from the CLI or repo:

```bash
sculta spec --gbnf > sculta_pipe.gbnf
# or use grammar/sculta_pipe.gbnf directly
```

---

## 5. Common Pitfalls & Best Practices

- **Cutting through-holes cleanly:** Make cutting cylinders slightly taller than the target plate (e.g., `cyl(0.5, 1.0)` for a `0.4` thick plate) to avoid grazing coplanar caps.
- **Multi-hole patterns:** Pass `at=[(x1,y1,z1), ...]` or a list comprehension `at=[(r*cos(2*pi*i/n), r*sin(2*pi*i/n), 0) for i in range(n)]` in a single `| cut(...)` or `| add(...)` call—Sculta automatically batches pairwise-disjoint booleans in one pass.
- **Meshing spur gears.** The first tooth of `gear(z, module=m, h=h, bore=...)` points along `+X`. Place the other gear at center distance `m * (z1 + z2) / 2`. Rotate it around Z by `180 / z2` degrees for even `z2` or zero for odd `z2`. The 32-sided bore rotates too. For a flush fit, turn `cyl(bore, h)` with the gear. Otherwise allow clearance.
- **Sharp revolved/mechanical subsurf:** Use `subsurf(1, crease=true)` if you want smooth curvature without shrinking sharp rims.
- **Multi-part scenes & translucency:** Always pass `--scene` (CLI) or `scene: true` (MCP) when exporting/rendering scripts with multiple named parts — never boolean-merge separate objects just to export them together (`--scene` supports `.glb`, `.blend`, `.obj`, `.3mf`, `.stl`, `.step`, `.png`, `.svg`). For steam, glass, water, or lamps, use `mat(..., color=(r,g,b[,a]), alpha=, transmission=, ior=, emissive=(r,g,b), emissive_strength=, double_sided=)` (colors are display sRGB and automatically converted to linear RGB in `.glb`).
- **Exporting for downstream tools:** Use `.glb` for web/Blender/Three.js (glTF 2.0 Y-up, sRGB→linear PBR materials + `alphaMode: "BLEND"` + `KHR_materials_transmission`/`emissive_strength` + LSCM UVs via `unwrap()`; pass `--scene` / `scene: true` for multi-part scenes), analytic B-Rep `.step` (watertight ISO 10303-21 AP214 solid lifting planes, cylinders, cones, spheres, and tori with exact intersection curves; supports multi-solid `--scene`), `.3mf`/`.stl` for 3D printing (model in mm? start the script with `units("mm")` so `.3mf`/`.step` declare millimetres; `.3mf` supports multi-object `--scene`; `.stl`/`.obj` have no unit field and keep model units; `.obj` supports multi-object `o <name>` `--scene`), `.svg` for dimensioned blueprints (supports `--scene` / `scene: true`), and `.blend` via Blender bridge.


---

## 6. High-Poly and Large 3D Asset Workflow

For requests involving detailed game-ready props, creatures, vehicles, architecture, environments, or dense meshes, read [`docs/agent-high-poly-assets.md`](docs/agent-high-poly-assets.md) before generating geometry.

- Plan the asset as named components with explicit scale, triangle budget, silhouette/detail priorities, materials, UV needs, collision needs, and target export formats.
- Use the in-kernel `icosphere(r, subdiv=7)` for a dense spherical base (327,680 triangles maximum). The core primitive is intentionally bounded; do not imply unlimited geometry.
- Estimate subdivision growth before each operation. Stop and inspect between major refinement stages; do not repeatedly subdivide a whole scene.
- Keep large environments as separate named parts and export with `scene: true` / `--scene`. Use LODs and decimation for runtime copies, not as a substitute for a high-detail source.
- Use Sculta's strict topology checks for solid assets. For organic sculpting or multi-million-polygon workflows beyond the kernel's current limits, use a dedicated mesh/sculpt backend or Blender bridge when available, then re-import and validate.
- Deliver the native project/script, high-detail source mesh, optimized runtime mesh, preview, and a concise QA report where the selected tools support those outputs.


---

## 7. Unified VFX/SFX Production Pipeline (Human + All Agents)

For any request to create, edit, import, preview, review or deliver game VFX/SFX, use the shared Effects Pipeline first. Read `docs/effects-pipeline-architecture.md`, `skills/sculta-effects-pipeline/SKILL.md`, and the dedicated human/Bloxbot skills as applicable. Do not respond with prompts or run isolated VFX/SFX CLIs as the complete workflow.

- Human studio: `python -m studios.effects_pipeline.server --host 127.0.0.1 --port 8765` (browser UI at `http://127.0.0.1:8765`).
- Agent MCP: `python -m studios.effects_pipeline.mcp_server` (one MCP with projects, timeline layers, human asset import, render jobs, both-category result, review and ZIP64 export).
- Required agent handoff: `effects_catalog` → `create_project` → add both VFX and SFX layers → `render_project` → poll `get_job` → **always call `get_result`**. Inspect both `vfx[]` and `sfx[]`, file hashes/byte sizes, warnings and shared WAV mixdown. Use `export_project` for large packages.
- Human-created textures, footage, recordings, stems and 3D source files must be imported into the shared project. Visual/audio files become timeline layers; original source bytes are preserved and hashed.
- The project workspace supports large streamed source assets (default 2 GiB per file, 4 GiB per project), VFX tiles up to 2048px (1024px cinematic profile by default; per-atlas pixel budget configurable), ZIP64 packages and per-file result URLs. Do not base64-encode large media into model messages or pad small files artificially.
- Human visual review and matched-level SFX audition are mandatory. Agents must not self-approve; target-engine validation is a separate gate.

For Bloxbot, mount `integrations/bloxbot/ScultaEffectsPanel.tsx` as an Effects/Asset Tools tab, add `integrations/bloxbot/mcp-config.json`, and load `skills/sculta-bloxbot-effects/SKILL.md`. The Bloxbot app source is separate from this repository; this integration supplies the drop-in panel and agent contract, not an unverified edit of an absent app repository.

## 8. VFX/SFX Quality Reference and Legacy Standalone Tools

For game visual/audio requests, read docs/effects-quality-standard.md, docs/agent-vfx-sfx-studios.md, studios/README.md, and the VFX/SFX/Effects Director/Review skills before authoring. The 34 curated templates are starting recipes, not final assets. Generate variants, inspect the actual PNG preview, audition SFX master/stems at matched level, patch narrowly and compare revisions. Never equate a numeric QA pass with aesthetic approval.

- VFX Studio: run python3 -m studios.vfx.vfx_studio generate --preset explosion --frames 24 --resolution 128 --columns 4 --engine roblox --output-dir output/vfx/explosion. Produces a transparent straight-alpha RGBA flipbook, effect manifest, per-frame quality report, HTML preview and Roblox config scaffold when selected.
- SFX Studio: run python3 -m studios.sfx.sfx_studio generate --preset impact_metal --sample-rate 44100 --seed 7 --engine roblox --output-dir output/sfx/impact. Produces a mono PCM WAV master, editable component stems and peak/RMS/DC/crest metadata.
- Template Catalog: python3 -m studios.template_catalog list; copy a starter with python3 -m studios.template_catalog copy heavy-impact --output event.json.
- VFX presets: fire, explosion, impact, smoke, energy, magic, portal, lightning, spark, shockwave, dust, muzzle_flash, water_splash, shield, heal, projectile_trail, ice_burst, poison.
- SFX presets: laser, explosion, impact, whoosh, magic, powerup, pickup, footstep, electric, sword_slash, sword_clash, shield_block, gunshot, ricochet, dash, jump, land, teleport, portal_open, heal, damage, death, ui_click, ui_confirm, ui_error, coin, chest, water_splash, thunder, wind, ice, poison, monster_growl, footstep_grass, footstep_gravel, footstep_metal, impact_wood, impact_metal, impact_stone.
- Target labels: generic, roblox, unity, unreal, godot, web. The studios produce engine-neutral PNG/WAV assets and profile metadata; they do not create complete native particle systems, prefabs, scenes, Roblox places or WebGPU renderers.
- Generate multiple deterministic variations for hero effects; inspect VFX preview and quality_report; audition the SFX master and stems. Automated coverage and waveform metrics are not aesthetic or listening approval. Never claim QA unless performed.
- Keep these studios outside sculta-core and default MCP schema to preserve the lightweight geometry kernel.

## 9. Unified Game Asset Events

When a gameplay feature needs a model, VFX and SFX, use skills/sculta-creative-studio/SKILL.md, skills/sculta-effects-director/SKILL.md, and docs/agent-creative-studio.md.

- Browse templates with python3 -m studios.template_catalog list.
- Build a template directly with python3 -m studios.creative_studio --template heavy-impact --output-dir output/heavy-impact, or build an edited JSON brief with --brief event.json.
- Replace the template's placeholder geometry source with the actual event model.
- The runner saves the geometry source, VFX flipbooks/manifests/reports/previews, SFX master WAVs/stems/metadata, and a shared event_manifest.json.
- generated means a non-empty GLB was verified; source_only means only the model script exists. Fix failed or timeout.
- The event manifest stays manual-review-required until VFX is visually inspected and audio is auditioned. Do not mark it approved only because the generator exited successfully.
- Roblox target also receives a GameEvent.lua scaffold; upload assets and replace placeholder IDs before runtime use.

---

## 10. Sculpt, Displacement & PBR Texture Pipeline

For high-poly organic assets, height-map displacement, UV diagnostics, high-to-low baking, PBR texture sets, and game-ready LODs, read [`docs/agent-sculpt-texture-pipeline.md`](docs/agent-sculpt-texture-pipeline.md), [`contribute/sculta-sculpt.md`](contribute/sculta-sculpt.md), and use [`skills/sculta-sculpt-studio/SKILL.md`](skills/sculta-sculpt-studio/SKILL.md).

- **Capability gate:** `sculta-sculpt` is an opt-in library with budgeted validation, 16-bit height displacement, UV diagnostics, object-space normal previews, a bounded brute-force tangent-space projection prototype, deterministic budgeted ambient occlusion and ORM packing. It is not a CLI or MCP tool. BVH acceleration, curvature generation, retopology, LODs, GLB material integration, GPU acceleration and browser workers remain unimplemented. Never claim a bake ran without an actual receipt.
- Keep this pipeline outside `sculta-core` and the default MCP schema. Preserve the current lightweight core and all existing studios.
- Use bounded memory budgets, chunked geometry, tiled textures, progress/cancellation, and immutable high-poly sources. GPU/WebGPU must remain optional with a tested CPU fallback; browser jobs belong in Web Workers.
- GLB/glTF is the primary PBR delivery target. OBJ/MTL is a compatibility format; STL is geometry-only and cannot preserve textures. Keep CAD/3MF/STEP behavior unchanged.
- Do not raise current geometry limits until benchmark and regression evidence supports it.


## Mandatory 50 MB final-media rule

Every generated final media file must individually be at least **50,000,000 bytes (50 MB)**. This applies to final VFX atlases/flipbooks, generated audio masters, every generated audio stem, event mixdowns, and supported final video/3D deliverables. Preview-only images/HTML, manifests, reports, scripts, adapters and imported human-created source files are exempt. The rule is enforced in both standalone VFX/SFX generators and the unified Effects Pipeline through `studios.media_policy`; MCP configs set `SCULTA_EFFECTS_MIN_MEDIA_BYTES=50000000`. An undersized generated file is a failed deliverable. Never append dummy bytes, duplicate content, inflate metadata or otherwise pad files. Increase genuine resolution/detail, frame content, audio duration/quality or model detail, then render again. ZIP/source packages are software distribution artifacts, not media assets, and are not subject to the 50 MB-per-media-file floor. Human visual review, audio audition and target-engine validation remain mandatory.
