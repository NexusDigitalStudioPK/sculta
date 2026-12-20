---
name: sculta-3d-studio
description: Build and validate parametric or hard-surface 3D geometry with Sculta. Use when the user asks for watertight parts, assemblies, GLB/STEP/SVG exports or strict geometry checks; use sculpt-studio for sculpt/texture workflows and engine-handoff for import troubleshooting.
---

# Sculta 3D Studio

Read `docs/agent-high-poly-assets.md` and `studios/three_d/README.md` before asset production.

Generate and verify assets using:

```bash
python3 -m studios.three_d.three_d_studio generate --script model.sculta --output-dir output/3d
```

Use Sculta-Pipe to produce named solid components, run strict evaluation and craftsmanship critique, and create GLB, PNG preview and SVG blueprint files. Pass `--sculta-bin` when the CLI is installed outside PATH.

## Production rules

- Plan scale/units, silhouette, components, material regions, UVs, collision and target formats before modeling.
- Build the silhouette first, then add bevels, seams, fasteners and surface detail selectively.
- Keep multi-part scenes as named objects; do not boolean-merge an entire environment just for export.
- Current icosphere limit is subdivision level 7 (327,680 triangles). Use specialist sculpting tools for work beyond Sculta's actual kernel capabilities.
- Only report `generated` when the CLI returns success and a non-empty GLB receipt exists. `source_only` is not a finished model.
- Preserve the approved high-detail source; create decimated LOD/collision copies separately.


## Mandatory 50 MB final-media rule

Every generated final media file must individually be at least **50,000,000 bytes (50 MB)**. This applies to final VFX atlases/flipbooks, generated audio masters, every generated audio stem, event mixdowns, and supported final video/3D deliverables. Preview-only images/HTML, manifests, reports, scripts, adapters and imported human-created source files are exempt. The rule is enforced in both standalone VFX/SFX generators and the unified Effects Pipeline through `studios.media_policy`; MCP configs set `SCULTA_EFFECTS_MIN_MEDIA_BYTES=50000000`. An undersized generated file is a failed deliverable. Never append dummy bytes, duplicate content, inflate metadata or otherwise pad files. Increase genuine resolution/detail, frame content, audio duration/quality or model detail, then render again. ZIP/source packages are software distribution artifacts, not media assets, and are not subject to the 50 MB-per-media-file floor. Human visual review, audio audition and target-engine validation remain mandatory.
