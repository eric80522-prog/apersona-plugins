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
