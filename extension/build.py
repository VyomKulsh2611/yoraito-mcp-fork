"""Build the Yoraito Claude Desktop extension for the current platform.

Prerequisites: PyInstaller and Node.js (for the mcpb CLI). Run from this directory:

    python build.py

The result is build/yoraito-<version>.mcpb. Drag it into Claude Desktop to install.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BUILD = ROOT / "build"


def check_versions(version: str) -> None:
    """The server names its version in every MCP hello and in `yoraito-mcp list`. Build only when it is the
    version the bundle is released as (extension 0.1.0 shipped a server reporting 0.1.0.dev0)."""
    from yoraito_mcp import __version__

    if __version__ != version:
        raise SystemExit(f"manifest.json is {version} but yoraito_mcp.__version__ is {__version__}; "
                         "set both to the release version")


def main() -> None:
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    version = manifest["version"]
    check_versions(version)

    shutil.rmtree(BUILD, ignore_errors=True)
    subprocess.run(
        [sys.executable, "-m", "PyInstaller", "--clean", "--noconfirm",
         "--distpath", str(BUILD / "dist"), "--workpath", str(BUILD / "work"),
         str(ROOT / "yoraito-mcp.spec")],
        cwd=ROOT, check=True,
    )

    server = BUILD / "dist" / "yoraito-mcp"
    if not server.is_dir():
        raise SystemExit(f"PyInstaller did not produce {server}")
    bundle = BUILD / "bundle"
    shutil.copytree(server, bundle / "server")
    shutil.copy2(ROOT / "manifest.json", bundle / "manifest.json")
    shutil.copy2(ROOT / "icon.png", bundle / "icon.png")

    output = BUILD / f"yoraito-{version}.mcpb"
    npx = "npx.cmd" if os.name == "nt" else "npx"
    subprocess.run([npx, "--yes", "@anthropic-ai/mcpb", "pack", str(bundle), str(output)], check=True)
    print(f"Built {output}")


if __name__ == "__main__":
    main()
