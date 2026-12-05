"""Antigravity guidance only: no network, credentials, transcript reads or capture."""

from __future__ import annotations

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


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except INPUT_ERRORS:
        print("{}")
        return
    if not isinstance(payload, dict):
        print("{}")
        return
    fields = cast("dict[str, object]", payload)
    conversation = fields.get("conversationId")
    if not isinstance(conversation, str) or not conversation.strip():
        print("{}")
        return
    event = fields.get("hookEventName")
    invocation = fields.get("invocationNum")
    if event != "SessionStart" and isinstance(invocation, int) and not isinstance(invocation, bool) and invocation > 1:
        print("{}")
        return
    print(json.dumps({"injectSteps": [{"systemMessage": {"systemMessage": REMINDER}}]}))


if __name__ == "__main__":
    main()
