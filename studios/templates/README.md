# Sculta Game-Event Template Catalogue

Fourteen editable JSON briefs coordinate VFX and SFX layers under one event ID. They include a simple placeholder geometry anchor because the current Creative Studio always creates a geometry source alongside the effect bundle. Replace that geometry with the actual event model before treating the event package as complete.

## Browse

    python3 -m studios.template_catalog list
    python3 -m studios.template_catalog show heavy-impact

## Copy and customize

    python3 -m studios.template_catalog copy heavy-impact --output /tmp/heavy-impact.json

Edit the JSON to change engine, model source, visual layer presets, palette, seeds, frame grid, onset offsets, sound layers, duration, pitch and volume.

## Build

    python3 -m studios.creative_studio --template heavy-impact --engine roblox --output-dir output/heavy-impact

Or build the edited file:

    python3 -m studios.creative_studio --brief /tmp/heavy-impact.json --output-dir output/heavy-impact

## Included templates

- heavy-impact
- fireball
- sword-slash
- lightning-strike
- teleport
- shield-block
- healing-pulse
- water-splash
- treasure-pickup
- muzzle-flash
- ice-burst
- poison-cloud
- boss-death
- footstep-pack

These are starting recipes, not guaranteed final-quality assets. Read the per-effect QA reports, inspect visual previews and audition the audio stems before shipping.
