"""The Claude Desktop bundle and the server it starts carry one version."""
import json
from pathlib import Path

import pytest

from yoraito_mcp import __version__

EXTENSION = Path(__file__).resolve().parent.parent / "extension"


def test_manifest_and_server_report_the_same_version():
    manifest = json.loads((EXTENSION / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["version"] == __version__
    assert manifest["repository"]["url"] == "https://github.com/YoraitoAI/yoraito-mcp"


def test_build_refuses_a_version_mismatch(monkeypatch):
    import importlib.util

    spec = importlib.util.spec_from_file_location("extension_build", EXTENSION / "build.py")
    build = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(build)
    build.check_versions(__version__)
    with pytest.raises(SystemExit, match="set both to the release version"):
        build.check_versions("9.9.9")
