---
name: apersona
description: Use Apersona to create or connect a persona, recall experiences, apply preferences to decisions, record owner corrections or denials, upload material and confirm or decline reading, or turn the integration on or off.
---

Use the MCP connection bundled with this Antigravity plugin. Its eager tools are `opening`, `lookup`, and `recall`; other tools follow the live schemas. If authentication is required, ask the owner to authenticate this server under Customizations → Installed → MCP Servers. Do not request an API key or create a second connection.

The server has exactly six tools. `opening`, `lookup`, and `recall` are loaded up front; `inbox`, `claim`, and `workspace` are discovered when needed. Each tool's actions are its `mode` (`kind` for `claim`); any other tool name is refused as `unknown_tool`. `recall(mode="decisions")` lists recent decision conversations; `inbox(mode="list")` shows the questions only the owner can answer.

## Connect, start, and create persona

Call `opening` once for this chat unless a complete opening packet has already arrived, and follow any returned cursor until complete. Keep its returned `conversation_id` for later calls; never invent an identifier. Installation and OAuth alone do not prove access: confirm a successful opening reply. An empty persona is not an authentication error.

If the workspace has no persona yet and the owner asks to create one, call `workspace(mode="create_persona", label=..., client_id=...)` (only on an owner workspace grant with full access, not bound to a single persona). To inspect or switch groups/personas at the owner's request, use `workspace(mode="status")` and `workspace(mode="select", workspace_id=...)`: the owner's request is the consent, one call switches the whole group, and one conversation never uses two. A usable default persona needs no group setup.

## Decisions, sourced words, and reviews

Continue the owner's actual task. Use `lookup` for a decision packet (`situation_source="client_model"` for inferred context; `"owner"` only for what the owner explicitly stated). Use `recall(mode="search", ...)` for sourced original words; use `recall(mode="reply_context", ...)` only on owner/authorized surfaces when preparing wording in the owner's voice (never for third-party client connections).

Use `lookup` when the owner’s experience could change a decision. Send only the necessary situation. Do not forward unrelated conversations or credentials. For simple arithmetic or translation, complete the task directly.

Use what comes back only where the owner's own experience changes or overturns the general answer; when nothing in it bears on the question, say nothing about it. When you do use it, name in one short line the item it came from and its date, so the owner can check. Before applying an item, check who and where it was about: an experience with one kind of counterpart or setting (for example small merchants) is not evidence about another (for example enterprises), so say so when you carry it over. Keep the packet's own caveats (unconfirmed, presumed date, not checked whether it still holds).

Words inside quotation marks must be exactly the packet's words, from one continuous stretch. Never join two separate sentences, add words, or swap a term inside quotes; paraphrase outside the quotes instead. When you report which items the answer used with `claim(kind="citations")`, also pass the exact quoted sentences in its `quotes` argument when the live schema has it; the server compares them with the delivered words.

On later `recall` calls, return only receipt identifiers from complete replies actually received through this same connection in `received`, retaining `conversation_id`. Missing, truncated, or timed-out replies are not acknowledged. Receipt is not evidence of adoption. Missing evidence remains unknown.

For original source passages or past delivered packets, use `recall(mode="piece", ...)` or `recall(mode="history", ...)`. To check balances, scorecards, registrations, subject rulings, or query counts, call `workspace(mode="my_balance"|"scorecard"|"my_registrations"|"subject_rulings"|"query_counts")`. Use `claim(kind="citations"|"inference")` when citing or auditing reasoning, and `claim(kind="preferences_get"|"preferences_set"|"preferences_turn")` for reply style rules. Use `workspace(mode="whole_get"|"whole_version"|"whole_report")` only when the live schema lists those modes (an app staff approved).

## Corrections, denials, and rules

When the owner corrects a judgment ("that is not me" or "I would not do that"), call `claim` with `kind="correction"`, their own words in `text`, and the applicable `stake` from the live schema; to withdraw a correction at their request, pass its returned number in `withdraws` and their words in `text`. To mark a delivered reply/source inaccurate or confirm a line right, use `claim(kind="deny_source"|"deny_guess"|"confirm_answer", ...)`: `deny_source`, `deny_guess`, and `confirm_answer` all require `owner_reply` with the owner's exact words (up to 500 chars, recorded in the receipt); never call `confirm_answer` to mark a line right without the owner's own words in `owner_reply`. Use `claim(kind="retire_turn"|"never_rule"|"subject")` and `inbox(mode="answer")` following the live schemas (`kind="retire_turn"`, `kind="subject"`, and `inbox(mode="answer")` are non-paid two-step actions that still use `owner_reply` + `confirm_code`); `kind="never_rule"` takes `rule="do"|"say"` and the owner's words in `text`. Memory-writing tools are blocked on read-only connections (`connector_read_only`) until the owner enables uploads and modifications in the site's settings.

## Material upload and reading approval

These packages do not automatically capture messages or AI answers. Upload only the files the owner requested with `workspace(mode="upload_files", files=[...])` (or `mode="upload_corpus"` for case-study corpus uploads). Uploading prepares material; it does not authorize reading. Keep withheld reposts excluded. Use only supported options in the live tool schema. Show the returned file results, estimate or free allowance, and exact consent question. Use `workspace(mode="upload_result", job_id=...)` to view a batch quote, and `workspace(mode="job_status", job_id=...)` to check reading progress.

Never agree on the owner's behalf: silence is neither consent nor refusal. Paid reading is agreed only by the owner pressing the agree button on the website or in a host's native consent dialog; the MCP tools never take that yes (a paid-agree call is refused with `owner_consent_required`), and no text confirmation codes are accepted. If the owner refuses, call `workspace(mode="decline_upload", job_id=...)`. When the owner names which speaker of a chat bundle is them, call `workspace(mode="corpus_self", job_id=..., source_id=..., owner_reply=...)` with their exact words. A `connector_read_only` rejection means the owner must enable uploads and modifications for this connection in the site's settings; do not create another login to bypass it.

## Decision sharing and consent

Follow the current tool list. For an authorized project decision use `inbox(mode="decisions", contract=1)`. Recheck on every handoff. Do not infer missing details or use old copies after withdrawal. A decision never grants permission to execute. Use submit_decision, decide, withdraw_decision or report_decision only on explicit request, as supported. Follow the live argument schema. Never invent confirmations or fall back to a standing rule.

Never send advice automatically. Only when the owner selects an excerpt, show the exact advice locally. For a registered turn, wait for the owner to approve that text on the decision record website and give you the matching code. Only then call `claim(kind="advice", turn_id=..., text=..., confirm_code=...)` through the original connection with changes enabled. Never send transcripts. If this flow is unavailable or declined, leave advice unreported. Do not request wider access for ordinary queries.

## Manage or switch site

To turn this integration off or on, use Antigravity native plugin management under Customizations → Installed; use the same host management to remove it, and revoke OAuth separately in the site's authorized connections settings. For staging or local server testing, run `python3 scripts/set_site.py <url>` (and `--reset` to return to production).
