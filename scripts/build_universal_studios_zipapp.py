#!/usr/bin/env python3
"""Build one self-contained Python zipapp with both universal MCP servers."""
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
    "studios/vfx/__init__.py",
    "studios/vfx/vfx_studio.py",
    "studios/vfx/universal_vfx.py",
    "studios/vfx/mcp_server.py",
    "studios/sfx/__init__.py",
    "studios/sfx/sfx_studio.py",
    "studios/sfx/universal_sfx.py",
    "studios/sfx/mcp_server.py",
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
        # zipapp requires a top-level __main__.py; keep the dispatcher in the package.
        (staging / "__main__.py").write_text(
            "from studios.__main__ import main\nraise SystemExit(main())\n",
            encoding="utf-8",
        )
        zipapp.create_archive(staging, target=output, interpreter="/usr/bin/env python3",
                              compressed=True)
    print(f"Built {output} ({output.stat().st_size:,} bytes)")
    print(f"Run VFX MCP: python {output} vfx")
    print(f"Run SFX MCP: python {output} sfx")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
