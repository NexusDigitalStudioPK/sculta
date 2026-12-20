---
name: sculta-3d-studio
description: Build and validate parametric or hard-surface 3D geometry with Sculta. Use when the user asks for watertight parts, assemblies, GLB/STEP/SVG exports or strict geometry checks; use sculpt-studio for sculpt/texture workflows and engine-handoff for import troubleshooting.
---

# Sculta 3D Studio

Read `docs/agent-high-poly-assets.md` and `studios/three_d/README.md` before asset production.

## Generate

```bash
python3 -m studios.three_d.three_d_studio generate --script model.sculta --output-dir output/3d
```

Pass `--sculta-bin` when the CLI is installed outside PATH. The generator always saves the source script and a `3d_manifest.json`.

## Production rules

- Plan scale/units, silhouette, components, material regions, UVs, collision and target formats before modeling.
- Build the silhouette first, then add bevels, seams, fasteners and surface detail selectively.
- Keep multi-part scenes as named objects; do not boolean-merge an entire environment just for export.
- Current icosphere limit is subdivision level 7 (327,680 triangles). Use specialist sculpting tools for work beyond Sculta's actual kernel capabilities.
- Only report `generated` when the CLI returns success and a non-empty GLB receipt exists. The CLI exits with code 0 for `source_only` too, so inspect the JSON `status` and actual `asset.glb` receipt; never trust exit code alone.
- The **GLB alone** is the final generated 3D media file subject to the 50,000,000-byte gate. The PNG preview and SVG blueprint are supporting outputs and are exempt.
- If GLB validation fails the size gate, do not present the partial GLB as final. Improve genuine model detail/geometry or mark the output incomplete; never pad the file.
- Preserve the approved high-detail source; create decimated LOD/collision copies separately.

## Completion report

Return the source script, GLB receipt and byte count, preview, blueprint, manifest, strict-evaluation status, dimensions/units, topology evidence and unresolved engine checks. `source_only` is a saved script, not a generated model.
