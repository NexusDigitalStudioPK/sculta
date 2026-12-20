# Sculta 3D Studio

Sculta 3D Studio is the geometry arm of the Creative Studio suite. It uses the pure-Rust Sculta modeling kernel and CLI to build high-quality, inspectable solid geometry, then exports a GLB, zero-GPU PNG preview and SVG blueprint.

## Quickstart

```bash
python3 -m studios.three_d.three_d_studio generate \
  --script model.sculta --output-dir output/3d
```

When the Sculta CLI is not on PATH, pass `--sculta-bin /path/to/sculta`. The generator always saves the source script and a `3d_manifest.json` file. Its status is:

- `generated`: strict Sculta evaluation succeeded and a non-empty GLB exists.
- `source_only`: source is saved but the CLI was unavailable.
- `failed`, `timeout`, or `incomplete`: no verified GLB was produced.

## Production workflow

1. Plan real dimensions/units, component names, style, polygon budget, material zones, UV needs, collision and target format.
2. Build coarse silhouette and separate named parts in Sculta-Pipe.
3. Refine only components that need extra detail. The current icosphere primitive supports up to level 7 (327,680 triangles); this is a bounded primitive, not unlimited sculpting.
4. Run strict geometry checks and craftsmanship critique. Fix non-manifold results, approximate booleans, accidental gaps and bad proportions.
5. Inspect preview views, then export the high-detail source. Create decimated runtime LODs on copies, keeping the approved source mesh intact.
6. Re-import/inspect outputs when possible, and return the source, GLB, preview, blueprint and manifest.

For a coordinated event with VFX and SFX, use [Sculta Creative Studio](../creative_studio.py) and its [agent skill](../../skills/sculta-creative-studio/SKILL.md).


Generated final 3D GLB deliverables must be at least **50,000,000 bytes (50 MB)**. Preview PNGs, blueprints, source scripts, manifests and imported human sources are exempt. The 3D Studio checks the actual GLB file before reporting a generated result; undersized models fail, and the agent must improve genuine geometry/detail rather than pad the file. The shared floor is configured by `SCULTA_EFFECTS_MIN_MEDIA_BYTES`.
