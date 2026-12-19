# Blueprint: Sculta Sculpt & Texture Pipeline

> **Status: architecture proposal / implementation not yet shipped.** This document defines an additive companion subsystem. It does not claim that the current Sculta kernel can already perform multi-million-polygon organic sculpting or bake complete PBR texture sets.

## Goal

Give Sculta agents a production path for detailed game-ready and render-ready assets: preserve a high-detail sculpt, create a clean low/mid-poly delivery mesh, bake surface detail into PBR maps, and export a portable GLB without bloating the existing parametric CAD kernel.

The target is **game assets first** (props, creatures, rocks, foliage, environment pieces), while keeping 3D-printing/CAD validation as a separate downstream path. Organic/open-surface meshes must not be forced through solid-only manifold rules.

## Why this belongs beside the core

The current workspace is deliberately small and keeps `sculta-core`, `sculta-lang`, `sculta-cli`, and `sculta-mcp` in `default-members`. The core already has a double-precision `PolyMesh`, UV support, remeshing/decimation, texture-bearing material fields, and GLB/OBJ/STL pathways. However, its current high-poly runbook caps the in-kernel icosphere at subdivision level 7 (327,680 triangles), and the existing asset workflow explicitly routes multi-million-polygon sculpting and full texture baking to specialist tools.

**Decision:** create an opt-in `sculta-sculpt` companion crate (excluded from `default-members`) that consumes and returns Sculta mesh/scene data. Do not add image decoders, GPU runtimes, parallel runtimes, or texture-baking dependencies to `sculta-core` or the default MCP schema.

## Proposed architecture

```text
Sculta CLI / MCP / Python studio / browser host
                    |
            Sculpt job API
                    |
       sculta-sculpt (opt-in crate)
       |             |             |
  mesh pipeline   texture pipeline  job scheduler
  |               |                 |
  import/repair   UV validation     bounded queue
  displacement    ray projection    progress/cancel
  remesh          bake maps         memory budget
  retopo bridge   pack ORM          chunk/tile output
  decimate/LODs   image IO           worker isolation
       |             |
       +------ PolyMesh / Scene / GLB handoff ------+
                    |
       existing sculta-core import/export
```

### Execution backends

- **Native default:** bounded CPU worker pool, chunked triangle/texel ranges, deterministic output, cancellation checks, and explicit memory limits. Parallelism is opt-in and must not alter core's default dependencies.
- **GPU acceleration:** optional feature-gated `wgpu` compute backend for supported kernels (normal/AO projection, selected image filters, displacement preparation). Keep a CPU reference implementation for parity and machines without a supported adapter. GPU selection must be runtime-detected, not required.
- **Browser:** do not move the Rust CLI or MCP render loop into WebGPU. A future browser studio should run long jobs in Web Workers; use WebGPU when available and a worker-based CPU fallback otherwise. Transfer buffers/tiles instead of cloning whole meshes.
- **Server:** if exposed through `sculta-server`, use bounded per-request budgets, queue limits, cancellation, and no unrestricted filesystem access. Never allow a request to allocate based only on user-supplied triangle or texture dimensions.

## Data and API contracts

The companion crate should expose typed, serializable job contracts rather than leaking implementation details into Sculta-Pipe:

- `SculptAsset`: named mesh parts, transforms, units, source identity, topology class (solid / open surface), material slots, optional UV sets, and provenance.
- `SculptBudget`: maximum input bytes, vertices, triangles, resident bytes, texture dimensions, total texels, worker count, and wall-clock/cancellation policy.
- `UvLayout`: UV set, island bounds, texel density, padding, overlap report, degenerate-island report, and deterministic unwrap settings.
- `BakeRequest`: source high-poly mesh, target low/mid-poly mesh, UV set, projection cage/ray distance, selected maps, resolution, bit depth, padding, tile layout, and sampling settings.
- `BakeResult`: map metadata, dimensions, color space, channel packing, checksums, warnings, and files/bytes produced.
- `LodSet`: immutable source reference plus independently generated LOD meshes, target triangle counts, measured geometric deviation, and per-LOD bounds.
- `JobProgress`: stable job ID, stage, completed/total units, memory estimate, warnings, cancellation state, and output receipts.

All inputs must be validated before allocation. Reject integer overflow, non-finite transforms, invalid UV indices, malformed images, excessive dimensions, and budgets that exceed the configured memory ceiling. Never mutate the approved high-poly source when creating retopo, bake targets, or LODs.

## Geometry pipeline

1. **Import and classify:** accept existing Sculta-supported mesh inputs first. Preserve names, transforms, units, material slots, UVs, and texture references. Report unsupported channels rather than silently dropping them.
2. **Topology preparation:** provide explicit open-surface and solid modes. Repair only operations with measurable, bounded behavior; report holes, non-manifold edges, flipped normals, disconnected shells, and degenerate triangles. Do not auto-close intentional organic surfaces.
3. **High-poly generation:** extend density only through the companion pipeline. Preflight predicted vertex/face growth and memory. Support chunked refinement and selective subdivision; do not raise the existing icosphere cap without separate benchmarks and regression tests.
4. **Displacement:** sample 8/16/32-bit height maps with explicit channel, color-space, midlevel, scale, bounds, and boundary policy. Offer subdivide-then-displace and displacement-on-existing-dense-mesh. Keep the original mesh immutable and report generated triangle counts.
5. **Retopology / projection target:** initially accept a user-provided low-poly target and optional cage. A later retopo adapter may create a target, but automatic quad retopology is a separate research track, not a hidden promise of this feature.
6. **LOD generation:** create copies from the approved high-poly source, use QEM or another validated simplifier, and stop by target triangle count and geometric error. Record silhouette/deviation and preserve material boundaries where possible.

## UV and texture pipeline

### UV preparation

- Reuse valid incoming UVs when present; otherwise run the existing unwrap path or a future improved unwrap implementation.
- Report island count, overlap, degeneracy, padding, and texel-density variation.
- Make seams and island padding explicit settings. Never silently accept overlapping UVs for a bake that requires unique texel ownership.
- Support multiple UV sets as a later extension; preserve `TEXCOORD_0` compatibility for glTF.

### Bake maps

The first complete PBR set should support:

| Map | Purpose | Suggested representation |
|---|---|---|
| Base color / albedo | Surface color | sRGB PNG |
| Tangent-space normal | Transfer sculpt detail | Linear PNG, OpenGL +Y convention documented |
| Ambient occlusion | Local occlusion | Linear grayscale PNG |
| Roughness | Micro-surface response | Linear grayscale PNG |
| Metallic | Metal mask | Linear grayscale PNG |
| ORM | Occlusion / roughness / metallic packing | Linear RGB PNG (R=AO, G=roughness, B=metallic) |
| Cavity / curvature | Detail masks and wear workflows | Linear grayscale PNG |
| Height / displacement | Geometric or parallax workflows | 16-bit grayscale PNG or documented lossless format |

Bake from high-poly to low-poly with deterministic ray/cage settings, configurable max ray distance, normal orientation, dilation/padding, and tile boundaries. AO and curvature must have documented sampling parameters and deterministic CPU reference outputs. Do not label a material-color constant as an image texture.

### Texture memory and tiling

- Use tile-based baking (UDIM-compatible naming can be a later milestone) so 4K/8K maps do not require all intermediate buffers to remain resident.
- Estimate decoded bytes before allocating. For RGBA8, one 4K image is about 64 MiB; a multi-map set plus float intermediates can multiply that substantially.
- Stream completed tiles/maps to output and release temporary buffers as soon as safe.
- Add progress, cancellation, resumable job metadata, and clear out-of-memory errors.
- Keep source images and generated maps separate from the mesh's shared immutable geometry buffers.

## Export and round-trip behavior

### GLB / glTF 2.0 (primary game-asset target)

Extend the material round-trip path to include glTF core material texture slots: base color, metallic-roughness, normal, occlusion, and emissive, plus texture samplers, image MIME types, UV-set references, normal scale, and occlusion strength. Preserve node names, transforms, units, and multiple mesh primitives. Pack ORM when requested and document channel conventions. Validate output by re-importing it and comparing mesh count, bounds, UV coverage, image count, material slots, and texture checksums.

### OBJ / MTL

Export geometry, UVs, normals, material assignments, and supported diffuse/specular texture references. Document format limitations and ensure paths are portable. OBJ/MTL is not a substitute for the richer GLB PBR round trip.

### STL / PLY

- STL remains geometry-only; it cannot carry PBR maps. Never imply that exporting STL preserves textures.
- PLY may carry vertex colors and normals when the selected encoding supports them. Texture/UV support varies by consumer; treat it as a separate optional exporter with explicit compatibility tests.

### Existing formats

Do not change STEP or 3MF semantics as part of the game-texture milestone. Keep CAD and print exports independent of texture-bake features.

## Agent workflow

1. Ask only for target engine/platform, asset class, approximate detail level, and required formats when they materially change the plan.
2. Create an asset brief: dimensions/units, visual references, component breakdown, high-poly budget, target mesh budget, UV resolution, map list, LODs, collision needs, and export formats.
3. Generate or import the high-poly source; preserve a checkpoint.
4. Prepare a distinct low-poly target and UV layout; report overlaps and texel density.
5. Bake requested maps in bounded tiles; inspect map previews and warnings.
6. Generate LODs and collision meshes from copies, not from the only high-poly source.
7. Export GLB first, then optional OBJ/MTL, STL, or PLY as appropriate.
8. Re-import outputs and run topology, UV, material, image, bounds, scale, and checksum checks.
9. Deliver source mesh, low-poly mesh, map set, GLB, previews, and a machine-readable manifest. State exactly which stages actually ran.

## Benchmarks and acceptance gates

Benchmark representative open-surface and solid assets at 100K, 500K, 1M, and (where the test machine permits) 5M triangles. Test 1K, 2K, and 4K maps; include a 4K multi-map case with measured peak resident memory. An optional 8K stress case must be explicitly opt-in.

Record:
- wall time per stage, peak resident memory, allocation estimate vs actual, throughput (triangles/sec and texels/sec);
- CPU worker scaling and deterministic output hashes;
- GPU vs CPU image/geometry parity within documented tolerances;
- cancellation latency and bounded-queue behavior;
- UV overlap, normal-map seam continuity, bake misses, and geometric projection error;
- GLB round-trip material/image/UV preservation.

A milestone is not complete because a file was written. It must include reproducible fixtures, unit/property tests, regression assets, benchmarks, and a verification report. Do not publish arbitrary maximum polycounts without the machine profile and memory measurements.

## Staged implementation

| Phase | Deliverable | Exit criteria |
|---|---|---|
| 0 — Contract & fixtures | This RFC, sample assets, baseline memory/mesh benchmarks | Reproducible baseline; no core changes |
| 1 — Companion crate | `sculta-sculpt` opt-in crate, typed budgets, import/classification, chunk scheduler, progress/cancel | Default build unchanged; malformed/oversized jobs rejected |
| 2 — Displacement & UV diagnostics | Height-map displacement, UV validation/metrics, tiled image IO | Deterministic CPU tests; memory bounded by configured budget |
| 3 — Baking | High-to-low normal, AO, curvature/cavity, base-color, roughness, metallic; ORM packing | Golden-image tests, seam/padding tests, 2K/4K benchmarks |
| 4 — Export round-trip | GLB PBR texture slots + OBJ/MTL; optional PLY attributes | Re-import tests preserve declared channels; STL limitations explicit |
| 5 — Acceleration & studio | Optional wgpu kernels, browser worker adapter, progress UI/CLI/MCP integration | CPU fallback parity; no new default core dependencies or MCP schema bloat |
| 6 — Production validation | Game-engine fixtures, stress suite, agent skill integration | Verified reports for supported budgets and formats |

## Non-goals

- Replacing Sculta's CAD kernel or changing its strict solid/manifold semantics.
- Claiming unlimited or multi-million-poly support before the companion backend exists and passes benchmarks.
- Forcing WebGPU into native headless CLI/MCP execution.
- Pretending STL carries materials or PBR textures.
- Shipping an unbounded background job queue or allocating arbitrary user-requested 8K/16K texture buffers.
- Claiming automatic production retopology before a validated retopo backend exists.
