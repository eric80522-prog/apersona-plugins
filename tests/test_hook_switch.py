"""A corrupt automatic hook switch cannot grant permission to send a request."""

import io
import json
import sys
from pathlib import Path

import pytest


@pytest.mark.parametrize("client", ["claude", "codex"])
def test_corrupt_global_switch_prevents_the_opening_request(client, monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(Path(__file__).parents[1] / "plugin" / "scripts"))
    import apersona_hook

    monkeypatch.setenv("CLAUDE_PLUGIN_DATA", str(tmp_path))
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    switch = apersona_hook.switch_file(client)
    switch.parent.mkdir(parents=True, exist_ok=True)
    switch.write_bytes(b"\xff")
    original_stdin = json.dumps({"cwd": str(tmp_path), "session_id": "example"}).encode("utf-8")
    monkeypatch.setattr(sys, "stdin", io.TextIOWrapper(io.BytesIO(original_stdin)))

    def unexpected_login(*args):
        pytest.fail("The hook tried to obtain credentials with an unusable switch.")

    monkeypatch.setattr(apersona_hook, "login_bearer", unexpected_login)
    assert apersona_hook.main(["--client", client]) == 0
