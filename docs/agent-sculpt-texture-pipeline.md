# sculta-sculpt initial implementation

The opt-in crate `sculta-sculpt` is registered as a workspace member but remains outside `default-members`. It provides the first executable CPU milestone without changing `sculta-core` or the four-tool MCP surface.

## Implemented

1. **Budgeted mesh contract** — vertex, triangle, texture-pixel and resident-byte limits; finite-value and index validation.
2. **Height displacement** — bilinear sampling of a 16-bit height map using per-vertex UVs and area-weighted vertex normals; outputs a cloned mesh and leaves source data untouched.
3. **UV diagnostics** — counts degenerate UV triangles and vertices outside the normalized tile.
4. **Normal preview** — rasterizes interpolated object-space vertex normals into a UV image. This is a diagnostic preview, not a game-ready tangent-space map.
5. **Tangent projection prototype** — a bounded brute-force CPU high-to-low ray/triangle projection can produce tangent-space normal maps for small/medium fixtures. It has an explicit triangle-test budget and no BVH acceleration or UV padding/dilation.
6. **Ambient occlusion** — a deterministic cosine-weighted hemisphere sampler produces a grayscale AO map with explicit sample, radius and ray/triangle-test budgets. This brute-force reference is not yet suitable for large production meshes.
7. **ORM packing** — combines precomputed AO, roughness and metallic byte channels into glTF ORM channel order.

## Not implemented yet

The crate does not yet provide dynamic topology, quad retopology, cage-based projection, curvature generation, texture padding/dilation, image file decoding/encoding, LOD simplification, GLB material wiring, GPU acceleration, browser workers or a CLI/MCP tool. The normal and AO projection paths are brute-force CPU reference implementations and need BVH acceleration before large production use. ORM packing combines existing channel buffers; it does not generate the channels.

## Next implementation gates

- Add real image decode/encode with strict decoded-memory limits and format tests.
- Add BVH acceleration, cage controls, UV padding/dilation and deterministic golden-image fixtures to the tangent-space projection prototype.
- Add BVH acceleration and golden-image AO fixtures; implement curvature generation from validated geometry.
- Add LOD simplification and geometric error reporting.
- Wire generated maps into the existing GLB material/export path with round-trip fixtures.
- Add optional wgpu acceleration only after CPU parity tests and benchmark evidence.
- Add progress/cancellation for long-running tiled jobs and browser worker adapter.

Run `cargo test -p sculta-sculpt` and `cargo clippy -p sculta-sculpt --all-targets -- -D warnings` from a Rust workspace checkout. The GitHub file-edit workflow used for this branch does not execute a Rust toolchain, so these tests must be run in CI or a local checkout before merge.


## Mandatory 50 MB final-media rule

Every generated final media file must individually be at least **50,000,000 bytes (50 MB)**. This applies to final VFX atlases/flipbooks, generated audio masters, every generated audio stem, event mixdowns, and supported final video/3D deliverables. Preview-only images/HTML, manifests, reports, scripts, adapters and imported human-created source files are exempt. The rule is enforced in both standalone VFX/SFX generators and the unified Effects Pipeline through `studios.media_policy`; MCP configs set `SCULTA_EFFECTS_MIN_MEDIA_BYTES=50000000`. An undersized generated file is a failed deliverable. Never append dummy bytes, duplicate content, inflate metadata or otherwise pad files. Increase genuine resolution/detail, frame content, audio duration/quality or model detail, then render again. ZIP/source packages are software distribution artifacts, not media assets, and are not subject to the 50 MB-per-media-file floor. Human visual review, audio audition and target-engine validation remain mandatory.
