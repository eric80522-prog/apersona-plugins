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
    "do not fetch it again. With no persona, continue the task using what is known. Create one only on "
    "the owner's explicit request with permission to do so. Answer simple arithmetic or translation directly. "
    "When personal experience could change a decision, use `lookup` to weigh the trade-off. "
    'Use `recall(mode="search")` only for sourced '
    "original words, quoted verbatim and never paraphrased inside quotation marks; `workspace` is for "
    "personas, uploads, balance and scorecard, following the live schemas. Acknowledge only complete `recall` receipts "
    "actually received through this connection. "
    "This is tool guidance, not the owner's opening packet or a capture record."
)


def _first_reminder(conversation: str) -> bool | None:
    """Whether this is the conversation's first reminder: an empty marker file named by the id's hash records it.
    True when this call made the marker, False when it was already there, None when it cannot be written."""
    owner = getattr(os, "getuid", lambda: "user")()
    folder = os.path.join(tempfile.gettempdir(), f"apersona-reminded-{owner}")
    name = hashlib.sha256(conversation.encode("utf-8")).hexdigest()
    try:
        os.makedirs(folder, mode=0o700, exist_ok=True)
    except OSError:
        return None
    try:
        os.close(os.open(os.path.join(folder, name), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600))
    except FileExistsError:
        return False
    except OSError:
        return None
    return True


def _antigravity_output(fields: dict[str, object]) -> dict[str, object]:
    """One reminder a conversation. SessionStart and the first PreInvocation both arrive as it starts, in the same
    turn: whichever comes first reminds and the marker silences the other. PreInvocation fires on every model call,
    so a later call (`invocationNum` over 1) is quiet without a look at the marker. When the marker cannot be written,
    SessionStart, which fires once by itself, still reminds; PreInvocation does not, since it would remind on every
    call."""
    conversation = fields.get("conversationId")
    if not isinstance(conversation, str) or not conversation.strip():
        return {}
    invocation = fields.get("invocationNum")
    if isinstance(invocation, int) and not isinstance(invocation, bool) and invocation > 1:
        return {}
    first = _first_reminder(conversation)
    if first or (first is None and fields.get("hookEventName") == "SessionStart"):
        return {"injectSteps": [{"systemMessage": {"systemMessage": REMINDER}}]}
    return {}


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
