# Roblox UI ParticleEmitter2D export

This exporter creates a reviewable Luau factory for Roblox's native ParticleEmitter2D.
It is separate from the 3D ParticleEmitter adapter: UI particles are parented to
a GuiObject and use canvas offset units.

## Generate

```bash
python -m studios.vfx.roblox_ui_particles --frames 16 --columns 4 --rows 4 --fps 24 --output output/vfx/RobloxUIParticle.lua
```

Upload the matching flipbook PNG, replace the placeholder asset ID, then require
the returned factory and pass a Frame, ImageLabel or TextButton. The exporter
uses TextureContent, native ParticleFlipbookLayout / ParticleFlipbookMode enums,
and Roblox's 30 FPS flipbook limit.

The grid must be full: 4/16/64 frames use Grid2x2/Grid4x4/Grid8x8; other complete
grids use Custom with explicit dimensions. Partial rows are rejected. OneShot is
the default for transient effects; use --loop only for cyclic artwork.

This does not upload assets, open Studio, or claim runtime validation. Review in
Studio and profile on target devices. Python standard library only.

## References
- https://create.roblox.com/docs/ui/2D-particle-emitters
- https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter2D
- https://create.roblox.com/docs/reference/engine/enums/ParticleFlipbookLayout
