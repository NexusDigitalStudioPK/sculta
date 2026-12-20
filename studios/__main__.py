"""Run a Sculta studio MCP server from an installed package or zipapp."""
from __future__ import annotations

import argparse
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description="Sculta portable VFX and SFX MCP servers.")
    parser.add_argument("studio", choices=("vfx", "sfx"), help="MCP server to run over stdio")
    args, _ = parser.parse_known_args()
    if args.studio == "vfx":
        from studios.vfx.mcp_server import main as run
    else:
        from studios.sfx.mcp_server import main as run
    sys.argv = [sys.argv[0]]
    return run()


if __name__ == "__main__":
    raise SystemExit(main())
