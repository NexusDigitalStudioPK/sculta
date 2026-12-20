"""Engine-neutral Sculta VFX recipe compiler and zero-GPU flipbook renderer."""
from __future__ import annotations

import json
import math
import random
import struct
from pathlib import Path
from studios.media_policy import validate_final_media
from typing import Any

from studios.mcp_stdio import output_root, safe_path, write_json
from studios.vfx.vfx_studio import encode_rgba_png

SCHEMA = "sculta.vfx/1"
DEFAULT_RECIPE: dict[str, Any] = {
    "schema": SCHEMA, "name": "energy_burst", "seed": 7,
    "simulation": {"duration": 1.0, "fps": 24, "frames": 24, "resolution": 96, "columns": 6},
    "emitter": {"rate": 18, "burst": 24, "lifetime": [0.25, 0.9], "shape": "disk",
                "position": [0.0, 0.0, 0.0], "spawnRadius": 0.04,
                "velocity": {"min": [-0.65, -0.85, -0.2], "max": [0.65, 0.85, 0.2]},
                "acceleration": [0.0, -0.18, 0.0], "drag": 0.08},
    "appearance": {"blendMode": "additive",
        "sizeCurve": [{"time": 0.0, "value": 0.10}, {"time": 0.18, "value": 0.22}, {"time": 1.0, "value": 0.015}],
        "colorCurve": [{"time": 0.0, "value": [160, 245, 255, 255]},
                       {"time": 0.45, "value": [35, 150, 255, 220]},
                       {"time": 1.0, "value": [12, 30, 160, 0]}]}
}


def _number(value: Any, label: str, low: float, high: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not low <= value <= high:
        raise ValueError(f"{label} must be a finite number in {low}..{high}")
    return float(value)


def _vector(value: Any, label: str, low: float, high: float) -> list[float]:
    if not isinstance(value, list) or len(value) != 3:
        raise ValueError(f"{label} must be a three-number array")
    return [_number(v, label, low, high) for v in value]


def _curve(value: Any, label: str, color: bool = False) -> list[dict[str, Any]]:
    if not isinstance(value, list) or len(value) < 2 or len(value) > 16:
        raise ValueError(f"{label} must contain 2..16 points")
    points, last = [], -1.0
    for point in value:
        if not isinstance(point, dict):
            raise ValueError(f"{label} points must be objects")
        t = _number(point.get("time"), label + ".time", 0.0, 1.0)
        if t <= last:
            raise ValueError(f"{label} times must be strictly increasing")
        last = t
        raw = point.get("value")
        if color:
            if not isinstance(raw, list) or len(raw) != 4:
                raise ValueError("colorCurve values must be RGBA arrays in 0..255")
            v = [int(_number(channel, "colorCurve channel", 0, 255)) for channel in raw]
        else:
            v = _number(raw, label + ".value", 0.0, 2.0)
        points.append({"time": t, "value": v})
    if points[0]["time"] != 0.0 or points[-1]["time"] != 1.0:
        raise ValueError(f"{label} must start at time 0 and end at time 1")
    return points


def validate_recipe(source: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(source, dict):
        raise ValueError("recipe must be a JSON object")
    recipe = json.loads(json.dumps(source))
    if recipe.get("schema") != SCHEMA:
        raise ValueError("recipe.schema must be sculta.vfx/1")
    sim = recipe.get("simulation") or {}
    duration = _number(sim.get("duration", 1.0), "simulation.duration", 0.05, 10.0)
    fps = _number(sim.get("fps", 24), "simulation.fps", 1, 60)
    frames = int(_number(sim.get("frames", round(duration * fps)), "simulation.frames", 2, 64))
    resolution = int(_number(sim.get("resolution", 96), "simulation.resolution", 32, 256))
    columns = int(_number(sim.get("columns", min(6, frames)), "simulation.columns", 1, frames))
    if columns * math.ceil(frames / columns) * resolution * resolution > 16_000_000:
        raise ValueError("flipbook exceeds the 16-megapixel safety budget")
    emitter = recipe.get("emitter") or {}
    rate = _number(emitter.get("rate", 0), "emitter.rate", 0, 500)
    burst = int(_number(emitter.get("burst", 0), "emitter.burst", 0, 1500))
    if burst + math.ceil(rate * duration) > 1500:
        raise ValueError("particle budget exceeded: burst + emitted particles must be <= 1500")
    life = emitter.get("lifetime", [0.25, 1.0])
    if not isinstance(life, list) or len(life) != 2:
        raise ValueError("emitter.lifetime must be [minSeconds, maxSeconds]")
    life_min = _number(life[0], "emitter.lifetime[0]", 0.03, 20.0)
    life_max = _number(life[1], "emitter.lifetime[1]", life_min, 20.0)
    shape = emitter.get("shape", "point")
    if shape not in {"point", "disk", "sphere", "cone"}:
        raise ValueError("emitter.shape must be point, disk, sphere or cone")
    velocity = emitter.get("velocity") or {}
    vmin = _vector(velocity.get("min", [0, 0, 0]), "emitter.velocity.min", -20, 20)
    vmax = _vector(velocity.get("max", [0, 0, 0]), "emitter.velocity.max", -20, 20)
    if any(vmin[i] > vmax[i] for i in range(3)):
        raise ValueError("each velocity.min component must be <= velocity.max")
    recipe["name"] = str(recipe.get("name") or "effect")[:64]
    recipe["seed"] = int(_number(recipe.get("seed", 7), "seed", 0, 2**31 - 1))
    recipe["simulation"] = {"duration": duration, "fps": fps, "frames": frames,
                            "resolution": resolution, "columns": columns}
    recipe["emitter"] = {
        "rate": rate, "burst": burst, "lifetime": [life_min, life_max], "shape": shape,
        "position": _vector(emitter.get("position", [0, 0, 0]), "emitter.position", -2, 2),
        "spawnRadius": _number(emitter.get("spawnRadius", 0), "emitter.spawnRadius", 0, 0.5),
        "velocity": {"min": vmin, "max": vmax},
        "acceleration": _vector(emitter.get("acceleration", [0, 0, 0]), "emitter.acceleration", -30, 30),
        "drag": _number(emitter.get("drag", 0), "emitter.drag", 0, 20)}
    appearance = recipe.get("appearance") or {}
    blend = appearance.get("blendMode", "alpha")
    if blend not in {"alpha", "additive"}:
        raise ValueError("appearance.blendMode must be alpha or additive")
    particle_shape = appearance.get("particleShape", "soft_disc")
    if particle_shape not in {"soft_disc", "streak", "diamond", "ring", "shard"}:
        raise ValueError("appearance.particleShape must be soft_disc, streak, diamond, ring or shard")
    recipe["appearance"] = {
        "blendMode": blend,
        "particleShape": particle_shape,
        "stretch": _number(appearance.get("stretch", 3.0), "appearance.stretch", 1.0, 10.0),
        "sizeCurve": _curve(appearance.get("sizeCurve", DEFAULT_RECIPE["appearance"]["sizeCurve"]), "sizeCurve"),
        "colorCurve": _curve(appearance.get("colorCurve", DEFAULT_RECIPE["appearance"]["colorCurve"]), "colorCurve", True)}
    return recipe


def _sample_curve(points: list[dict[str, Any]], t: float) -> Any:
    for left, right in zip(points, points[1:]):
        if t <= right["time"]:
            u = (t - left["time"]) / (right["time"] - left["time"])
            a, b = left["value"], right["value"]
            if isinstance(a, list):
                return [a[i] + (b[i] - a[i]) * u for i in range(len(a))]
            return a + (b - a) * u
    return points[-1]["value"]


def _spawn_position(rng: random.Random, emitter: dict[str, Any]) -> list[float]:
    center, radius = emitter["position"], emitter["spawnRadius"]
    if radius == 0 or emitter["shape"] == "point":
        return center[:]
    if emitter["shape"] == "sphere":
        vec = [rng.uniform(-1, 1) for _ in range(3)]
        length = math.sqrt(sum(v * v for v in vec)) or 1.0
        scale = radius * rng.random() ** (1 / 3) / length
        return [center[i] + vec[i] * scale for i in range(3)]
    angle, rr = rng.random() * math.tau, radius * math.sqrt(rng.random())
    if emitter["shape"] == "cone":
        return [center[0] + math.cos(angle) * rr * 0.35, center[1], center[2] + math.sin(angle) * rr]
    return [center[0] + math.cos(angle) * rr, center[1] + math.sin(angle) * rr, center[2]]


def _simulate(recipe: dict[str, Any]) -> tuple[list[bytearray], dict[str, Any]]:
    sim, emitter, app = recipe["simulation"], recipe["emitter"], recipe["appearance"]
    rng, duration = random.Random(recipe["seed"]), sim["duration"]
    count = emitter["burst"] + int(math.ceil(emitter["rate"] * duration))
    particles = []
    for i in range(count):
        spawn = 0.0 if i < emitter["burst"] else (i - emitter["burst"] + 0.5) / max(emitter["rate"], 1e-9)
        if spawn <= duration:
            particles.append({"spawn": spawn, "position": _spawn_position(rng, emitter),
                "velocity": [rng.uniform(emitter["velocity"]["min"][k], emitter["velocity"]["max"][k]) for k in range(3)],
                "life": rng.uniform(*emitter["lifetime"])})
    resolution, frames = sim["resolution"], sim["frames"]
    rendered, bounds = [], [float("inf"), float("inf"), float("-inf"), float("-inf")]
    frame_coverage, frame_edge_coverage, frame_delta = [], [], []
    for index in range(frames):
        now = duration * index / max(frames - 1, 1)
        frame = bytearray(resolution * resolution * 4)
        for particle in particles:
            age_seconds = now - particle["spawn"]
            if age_seconds < 0 or age_seconds >= particle["life"]:
                continue
            t, dt = age_seconds / particle["life"], age_seconds
            drag_factor = math.exp(-emitter["drag"] * dt)
            pos = [particle["position"][k] + particle["velocity"][k] * dt * (0.5 + 0.5 * drag_factor)
                   + 0.5 * emitter["acceleration"][k] * dt * dt for k in range(3)]
            bounds[0], bounds[1] = min(bounds[0], pos[0]), min(bounds[1], pos[1])
            bounds[2], bounds[3] = max(bounds[2], pos[0]), max(bounds[3], pos[1])
            size = float(_sample_curve(app["sizeCurve"], t))
            color = _sample_curve(app["colorCurve"], t)
            _draw_soft_particle(frame, resolution, pos[0], pos[1], size, color[:3],
                                max(0.0, min(1.0, color[3] / 255.0)), app["blendMode"],
                                velocity=particle["velocity"], shape=app["particleShape"], stretch=app["stretch"])
        opaque = 0
        edge = 0
        for py in range(resolution):
            row = py * resolution * 4
            for px in range(resolution):
                alpha = frame[row + px * 4 + 3]
                if alpha:
                    opaque += 1
                    if px == 0 or py == 0 or px == resolution - 1 or py == resolution - 1:
                        edge += 1
        frame_coverage.append(opaque / (resolution * resolution))
        frame_edge_coverage.append(edge / max(opaque, 1))
        if rendered:
            previous = rendered[-1]
            frame_delta.append(sum(abs(a - b) for a, b in zip(frame, previous)) / (len(frame) * 255.0))
        rendered.append(frame)
    bounds_out = None if bounds[0] == float("inf") else [round(v, 4) for v in bounds]
    warnings = []
    if not any(frame_coverage): warnings.append("all frames are transparent")
    if max(frame_edge_coverage, default=0.0) > 0.035: warnings.append("particles touch the frame edge; inspect clipping")
    if min(frame_coverage[1:-1] or frame_coverage, default=0.0) < 0.001: warnings.append("one or more interior frames are nearly empty")
    if max(frame_delta, default=0.0) > 0.35: warnings.append("large frame-to-frame change; inspect temporal flicker")
    quality = {"status": "review" if warnings else "pass",
        "coverageMin": round(min(frame_coverage, default=0.0), 5),
        "coverageMax": round(max(frame_coverage, default=0.0), 5),
        "coverageMean": round(sum(frame_coverage) / max(len(frame_coverage), 1), 5),
        "maxEdgeCoverage": round(max(frame_edge_coverage, default=0.0), 5),
        "meanFrameDelta": round(sum(frame_delta) / max(len(frame_delta), 1), 5),
        "maxFrameDelta": round(max(frame_delta, default=0.0), 5), "warnings": warnings,
        "visualInspectionRequired": True}
    return rendered, {"particlesSimulated": len(particles), "durationSeconds": duration,
        "frames": frames, "fps": sim["fps"], "resolution": resolution, "columns": sim["columns"],
        "rows": math.ceil(frames / sim["columns"]), "bounds2D": bounds_out, "quality": quality, "zeroGpu": True}


def _draw_soft_particle(frame: bytearray, resolution: int, x: float, y: float,
                        size: float, color: list[float], alpha: float, blend: str,
                        velocity: list[float] | None = None, shape: str = "soft_disc",
                        stretch: float = 3.0) -> None:
    cx, cy = 0.5 + x * 0.42, 0.5 - y * 0.42
    radius = max(0.5, size * resolution * 0.5)
    vx = velocity[0] if velocity else 1.0
    vy = -(velocity[1] if velocity else 0.0)
    mag = math.hypot(vx, vy)
    if mag < 1e-6: vx, vy, mag = 1.0, 0.0, 1.0
    ux, uy = vx / mag, vy / mag
    ex, ey = -uy, ux
    major = radius * (stretch if shape == "streak" else (1.7 if shape == "shard" else 1.0))
    minor = radius * (0.28 if shape == "streak" else (0.48 if shape == "shard" else 1.0))
    extent_x = abs(ux) * major + abs(ex) * minor
    extent_y = abs(uy) * major + abs(ey) * minor
    px_c, py_c = cx * resolution, cy * resolution
    x0, x1 = max(0, int(px_c - extent_x - 1)), min(resolution - 1, int(px_c + extent_x + 1))
    y0, y1 = max(0, int(py_c - extent_y - 1)), min(resolution - 1, int(py_c + extent_y + 1))
    for py in range(y0, y1 + 1):
        for px in range(x0, x1 + 1):
            dx, dy = px + 0.5 - px_c, py + 0.5 - py_c
            along = (dx * ux + dy * uy) / major
            across = (dx * ex + dy * ey) / minor
            if shape == "diamond":
                dist = abs(dx) / radius + abs(dy) / radius
                coverage = max(0.0, 1.0 - dist) ** 1.6
            elif shape == "ring":
                radial = math.hypot(dx, dy) / radius
                coverage = max(0.0, 1.0 - abs(radial - 0.72) / 0.22) ** 1.5
            elif shape == "shard":
                taper = max(0.0, 1.0 - abs(along))
                coverage = max(0.0, taper - abs(across) * 1.6) ** 1.35
            else:
                dist = math.sqrt(along * along + across * across)
                coverage = max(0.0, 1.0 - dist) ** 2.0
            if coverage <= 0.0: continue
            a, off = alpha * coverage, (py * resolution + px) * 4
            old = frame[off:off + 4]
            if blend == "additive":
                for k in range(3): frame[off + k] = min(255, old[k] + int(color[k] * a))
                frame[off + 3] = min(255, old[3] + int(255 * a))
            else:
                old_a = old[3] / 255.0
                out_a = a + old_a * (1.0 - a)
                if out_a > 0:
                    for k in range(3): frame[off + k] = int((color[k] * a + old[k] * old_a * (1.0 - a)) / out_a)
                frame[off + 3] = int(out_a * 255)


def compile_recipe(source: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    recipe = validate_recipe(source)
    _, stats = _simulate(recipe)
    stats.update({"schema": SCHEMA, "name": recipe["name"], "seed": recipe["seed"]})
    return recipe, stats


def export_recipe(source: dict[str, Any], output_dir: str,
                  formats: list[str] | None = None, target: str | None = None) -> dict[str, Any]:
    recipe = validate_recipe(source)
    frames, stats = _simulate(recipe)
    allowed = {"png", "json", "preview"}
    formats = ["png", "json", "preview"] if formats is None else list(formats)
    if not formats or any(fmt not in allowed for fmt in formats):
        raise ValueError("formats may contain only png, json and preview")
    if "json" not in formats:
        formats.append("json")  # Always preserve the portable recipe master.
    out = safe_path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    sim, paths = recipe["simulation"], {}
    cols, rows, size = sim["columns"], math.ceil(sim["frames"] / sim["columns"]), sim["resolution"]
    sheet = bytearray(cols * size * rows * size * 4)
    for index, frame in enumerate(frames):
        cell_x, cell_y = index % cols, index // cols
        for y in range(size):
            src, dst = y * size * 4, ((cell_y * size + y) * cols * size + cell_x * size) * 4
            sheet[dst:dst + size * 4] = frame[src:src + size * 4]
    if "png" in formats:
        path = out / "flipbook.png"
        path.write_bytes(encode_rgba_png(cols * size, rows * size, sheet))
        try:
            media_size_check = validate_final_media(path, "universal VFX flipbook")
        except ValueError:
            # Do not leave a rejected undersized atlas looking like a deliverable.
            path.unlink(missing_ok=True)
            raise
        paths["flipbook"] = str(path.relative_to(output_root()))
    if "preview" in formats:
        picks = [0, (len(frames) - 1) // 3, (2 * (len(frames) - 1)) // 3, len(frames) - 1]
        preview = bytearray(size * 2 * size * 2 * 4)
        for index, pick in enumerate(picks):
            frame, ox, oy = frames[pick], (index % 2) * size, (index // 2) * size
            for y in range(size):
                src, dst = y * size * 4, ((oy + y) * size * 2 + ox) * 4
                preview[dst:dst + size * 4] = frame[src:src + size * 4]
        path = out / "preview_4view.png"
        path.write_bytes(encode_rgba_png(size * 2, size * 2, preview))
        paths["preview4View"] = str(path.relative_to(output_root()))
    manifest = {"schema": SCHEMA, "name": recipe["name"], "engineAgnostic": True,
        "recipe": recipe, "simulation": stats, "asset": paths.get("flipbook"),
        "preview": paths.get("preview4View"),
        "texture": {"format": "PNG", "channels": "RGBA", "alpha": "straight", "colorSpace": "sRGB"},
        "quality": stats.get("quality"),
        "frameOrder": "left-to-right, top-to-bottom", "uvOrigin": "top-left"}
    if "json" in formats:
        path = out / "effect.json"
        write_json(path, manifest)
        paths["manifest"] = str(path.relative_to(output_root()))
    if target:
        if target not in {"roblox", "godot", "unity", "unreal", "threejs"}:
            raise ValueError("target must be roblox, godot, unity, unreal or threejs")
        extension = {"roblox": "lua", "godot": "tscn", "unity": "cs", "unreal": "json", "threejs": "json"}[target]
        path = out / ("adapter_" + target + "." + extension)
        path.write_text(_adapter_text(target, recipe), encoding="utf-8")
        paths["adapter"] = str(path.relative_to(output_root()))
    return {"name": recipe["name"], "paths": paths, "stats": stats,
            "engineAgnosticMaster": "effect.json", "targetAdapter": target, "mediaSizeCheck": media_size_check if "flipbook" in paths else None}


def _adapter_text(target: str, recipe: dict[str, Any]) -> str:
    e, a, s = recipe["emitter"], recipe["appearance"], recipe["simulation"]
    life_min, life_max = e["lifetime"]
    if target == "roblox":
        return ("-- Generated adapter scaffold; effect.json remains the source of truth.\n"
            "local emitter = Instance.new('ParticleEmitter')\n"
            f"emitter.Rate = {e['rate']:g}\n"
            f"emitter.Lifetime = NumberRange.new({life_min:g}, {life_max:g})\n"
            f"emitter.Speed = NumberRange.new({min(e['velocity']['min']):g}, {max(e['velocity']['max']):g})\n"
            f"emitter.Size = NumberSequence.new({a['sizeCurve'][0]['value']:g}, {a['sizeCurve'][-1]['value']:g})\n"
            "emitter.Texture = 'rbxassetid://REPLACE_AFTER_UPLOAD'\nreturn emitter\n")
    if target == "godot":
        return ('[gd_scene load_steps=2 format=3]\n\n[sub_resource type="ParticleProcessMaterial" id="ParticleProcessMaterial"]\n'
            'emission_shape = 1\n'
            'gravity = Vector3(' + ", ".join(str(v) for v in e["acceleration"]) + ')\n'
            'initial_velocity_min = ' + str(min(e["velocity"]["min"])) + '\n'
            'initial_velocity_max = ' + str(max(e["velocity"]["max"])) + '\n\n'
            '[node name="ScultaParticles" type="GPUParticles3D"]\n'
            'amount = ' + str(max(1, int(e["burst"] + e["rate"] * s["duration"]))) + '\n'
            'lifetime = ' + str(life_max) + '\n'
            'process_material = SubResource("ParticleProcessMaterial")\n'
            '# Assign flipbook texture and animation shader in the editor.\n')
    if target == "unity":
        return ("// Generated adapter scaffold; effect.json remains the source of truth.\n"
            "using UnityEngine;\npublic sealed class ScultaParticleSetup : MonoBehaviour {\n"
            "  void Awake() {\n    var p = GetComponent<ParticleSystem>(); if (p == null) p = gameObject.AddComponent<ParticleSystem>();\n"
            "    var main = p.main;\n"
            f"    main.duration = {s['duration']:g}f; main.startLifetime = new ParticleSystem.MinMaxCurve({life_min:g}f, {life_max:g}f);\n"
            f"    main.startSpeed = new ParticleSystem.MinMaxCurve({min(e['velocity']['min']):g}f, {max(e['velocity']['max']):g}f);\n"
            f"    var emission = p.emission; emission.rateOverTime = {e['rate']:g}f;\n"
            "  }\n}\n")
    if target == "threejs":
        return json.dumps({"type": "threejs-points-config", "sourceOfTruth": "effect.json",
            "texture": "flipbook.png", "frames": s["frames"], "fps": s["fps"],
            "lifetime": e["lifetime"], "rate": e["rate"], "burst": e["burst"],
            "velocity": e["velocity"], "acceleration": e["acceleration"],
            "sizeCurve": a["sizeCurve"], "colorCurve": a["colorCurve"],
            "particleShape": a["particleShape"], "stretch": a["stretch"]}, indent=2) + "\n"
    # Import-oriented data scaffold for an Unreal Niagara sprite emitter.
    return json.dumps({
        "type": "unreal-niagara-sprite-config",
        "module": "Niagara",
        "sourceOfTruth": "effect.json",
        "renderer": {"type": "sprite", "texture": "flipbook.png",
                     "flipbookFrames": s["frames"], "framesPerSecond": s["fps"]},
        "emitter": {"spawnRate": e["rate"], "burstCount": e["burst"],
                    "lifetimeSeconds": e["lifetime"], "shape": e["shape"],
                    "position": e["position"], "spawnRadius": e["spawnRadius"],
                    "velocityMin": e["velocity"]["min"], "velocityMax": e["velocity"]["max"],
                    "acceleration": e["acceleration"], "drag": e["drag"]},
        "particleAppearance": {"blendMode": a["blendMode"],
                               "sizeOverLife": a["sizeCurve"],
                               "colorOverLifeRGBA": a["colorCurve"]},
        "integrationNote": "Create or update a Niagara System and map these values in Niagara modules; this JSON is a data scaffold, not a compiled .uasset."
    }, indent=2) + "\n"


def inspect_recipe(source: dict[str, Any]) -> dict[str, Any]:
    recipe, stats = compile_recipe(source)
    return {"valid": True, "schema": SCHEMA, "name": recipe["name"],
        "particlesSimulated": stats["particlesSimulated"], "frameCount": stats["frames"],
        "durationSeconds": stats["durationSeconds"], "alpha": "straight",
        "blendMode": recipe["appearance"]["blendMode"], "particleShape": recipe["appearance"]["particleShape"],
        "bounds2D": stats["bounds2D"], "quality": stats["quality"],
        "recommendation": "Review preview_4view.png before engine integration."}


def inspect_png(path_value: str) -> dict[str, Any]:
    path = safe_path(path_value, must_exist=True)
    data = path.read_bytes()
    if len(data) < 33 or data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        raise ValueError("file is not a valid PNG with an IHDR header")
    width, height, depth, color_type = struct.unpack(">IIBB", data[16:26])
    return {"path": str(path.relative_to(output_root())), "format": "PNG",
        "width": width, "height": height, "bitDepth": depth, "colorType": color_type,
        "hasAlpha": color_type in (4, 6), "bytes": len(data)}
