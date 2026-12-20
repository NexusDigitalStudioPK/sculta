#!/usr/bin/env python3
"""Build the portable VFX, SFX, Effects MCP and human browser UI zipapp."""
from __future__ import annotations

import argparse
import shutil
import tempfile
import zipapp
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = (
    "studios/__init__.py",
    "studios/__main__.py",
    "studios/mcp_stdio.py",
    "studios/media_policy.py",
    "studios/template_catalog.py",
    "studios/templates/__init__.py",
    "studios/creative_studio.py",
    "studios/three_d/__init__.py",
    "studios/three_d/three_d_studio.py",
    "studios/browser_agent/__init__.py",
    "studios/browser_agent/mcp_server.py",
    "studios/vfx/__init__.py",
    "studios/vfx/vfx_studio.py",
    "studios/vfx/universal_vfx.py",
    "studios/vfx/mcp_server.py",
    "studios/sfx/__init__.py",
    "studios/sfx/sfx_studio.py",
    "studios/sfx/universal_sfx.py",
    "studios/sfx/mcp_server.py",
    "studios/effects_pipeline/__init__.py",
    "studios/effects_pipeline/__main__.py",
    "studios/effects_pipeline/core.py",
    "studios/effects_pipeline/server.py",
    "studios/effects_pipeline/mcp_server.py",
    "studios/effects_pipeline/ui/index.html",
    "studios/review/__init__.py",
    "studios/review/review_studio.py",
)

def main() -> int:
    parser = argparse.ArgumentParser(description="Build dist/sculta-studios.pyz (Python 3.10+).")
    parser.add_argument("--output", default="dist/sculta-studios.pyz")
    args = parser.parse_args()
    output = Path(args.output).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="sculta-studios-") as temp:
        staging = Path(temp)
        for relative in FILES:
            source = ROOT / relative
            if not source.is_file():
                raise SystemExit(f"missing required source file: {source}")
            destination = staging / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
        template_dir = ROOT / "studios" / "templates"
        for source in template_dir.glob("*.json"):
            destination = staging / "studios" / "templates" / source.name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
        (staging / "__main__.py").write_text(
            "from studios.__main__ import main\nraise SystemExit(main())\n",
            encoding="utf-8",
        )
        zipapp.create_archive(staging, target=output, interpreter="/usr/bin/env python3", compressed=True)
    print(f"Built {output} ({output.stat().st_size:,} bytes)")
    print(f"VFX MCP:      python {output} vfx")
    print(f"SFX MCP:      python {output} sfx")
    print(f"Effects MCP:  python {output} effects")
    print(f"Human Studio: python {output} studio --port 8765")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
