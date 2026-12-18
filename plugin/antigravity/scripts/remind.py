"""Stateless ultra-short per-turn reminder (Antigravity and Grok Build): zero network, zero disk I/O, zero injection."""

from __future__ import annotations

import argparse
import json
import sys
from typing import cast

INPUT_ERRORS = (ValueError, OSError)

REMINDER = (
    "Apersona: Before answering, ask — would an AI that knows this user better give a different answer? "
    "If yes, call Apersona (`lookup` for trade-offs/decisions, `recall` for verbatim history; `opening` is optional "
    "and active rules are re-verified on every call)."
)


def _antigravity_output(fields: dict[str, object]) -> dict[str, object]:
    conversation = fields.get("conversationId")
    if not isinstance(conversation, str) or not conversation.strip():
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
