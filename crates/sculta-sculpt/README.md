# sculta-sculpt

Opt-in, dependency-free CPU utilities for Sculta's sculpt and texture-preparation pipeline.

This crate is deliberately excluded from workspace `default-members`; it does not add dependencies to the default CLI/MCP build.

## Implemented in this initial milestone

- Typed geometry/texture budgets and checked mesh input validation.
- Non-destructive 16-bit height-map displacement along area-weighted vertex normals.
- UV diagnostics for degenerate UV triangles and out-of-range UV vertices.
- UV-space object-space normal preview rasterization.
- A bounded brute-force high-to-low tangent-space normal projection baker with ray-distance and triangle-test budgets.
- A deterministic cosine-weighted ambient-occlusion baker with radius, sample-count and ray/triangle-test budgets.
- Mesh topology diagnostics: boundary/manifold/non-manifold edges, degenerate faces, isolated vertices and connected components.
- Non-destructive Taubin smoothing with optional boundary locking, retained UVs/topology and conservative peak-memory estimation.
- ORM channel packing in glTF order: R=AO, G=roughness, B=metallic.
- Unit tests for displacement, source immutability, UV diagnostics, rasterization, tangent projection, ORM packing and budget rejection.

## Not implemented yet

This is not a full digital sculptor or a complete production bake engine. It does not yet provide dynamic topology, remeshing, quad retopology, cage-based projection, curvature generation, texture dilation, image file decoding/encoding, LOD simplification, GLB material wiring, GPU acceleration or browser workers. Taubin smoothing is a neighbor-based geometry filter; it does not repair topology or replace remeshing. The normal preview is object-space and should not be presented as a game-ready tangent-space normal map. The projection baker is a CPU reference implementation using brute-force ray/triangle tests; it is intended for small/medium fixtures, has no BVH acceleration, and does not perform UV padding/dilation. ORM packing combines supplied channel buffers; it does not generate AO, roughness or metallic data.


## Tangent-space projection prototype

The current projection API is deliberately budgeted because it tests each candidate low-poly texel against every high-poly triangle (twice, for both projection directions). Use small fixtures and conservative limits until the BVH backend is available.

```rust
use sculta_sculpt::{bake_tangent_normal_map, ProjectionSettings, SculptBudget};
// high_detail and low_target are SculptMesh values with valid normalized UVs.
let normal_map = bake_tangent_normal_map(
    &high_detail,
    &low_target,
    ProjectionSettings {
        width: 256,
        height: 256,
        max_ray_distance: 0.05,
        ray_epsilon: 0.0001,
        max_triangle_tests: 20_000_000,
    },
    SculptBudget::default(),
)?;
# Ok::<(), Box<dyn std::error::Error>>(())
```

This output is tangent-space normal data, but production delivery still needs UV padding/dilation, cage controls, BVH acceleration, file encoding, and GLB material integration.

## Build and test

```bash
cargo test -p sculta-sculpt
cargo clippy -p sculta-sculpt --all-targets
```

## Minimal use

```rust
use sculta_sculpt::{displace_height, HeightMapView, SculptBudget, SculptMesh};

let source = SculptMesh {
    positions: vec![[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0]],
    triangles: vec![[0, 1, 2]],
    uvs: vec![[0.0, 0.0], [1.0, 0.0], [0.0, 1.0]],
};
let pixels = [0_u16, 65_535, 32_768, 65_535];
let displaced = displace_height(
    &source,
    HeightMapView { width: 2, height: 2, samples: &pixels },
    0.1,
    0.5,
    SculptBudget::default(),
)?;
# Ok::<(), Box<dyn std::error::Error>>(())
```

All operations return explicit errors for malformed indices, non-finite values, dimension mismatches and configured budget overruns. The source mesh is never mutated.
