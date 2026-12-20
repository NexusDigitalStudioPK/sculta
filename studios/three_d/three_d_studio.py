#!/usr/bin/env python3
"""Sculta 3D Studio: strict geometry generation and verified asset receipts.

Uses the Sculta CLI when installed. If it is unavailable, the source script is
still saved and the status explicitly reports source_only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
from studios.media_policy import validate_final_media
from typing import Any

MAX_SOURCE_CHARS = 1_000_000


def _resolve_sculta_binary(explicit: str | None = None) -> str | None:
    if explicit:
        candidate = Path(explicit).expanduser()
        if candidate.is_file():
            return str(candidate.resolve())
        found = shutil.which(explicit)
        if found:
            return found
        raise ValueError(f"Sculta binary not found: {explicit}")
    found = shutil.which("sculta")
    if found:
        return found
    repository_root = Path(__file__).resolve().parents[2]
    for name in ("sculta", "sculta.exe"):
        candidate = repository_root / "target" / "release" / name
        if candidate.is_file():
            return str(candidate)
    return None


def _receipt(path: Path, root: Path) -> dict[str, Any]:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return {"path": path.relative_to(root).as_posix(), "bytes": path.stat().st_size,
            "sha256": digest.hexdigest()}


def generate_model(
    source_code: str,
    output_dir: str | Path,
    sculta_bin: str | None = None,
    timeout: int = 300,
) -> dict[str, Any]:
    if not isinstance(source_code, str) or not source_code.strip():
        raise ValueError("source_code must be a non-empty Sculta-Pipe script")
    if len(source_code) > MAX_SOURCE_CHARS:
        raise ValueError(f"source_code exceeds {MAX_SOURCE_CHARS} characters")
    if not 1 <= timeout <= 1800:
        raise ValueError("timeout must be in 1..=1800 seconds")

    root = Path(output_dir).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    script_path = root / "model.sculta"
    script_path.write_text(source_code.strip() + "\n", encoding="utf-8")
    binary = _resolve_sculta_binary(sculta_bin)

    result: dict[str, Any] = {
        "studio": "sculta-3d-studio",
        "status": "source_only",
        "binary": binary,
        "source": _receipt(script_path, root),
        "outputs": [],
    }
    if binary:
        command = [
            binary, "eval", "--strict", "--critique", "--scene",
            "--out", "asset.glb",
            "--render", "preview.png",
            "--draw", "blueprint.svg",
        ]
        try:
            completed = subprocess.run(
                command, input=source_code.strip() + "\n", text=True,
                cwd=root, capture_output=True, check=False, timeout=timeout,
            )
            result["returncode"] = completed.returncode
            result["stdout"] = completed.stdout[-12000:]
            result["stderr"] = completed.stderr[-12000:]
            if completed.returncode == 0:
                result["status"] = "generated"
                for filename in ("asset.glb", "preview.png", "blueprint.svg"):
                    path = root / filename
                    if path.is_file() and path.stat().st_size:
                        # Only the GLB is a generated final 3D asset. The PNG is a preview
                        # and the SVG is a technical blueprint; both are documentation outputs.
                        if filename == "asset.glb":
                            try:
                                validate_final_media(path, "Sculta 3D GLB deliverable")
                            except ValueError as error:
                                # Keep previews/blueprints for diagnosis, but never leave
                                # an undersized GLB beside them as if it were a deliverable.
                                path.unlink(missing_ok=True)
                                result["status"] = "incomplete"
                                result["warning"] = str(error)
                                continue
                        result["outputs"].append(_receipt(path, root))
                if not any(item["path"] == "asset.glb" for item in result["outputs"]):
                    result["status"] = "incomplete"
                    result.setdefault("warning", "Sculta exited successfully but did not write a non-empty compliant asset.glb.")
            else:
                result["status"] = "failed"
        except subprocess.TimeoutExpired as error:
            result["status"] = "timeout"
            result["stderr"] = str(error)
        except OSError as error:
            result["status"] = "failed"
            result["stderr"] = str(error)
    else:
        result["note"] = (
            "Sculta CLI was not found. The source script was saved; build Sculta or pass "
            "--sculta-bin to generate GLB, PNG preview and SVG blueprint outputs."
        )

    manifest_path = root / "3d_manifest.json"
    manifest_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    result["studioManifest"] = _receipt(manifest_path, root)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sculta 3D Studio: create and verify geometry assets.")
    parser.add_argument("generate", nargs="?", default="generate")
    parser.add_argument("--script", required=True, help="Path to a Sculta-Pipe source script")
    parser.add_argument("--output-dir", default="output/3d")
    parser.add_argument("--sculta-bin", default=None)
    parser.add_argument("--timeout", type=int, default=300)
    args = parser.parse_args(argv)
    try:
        source = Path(args.script).read_text(encoding="utf-8")
        result = generate_model(source, args.output_dir, args.sculta_bin, args.timeout)
        print(json.dumps(result, indent=2))
        return 0 if result["status"] in {"generated", "source_only"} else 2
    except (OSError, ValueError) as error:
        print(f"3d-studio: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
