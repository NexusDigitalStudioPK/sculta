---
name: sculta-sculpt-studio
description: Capability-gate Sculta sculpting, displacement, UV diagnostics, texture baking and LOD workflows. Use when the request involves high-poly sculpt/texture processing; inspect the current implementation before promising any feature and route unsupported work to an actually available backend.
---

# Sculta Sculpt & Texture Studio

Before starting, read:
- `docs/agent-sculpt-texture-pipeline.md`
- `contribute/sculta-sculpt.md`
- `docs/agent-high-poly-assets.md`

## Capability gate (mandatory)

The `sculta-sculpt` companion crate now exists as an opt-in CPU utility crate. Its implemented APIs are limited to budgeted mesh validation, 16-bit height displacement, UV diagnostics, topology reports, non-destructive Taubin smoothing, object-space normal previews, a bounded brute-force tangent-space projection prototype, a deterministic budgeted ambient-occlusion baker, and ORM channel packing. Full sculpting, dynamic topology, remeshing, quad retopology, BVH-accelerated baking, curvature generation, LODs, GLB material integration, GPU and browser workers remain unimplemented. Inspect the actual checkout and available commands first. Do not invent CLI flags, MCP tools, WebGPU availability, or successful bake receipts.

If a requested capability is absent:
- Use the implemented crate only for its documented operations. Use existing Sculta for supported parametric geometry, UV unwrap, remesh, decimation, validation and export.
- Route organic multi-million-polygon sculpting and PBR map baking only to an installed specialist backend.
- If no backend is available, create a detailed asset plan and the best supported Sculta geometry, then clearly mark sculpt/bake stages as unavailable.
- Never claim STL contains textures or that vertex/material colors are baked image maps.

## Production loop

1. **Asset Director:** record platform/engine, dimensions/units, silhouette, components, source/detail budget, target triangles, UV resolution, maps, LODs, collision and formats.
2. **Sculpt Artist:** build or import the high-detail source; preserve an immutable source checkpoint and classify open surface vs solid.
3. **Retopo / UV Artist:** use a supplied low-poly target first; inspect UV overlaps, seams, padding and texel density. Do not promise automatic quad retopology without a real backend.
4. **Texture Artist:** if the baker exists, bake base color, tangent normal, AO, roughness, metallic, cavity/curvature and optional height; record color space, tangent convention, ray/cage settings and hashes. Pack ORM only with the documented channel order.
5. **Optimization Engineer:** create LOD and collision copies from the approved source; record face counts and measured deviation.
6. **Export Engineer:** prioritize GLB/glTF PBR round-trip; use OBJ/MTL as compatibility output; explain STL's geometry-only limitation; validate PLY only for attributes the target consumer supports.
7. **QA Engineer:** re-import outputs and verify topology class, bounds, scale, mesh/node count, UVs, maps, materials, checksums and warnings.

## Performance rules

- Preflight decoded image bytes and geometry memory before allocation.
- Process geometry in bounded chunks and textures in tiles; expose progress and cancellation.
- Prefer CPU reference kernels and deterministic output. Use optional GPU acceleration only when runtime capability detection succeeds and CPU parity tests pass.
- Browser integrations must use Web Workers for long tasks; WebGPU is optional, not a requirement.
- Never increase the core's current density ceiling without measured memory/runtime benchmarks and manifold regression tests.
- Preserve the approved high-poly source; all retopo, displacement experiments and LODs are derived copies.

## Completion report

Return source and target mesh counts, dimensions/units, topology status, UV diagnostics, exact map inventory and settings, LOD counts/deviation, exported filenames/formats, round-trip results, peak memory/time if measured, and unresolved limitations. A generated source script alone is not a completed sculpt/texture asset.


## Mandatory 50 MB final-media rule

Every generated final media file must individually be at least **50,000,000 bytes (50 MB)**. This applies to final VFX atlases/flipbooks, generated audio masters, every generated audio stem, event mixdowns, and supported final video/3D deliverables. Preview-only images/HTML, manifests, reports, scripts, adapters and imported human-created source files are exempt. The rule is enforced in both standalone VFX/SFX generators and the unified Effects Pipeline through `studios.media_policy`; MCP configs set `SCULTA_EFFECTS_MIN_MEDIA_BYTES=50000000`. An undersized generated file is a failed deliverable. Never append dummy bytes, duplicate content, inflate metadata or otherwise pad files. Increase genuine resolution/detail, frame content, audio duration/quality or model detail, then render again. ZIP/source packages are software distribution artifacts, not media assets, and are not subject to the 50 MB-per-media-file floor. Human visual review, audio audition and target-engine validation remain mandatory.
