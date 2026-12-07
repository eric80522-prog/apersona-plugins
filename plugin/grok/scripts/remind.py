"""Guidance only (Antigravity and Grok Build): no network, credentials, transcript reads or capture."""

from __future__ import annotations

import argparse
import json
import sys
from typing import cast

INPUT_ERRORS = (ValueError, OSError)

REMINDER = (
    "Apersona: if this chat has no complete opening packet, call this plugin's `opening` tool "
    "and follow its cursors; retain the returned `conversation_id`. If opening is already complete, "
    "do not fetch it again. If the account has no persona yet, call `workspace(mode=\"create_persona\")`. "
    "Use `lookup` for judgment, `recall(mode=\"search\")` for sourced original words, and `review` for "
    "balance/scorecard/pools, following the live schemas. Acknowledge only complete `recall` receipts "
    "actually received through this connection. This is tool guidance, not the owner's opening packet or a capture record."
)


def _antigravity_output(fields: dict[str, object]) -> dict[str, object]:
    conversation = fields.get("conversationId")
    if not isinstance(conversation, str) or not conversation.strip():
        return {}
    event = fields.get("hookEventName")
    invocation = fields.get("invocationNum")
    if event != "SessionStart" and isinstance(invocation, int) and not isinstance(invocation, bool) and invocation > 1:
        return {}
    return {"injectSteps": [{"systemMessage": {"systemMessage": REMINDER}}]}


def _grok_output(fields: dict[str, object]) -> dict[str, object]:
    session = next(
        (fields.get(key) for key in ("sessionId", "session_id", "conversationId") if key in fields),
        None,
    )
    if not isinstance(session, str) or not session.strip():
        return {}
    raw_event = fields.get("hookEventName", fields.get("hook_event_name"))
    event_name = raw_event.strip() if isinstance(raw_event, str) and raw_event.strip() else "SessionStart"
    return {
        "hookSpecificOutput": {
            "hookEventName": event_name,
            "additionalContext": REMINDER,
        }
    }


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--host", choices=("antigravity", "grok"), default="antigravity")
    args, _ = parser.parse_known_args(argv)
    try:
        payload = json.load(sys.stdin)
    except INPUT_ERRORS:
        print("{}")
        return
    if not isinstance(payload, dict):
        print("{}")
        return
    fields = cast("dict[str, object]", payload)
    out = _grok_output(fields) if args.host == "grok" else _antigravity_output(fields)
    print(json.dumps(out))


if __name__ == "__main__":
    main()
