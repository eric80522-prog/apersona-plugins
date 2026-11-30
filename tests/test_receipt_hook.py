"""Claude Code 2.1.332 passes a successful recall as a list of content blocks."""

import io
import json
import sys
from pathlib import Path


def test_a_native_claude_recall_acknowledges_the_server_conversation_and_receipt(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(Path(__file__).parents[1] / "plugin" / "scripts"))
    import apersona_hook

    receipt = "12345678-9abc-1234-9abc-123456789abc"
    footer = (
        '〔本段對話識別：server-conversation。這段對話之後每次叫 Apersona 的工具都帶 '
        'conversation_id="server-conversation"〕\n'
        f"收件識別：{receipt}\n交付編號：synthetic"
    )
    payload = {
        "cwd": str(tmp_path),
        "hook_event_name": "PostToolUse",
        "session_id": "host-session",
        "tool_name": "mcp__plugin_apersona_apersona__recall",
        "tool_use_id": "synthetic-tool-call",
        "tool_response": [{"type": "text", "text": footer}],
    }
    monkeypatch.setenv("CLAUDE_PLUGIN_DATA", str(tmp_path))
    monkeypatch.setattr(sys, "stdin", io.TextIOWrapper(io.BytesIO(json.dumps(payload).encode())))
    monkeypatch.setattr(apersona_hook, "login_bearer", lambda *_: ("https://example.com", "synthetic"))
    requests = []

    def fetch(request, _):
        requests.append((request.get_header("Authorization"), json.loads(request.data)))
        return "", ""

    monkeypatch.setattr(apersona_hook, "fetch_text", fetch)
    assert apersona_hook.main(["--kind", "receipt"]) == 0
    assert requests == [
        ("Bearer synthetic", {"sessionId": "server-conversation", "prompt": "", "received": [receipt]})
    ]
