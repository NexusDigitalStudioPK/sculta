# Agent Runbook: Sculpting, Displacement & PBR Texture Production

> **Capability gate:** This runbook describes the target workflow. Check the installed Sculta version and available companion tools before invoking anything. The `sculta-sculpt` companion pipeline is a planned addon until its crate, CLI/API, tests, and release are present. Never fabricate a command, claim a bake ran, or label a material factor as a texture.

Read [the companion architecture blueprint](../contribute/sculta-sculpt.md) and [the high-poly asset runbook](agent-high-poly-assets.md) before production.

## Choose the right path

- Parametric CAD, mechanical props, manifold solids: use the existing Sculta-Pipe core and strict validation.
- Organic sculpting beyond the current in-kernel icosphere ceiling: use an actually installed sculpt backend; import and validate the result with Sculta.
- Height/displacement maps: use a real displacement implementation only if available; record source map, bit depth, channel, color space, midlevel and scale.
- High-to-low baking: require an actual baker, UV target, cage/ray settings and output image receipts. If unavailable, provide a clean handoff package and mark maps as not generated.
- Real-time game assets: keep high-poly source immutable; make a separate low-poly target, UV set, baked maps, LODs and collision mesh.

## Required production brief

Capture target engine, units/dimensions, asset class, high-poly detail budget, low-poly triangle budget, map resolution, requested maps, UV requirements, LOD count and export formats. Ask one concise clarification only when a missing choice materially changes the output.

## Quality gates

1. **Source integrity:** preserve the original source mesh and record a content hash or immutable snapshot.
2. **Topology:** distinguish open organic surfaces from closed solids. Do not run solid-only manifold checks as a rejection gate for intentional open surfaces.
3. **UVs:** report UV set, island count, overlaps, degenerate islands, padding and texel density. Do not bake into overlapping UVs without explicit policy.
4. **Bakes:** record resolution, bit depth, color space, tangent convention, cage/ray distance, padding, sample count and output checksum for every map.
5. **LOD:** generate each LOD from a copy and report triangle count plus geometric/silhouette deviation.
6. **Export:** prefer GLB for game-ready PBR. OBJ/MTL is a compatibility handoff. STL is geometry-only and does not preserve textures. PLY attributes depend on consumer support.
7. **Round trip:** re-import GLB and verify object names/count, transforms, bounds, UVs, texture images and material slots.
8. **Truthful receipt:** list exactly which stages ran. Do not report a texture map, LOD or format that was not produced and inspected.

## Resource controls

Preflight memory before decoding textures or refining geometry. Use bounded chunks/tiles, worker limits, progress and cancellation. Do not assume a machine can handle a fixed polycount. Benchmark the actual machine with the fixtures and sizes in the RFC; treat 8K/16K textures as opt-in stress cases.

## Existing Sculta workflow

Until the companion addon is implemented, use the current high-poly runbook for supported parametric assets and the existing UV/decimation/export features. Route unsupported organic sculpting or baking to a real installed external tool, then return the mesh to Sculta for supported inspection and export. Clearly label that external handoff.
