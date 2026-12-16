"""The local status check must never display configuration or attempt to connect."""

import json
import runpy
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[1] / "plugin/codex/skills/apersona/scripts/connection.py"


@pytest.mark.parametrize(
    ("fields", "expected"),
    [
        ({"auth_status": "o_auth"}, "cli_oauth"),
        ({"auth_status": "not_logged_in"}, "cli_signed_out"),
        ({"enabled": False, "auth_status": "o_auth"}, "disabled"),
        ({"transport": {"url": "https://example.org"}, "auth_status": "o_auth"}, "unknown"),
        ({"name": "other"}, "not_listed"),
        (None, "unknown"),
    ],
)
def test_read_only_cli_diagnosis(monkeypatch, capsys, fields, expected):
    def listing(args, **kwargs):
        assert args == ["codex", "mcp", "list", "--json"]
        assert kwargs["stderr"] == subprocess.DEVNULL and kwargs["timeout"] > 0
        if fields is None:
            raise subprocess.TimeoutExpired(args, 8, stderr=b"private")
        row = {
            "name": "apersona",
            "enabled": True,
            "transport": {
                "type": "streamable_http",
                "url": "https://www.apersonaai.com/mcp",
                "http_headers": {"Authorization": "private"},
            },
        }
        return subprocess.CompletedProcess(args, 0, stdout=json.dumps([dict(row, **fields)]))

    monkeypatch.setattr(subprocess, "run", listing)
    runpy.run_path(str(SCRIPT), run_name="__main__")
    assert capsys.readouterr() == (expected + "\n", "")


def test_codex_update_preserves_connection_identity():
    """A package version must not rename the existing connection or move its OAuth endpoint."""
    root = Path(__file__).parents[1]
    catalog = json.loads((root / ".agents/plugins/marketplace.json").read_text(encoding="utf-8"))
    assert catalog["name"] == "apersona"
    entry = next(item for item in catalog["plugins"] if item["name"] == "apersona")
    package = root / entry["source"]["path"]
    manifest = json.loads((package / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
    assert manifest["name"] == entry["name"]
    servers = json.loads((package / manifest["mcpServers"]).read_text(encoding="utf-8"))["mcpServers"]
    assert set(servers) == {"apersona"}
    assert servers["apersona"]["type"] == "http"
    assert servers["apersona"]["url"] == "https://www.apersonaai.com/mcp"
