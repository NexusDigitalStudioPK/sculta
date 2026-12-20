#!/usr/bin/env python3
"""Persistent project, asset, render-job and delivery service for Sculta Effects.

Large binaries stay on disk. Tools return manifests, checksums, sizes and URLs,
not base64-encoded hundreds-of-megabytes assets.
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import mimetypes
import os
import re
import shutil
import subprocess
import threading
import time
import uuid
import wave
import zipfile
from array import array
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path, PurePath
from typing import Any, BinaryIO, Iterable

from studios.mcp_stdio import output_root, write_json
from studios.sfx.sfx_studio import DEFAULTS as SFX_DEFAULTS, PRESETS as SFX_PRESETS, generate_sound
from studios.sfx.universal_sfx import DEFAULT_RECIPE as DEFAULT_SFX_RECIPE, export_recipe as export_sfx_recipe
from studios.template_catalog import load_template, template_ids
from studios.vfx.vfx_studio import PRESETS as VFX_PRESETS, generate_flipbook
from studios.vfx.universal_vfx import DEFAULT_RECIPE as DEFAULT_VFX_RECIPE, export_recipe as export_vfx_recipe

SCHEMA = "sculta.effects-project/1"
ENGINES = {"generic", "roblox", "unity", "unreal", "godot", "web"}
PROFILES = {
    "preview": {"resolution": 128, "frames": 16, "fps": 24, "columns": 4, "sample_rate": 22050},
    "game": {"resolution": 256, "frames": 24, "fps": 24, "columns": 4, "sample_rate": 44100},
    "high": {"resolution": 512, "frames": 32, "fps": 30, "columns": 4, "sample_rate": 48000},
    "cinematic": {"resolution": 1024, "frames": 24, "fps": 30, "columns": 4, "sample_rate": 48000},
}
MAX_LAYERS = int(os.environ.get("SCULTA_EFFECTS_MAX_LAYERS", "128"))
MAX_PROJECT_BYTES = int(os.environ.get("SCULTA_EFFECTS_MAX_PROJECT_BYTES", str(4 * 1024**3)))
MAX_UPLOAD_BYTES = int(os.environ.get("SCULTA_EFFECTS_MAX_UPLOAD_BYTES", str(2 * 1024**3)))
MAX_TIMELINE_SECONDS = int(os.environ.get("SCULTA_EFFECTS_MAX_TIMELINE_SECONDS", "600"))
MAX_MIX_SECONDS = int(os.environ.get("SCULTA_EFFECTS_MAX_MIX_SECONDS", "300"))
CHUNK = 1024 * 1024

ALLOWED_EXTENSIONS = {
    ".png", ".apng", ".tga", ".tif", ".tiff", ".exr", ".jpg", ".jpeg", ".webp", ".bmp",
    ".gif", ".mp4", ".mov", ".webm", ".avi", ".mkv", ".wav", ".wave", ".ogg", ".flac",
    ".mp3", ".aif", ".aiff", ".m4a", ".blend", ".fbx", ".obj", ".glb", ".gltf", ".abc",
    ".usd", ".usda", ".usdc", ".vdb", ".rbxm", ".rbxl", ".json", ".zip", ".7z", ".sculta",
}


def _utc() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _slug(value: str, field: str = "name") -> str:
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a string")
    value = re.sub(r"[^a-zA-Z0-9_-]+", "-", value.strip()).strip("-_").lower()
    if not value or len(value) > 80:
        raise ValueError(f"{field} must be 1..80 letters, numbers, '_' or '-'")
    return value


def _project_id(value: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[a-f0-9-]{36}", value):
        raise ValueError("project_id must be a UUID returned by create_project")
    return value


def _layer_id(value: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[a-f0-9-]{36}", value):
        raise ValueError("layer_id must be a UUID returned by add_layer")
    return value


def _json_copy(value: Any) -> Any:
    return json.loads(json.dumps(value, ensure_ascii=False))


def _atomic_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temp.replace(path)


def _hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(CHUNK), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _receipt(path: Path, project_root: Path) -> dict[str, Any]:
    return {
        "path": path.relative_to(project_root).as_posix(),
        "bytes": path.stat().st_size,
        "sha256": _hash_file(path),
        "mimeType": mimetypes.guess_type(path.name)[0] or "application/octet-stream",
    }


class EffectsPipeline:
    """Single source of truth shared by the browser UI, Bloxbot and all MCP agents."""

    def __init__(self, root: str | Path | None = None, max_workers: int = 2) -> None:
        self.output_root = Path(root).expanduser().resolve() if root else output_root()
        self.root = (self.output_root / "effects").resolve()
        self.projects_root = self.root / "projects"
        self.jobs_root = self.root / "jobs"
        self.projects_root.mkdir(parents=True, exist_ok=True)
        self.jobs_root.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._jobs: dict[str, dict[str, Any]] = {}
        self._executor = ThreadPoolExecutor(max_workers=max(1, min(max_workers, 8)), thread_name_prefix="sculta-effects")
        self.public_url = os.environ.get("SCULTA_EFFECTS_PUBLIC_URL", "http://127.0.0.1:8765").rstrip("/")

    def _project_dir(self, project_id: str) -> Path:
        pid = _project_id(project_id)
        path = (self.projects_root / pid).resolve()
        if self.projects_root.resolve() not in path.parents:
            raise ValueError("project path escaped the effects workspace")
        return path

    def _read_project(self, project_id: str) -> dict[str, Any]:
        path = self._project_dir(project_id) / "project.json"
        if not path.is_file():
            raise ValueError(f"unknown project_id: {project_id}")
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("schema") != SCHEMA or data.get("id") != project_id:
            raise ValueError("project manifest failed schema/id validation")
        return data

    def _save_project(self, project: dict[str, Any]) -> None:
        project["updatedAt"] = _utc()
        _atomic_json(self._project_dir(project["id"]) / "project.json", project)

    def _project_usage(self, project_id: str) -> int:
        root = self._project_dir(project_id)
        total = 0
        for item in root.rglob("*"):
            if item.is_file() and not item.is_symlink():
                total += item.stat().st_size
        return total

    def _assert_quota(self, project_id: str, extra_bytes: int = 0) -> None:
        used = self._project_usage(project_id)
        if used + extra_bytes > MAX_PROJECT_BYTES:
            raise ValueError(f"project storage budget exceeded: {used:,} + {extra_bytes:,} > {MAX_PROJECT_BYTES:,} bytes; raise SCULTA_EFFECTS_MAX_PROJECT_BYTES to increase it")

    def create_project(
        self,
        name: str,
        engine: str = "roblox",
        quality_profile: str = "game",
        duration: float = 5.0,
        fps: float | None = None,
        template: str | None = None,
    ) -> dict[str, Any]:
        name = str(name or "New Effects Project").strip()[:96]
        if not name:
            raise ValueError("project name cannot be empty")
        if engine not in ENGINES:
            raise ValueError(f"engine must be one of {sorted(ENGINES)}")
        if quality_profile not in PROFILES:
            raise ValueError(f"quality_profile must be one of {sorted(PROFILES)}")
        if isinstance(duration, bool) or not isinstance(duration, (int, float)) or not math.isfinite(duration) or not .1 <= duration <= MAX_TIMELINE_SECONDS:
            raise ValueError(f"duration must be .1..{MAX_TIMELINE_SECONDS} seconds")
        profile = PROFILES[quality_profile]
        fps = profile["fps"] if fps is None else fps
        if isinstance(fps, bool) or not isinstance(fps, (int, float)) or not math.isfinite(fps) or not 1 <= fps <= 120:
            raise ValueError("fps must be between 1 and 120")
        project_id = str(uuid.uuid4())
        project = {
            "schema": SCHEMA,
            "version": 1,
            "id": project_id,
            "name": name,
            "engine": engine,
            "qualityProfile": quality_profile,
            "timeline": {"durationSeconds": float(duration), "fps": float(fps), "timeUnit": "seconds"},
            "layers": [],
            "assets": [],
            "render": {"status": "not_rendered", "lastJobId": None, "lastManifest": None},
            "review": {"visual": "not_reviewed", "audio": "not_reviewed", "humanApproval": False, "notes": []},
            "createdAt": _utc(),
            "updatedAt": _utc(),
        }
        project_dir = self._project_dir(project_id)
        for folder in ("source", "assets/vfx", "assets/sfx", "assets/imported", "previews", "exports", "reviews"):
            (project_dir / folder).mkdir(parents=True, exist_ok=True)
        if template:
            brief = load_template(template)
            project["name"] = brief.get("template", {}).get("id", template).replace("-", " ").title() + " — " + name
            project["event"] = _json_copy(brief.get("event", {}))
            for raw in brief.get("vfx", [])[:MAX_LAYERS]:
                self.add_layer(project_id, "vfx", raw.get("preset"), raw.get("name"), raw.get("onset_seconds", 0), raw.get("duration", None), {
                    "frames": raw.get("frames", profile["frames"]), "resolution": raw.get("resolution", profile["resolution"]),
                    "columns": raw.get("columns", profile["columns"]), "fps": raw.get("fps", profile["fps"]),
                    "seed": raw.get("seed", 7), "tint": raw.get("tint", [255, 255, 255]), "engine": engine,
                }, project_override=project)
            for raw in brief.get("sfx", [])[:MAX_LAYERS]:
                self.add_layer(project_id, "sfx", raw.get("preset"), raw.get("name"), raw.get("onset_seconds", 0), raw.get("duration"), {
                    "sample_rate": raw.get("sample_rate", profile["sample_rate"]), "seed": raw.get("seed", 7),
                    "volume": raw.get("volume", .75), "pitch": raw.get("pitch", 1.0), "engine": engine,
                }, project_override=project)
        self._save_project(project)
        return self.get_project(project_id)

    def list_projects(self) -> list[dict[str, Any]]:
        output = []
        for path in sorted(self.projects_root.glob("*/project.json"), key=lambda p: p.stat().st_mtime, reverse=True):
            try:
                p = json.loads(path.read_text(encoding="utf-8"))
                output.append({"id": p["id"], "name": p["name"], "engine": p["engine"],
                    "qualityProfile": p["qualityProfile"], "layerCount": len(p.get("layers", [])),
                    "updatedAt": p.get("updatedAt"), "storageBytes": self._project_usage(p["id"]),
                    "renderStatus": p.get("render", {}).get("status", "not_rendered")})
            except (OSError, ValueError, KeyError, json.JSONDecodeError):
                continue
        return output

    def get_project(self, project_id: str) -> dict[str, Any]:
        project = self._read_project(project_id)
        project["storage"] = {"usedBytes": self._project_usage(project_id), "maxBytes": MAX_PROJECT_BYTES,
                              "uploadMaxBytes": MAX_UPLOAD_BYTES}
        project["assetBaseUrl"] = f"{self.public_url}/files/effects/projects/{project_id}"
        return project

    def add_layer(
        self,
        project_id: str,
        kind: str,
        preset: str | None = None,
        name: str | None = None,
        start: float = 0.0,
        duration: float | None = None,
        params: dict[str, Any] | None = None,
        recipe: dict[str, Any] | None = None,
        project_override: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        project = project_override if project_override is not None else self._read_project(project_id)
        if kind not in {"vfx", "sfx"}:
            raise ValueError("kind must be 'vfx' or 'sfx'; human-imported files use import_asset")
        if len(project["layers"]) >= MAX_LAYERS:
            raise ValueError(f"a project may contain at most {MAX_LAYERS} generated layers")
        if isinstance(start, bool) or not isinstance(start, (int, float)) or not math.isfinite(start) or start < 0:
            raise ValueError("layer start must be a non-negative timeline second")
        profile = PROFILES[project["qualityProfile"]]
        raw_params = _json_copy(params or {})
        if kind == "vfx":
            if recipe is None and preset not in VFX_PRESETS:
                raise ValueError(f"unknown VFX preset; choose from {sorted(VFX_PRESETS)}")
            if recipe is not None and recipe.get("schema") != "sculta.vfx/1":
                raise ValueError("custom VFX recipe schema must be sculta.vfx/1")
            defaults = {"frames": profile["frames"], "resolution": profile["resolution"], "columns": profile["columns"],
                        "fps": profile["fps"], "seed": 7, "tint": [255, 255, 255], "padding": 4, "engine": project["engine"]}
       