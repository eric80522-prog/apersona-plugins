"""Guidance only (Antigravity and Grok Build): no network, credentials, transcript reads or capture."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import tempfile
from typing import cast

INPUT_ERRORS = (ValueError, OSError)

REMINDER = (
    "Apersona: if this chat has no complete opening packet, call this plugin's `opening` tool "
    "and follow its cursors; retain the returned `conversation_id`. If opening is already complete, "
    "do not fetch it again. If the account has no persona yet, call `workspace(mode=\"create_persona\")`. "
    "Before weighing a trade-off, advising, or predicting what the owner would choose in the current situation, "
    "call `lookup` first, even when you also want past experience; `recall(mode=\"search\")` is only for sourced "
    "original words, quoted verbatim and never paraphrased inside quotation marks; `review` is for "
    "balance/scorecard/pools, following the live schemas. Acknowledge only complete `recall` receipts "
    "actually received through this connection. This is tool guidance, not the owner's opening packet or a capture record."
)


def _first_reminder(conversation: str) -> bool:
    """True only for the first call of a conversation: an empty marker file named by the id's hash records it.

    A marker that cannot be written answers False: a missing reminder costs less than one repeated on every call."""
    owner = getattr(os, "getuid", lambda: "user")()
    folder = os.path.join(tempfile.gettempdir(), f"apersona-reminded-{owner}")
    name = hashlib.sha256(conversation.encode("utf-8")).hexdigest()
    try:
        os.makedirs(folder, mode=0o700, exist_ok=True)
        os.close(os.open(os.path.join(folder, name), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600))
    except OSError:
        return False
    return True


def _antigravity_output(fields: dict[str, object]) -> dict[str, object]:
    conversation = fields.get("conversationId")
    if not isinstance(conversation, str) or not conversation.strip():
        return {}
    if fields.get("hookEventName") != "SessionStart":
        # PreInvocation fires on every model call: remind once. The host's count decides when it sends one;
        # when it sends none, the marker does.
        invocation = fields.get("invocationNum")
        if isinstance(invocation, int) and not isinstance(invocation, bool):
            if invocation > 1:
                return {}
        elif not _first_reminder(conversation):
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
