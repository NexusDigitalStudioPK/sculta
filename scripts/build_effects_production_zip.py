#!/usr/bin/env python3
"""Build the distributable Sculta Effects Production Pipeline source ZIP."""
from __future__ import annotations

import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
FILES = (
    "README.md", "LICENSE", "pyproject.toml",
    "studios/__init__.py", "studios/__main__.py", "studios/mcp_stdio.py",
    "studios/media_policy.py", "studios/template_catalog.py",
    "studios/effects_pipeline", "studios/review", "studios/vfx", "studios/sfx", "studios/three_d",
    "studios/creative_studio.py", "studios/test_media_policy.py",
    "studios/templates", "studios/browser_agent",
    "integrations/agents", "integrations/bloxbot",
    "skills/sculta-effects-pipeline", "skills/sculta-effects-human-studio",
    "skills/sculta-effects-director", "skills/sculta-bloxbot-effects",
    "skills/sculta-vfx-sfx-review", "skills/sculta-vfx-studio",
    "skills/sculta-sfx-studio", "skills/sculta-universal-vfx-mcp",
    "skills/sculta-universal-sfx-mcp", "skills/sculta-agent-chrome",
    "docs/effects-pipeline-architecture.md", "docs/effects-quality-standard.md",
    "docs/agent-vfx-sfx-studios.md", "docs/agent-universal-vfx-sfx-mcp.md",
    "docs/agent-setup.md", "studios/README.md",
    "scripts/build_universal_studios_zipapp.py", "scripts/build_effects_production_zip.py",
)

def iter_files():
    for entry in FILES:
        path = ROOT / entry
        if not path.exists():
            raise SystemExit(f"required source package path is missing: {entry}")
        if path.is_file():
            yield path
            continue
        for child in sorted(path.rglob("*")):
            if child.is_file() and not any(part in {".git", "__pycache__", ".pytest_cache"} for part in child.parts):
                yield child

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="dist/sculta-effects-production-pipeline-source.zip")
    args = parser.parse_args()
    output = Path(args.output).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    files = sorted(set(iter_files()))
    with ZipFile(output, "w", compression=ZIP_DEFLATED, compresslevel=9, allowZip64=True) as archive:
        for path in files:
            archive.write(path, path.relative_to(ROOT).as_posix())
    with ZipFile(output) as archive:
        names = set(archive.namelist())
        required = {
            "studios/media_policy.py",
            "studios/effects_pipeline/core.py",
            "integrations/bloxbot/agent-instructions.md",
            "integrations/agents/mcp-config.json",
            "skills/sculta-effects-pipeline/SKILL.md",
        }
        missing = required - names
        if missing:
            raise SystemExit("source ZIP is missing required policy/integration files: " + ", ".join(sorted(missing)))
    print(f"Built {output} ({output.stat().st_size:,} bytes; {len(files)} files)")
    print("This is a source package, not a generated media deliverable; the 50 MB floor applies to each final media asset.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
