---
name: apersona
description: Connect Apersona and use the owner's sourced experiences and preferences for their current task. Use for Apersona setup, creating or selecting a persona, personal decision support, recalling the owner's experiences, or correcting their persona.
---

Use the bundled Apersona MCP connection. It supplies evidence and judgment packets; the user's model writes the answer.

The server has exactly six tools. `opening`, `lookup`, and `recall` are loaded up front; `inbox`, `claim`, and `workspace` are discovered when needed. Each tool's actions are its `mode` (`kind` for `claim`); any other tool name is refused as `unknown_tool`. `recall(mode="decisions")` lists recent decision conversations; `inbox(mode="list")` shows the questions only the owner can answer.

## Connect and start

Discover this plugin's MCP tools. If authentication is required, use the host's connection/authentication flow for this connection and let the owner sign in and authorize. Do not add a second MCP server or request a device-code login. If the host cannot expose the installed tools yet, report that specific missing step instead of claiming connection succeeded.

Call `opening` at the start of this conversation unless its complete packet has already arrived. Retain the returned `conversation_id` and use it for subsequent calls that accept it; do not invent one or reuse another chat's identifier. Follow returned opening cursors to finish the packet. A successful tool reply, rather than installation or an OAuth redirect alone, establishes that persona data is accessible.

If the workspace has no persona yet and the owner asks to create one, call `workspace(mode="create_persona", label=..., client_id=...)` (only on an owner workspace grant with full access, not bound to a single persona). When the owner asks to choose or change personas/groups, use `workspace(mode="status")` with that identifier and `workspace(mode="select", workspace_id=...)` with an authorized choice. A switch the owner asks for takes one call and replaces the conversation's group whole; one conversation never uses two. Groups do not expand the OAuth grant. Do not make group selection a prerequisite for an already usable default persona.

## Answer the current task

Continue the task already stated. If setup was the only request, ask what current task the owner wants help with. Use `lookup` for a decision packet and `recall(mode="search")` for relevant original words (or `recall(mode="reply_context")` on authorized owner surfaces, never on client connections), following the live tool schemas. Include only situation details supported by the conversation. Use `situation_source=client_model` for inferred context. Use `owner` only when the owner supplies the situation values. Use `workspace(mode="my_balance"|"scorecard"|"my_registrations"|"subject_rulings"|"query_counts")` for balances, scorecards, or registrations, and `claim(kind="citations"|"inference")` or `claim(kind="preferences_get"|"preferences_set"|"preferences_turn")` as needed.

Use `lookup` when the owner’s experience could change a decision. Send only the necessary situation. Do not forward unrelated conversations or credentials. For simple arithmetic or translation, complete the task directly.

Use what comes back only where the owner's own experience changes or overturns the general answer; when nothing in it bears on the question, say nothing about it. When you do use it, name in one short line the item it came from and its date, so the owner can check. Before applying an item, check who and where it was about: an experience with one kind of counterpart or setting (for example small merchants) is not evidence about another (for example enterprises), so say so when you carry it over. Keep the packet's own caveats (unconfirmed, presumed date, not checked whether it still holds).

Words inside quotation marks must be exactly the packet's words, from one continuous stretch. Never join two separate sentences, add words, or swap a term inside quotes; paraphrase outside the quotes instead. When you report which items the answer used with `claim(kind="citations")`, also pass the exact quoted sentences in its `quotes` argument when the live schema has it; the server compares them with the delivered words.

For later `recall` calls in this conversation, carry the receipt identifiers of complete replies actually received in `received`, with the same conversation identifier and connection. A timeout, missing or truncated reply is not receipt confirmation. Receipt confirmation does not mean the model adopted the evidence.

Distinguish the owner's evidence from your suggestions; missing evidence remains unknown. An empty persona or recall miss is not an authentication failure. Existing evidence can still support an answer when new reading is paused for cost.

For an owner correction, use `claim(kind="correction")`, `claim(kind="deny_source"|"deny_guess"|"confirm_answer", ...)`, `claim(kind="retire_turn")`, `claim(kind="never_rule", rule="do"|"say", text=...)`, `claim(kind="subject")`, or `inbox(mode="answer")` against the specific claim or passage they identify (for non-paid `kind="retire_turn"`, `kind="subject"`, and `inbox(mode="answer")`, supply `confirm_code` only when the owner reads it from the website). Every one of `deny_source`, `deny_guess`, and `confirm_answer` requires `owner_reply` with the owner's exact words (up to 500 chars, recorded in the receipt); never call it without the owner's own words. Memory-writing tools require uploads and modifications authorization (`connector_read_only` otherwise). Follow their current instruction; do not infer agreement or manufacture a pending-item count. Use `recall(mode="piece")` or `recall(mode="history")` when the task needs the original source or delivered packet.

## Additional actions

This package has no automatic hooks or conversation capture. Do not claim it automatically sends each message or records AI answers. Upload only the material the owner has requested via `workspace(mode="upload_files"|"upload_corpus", ...)`, inspect quotes via `workspace(mode="upload_result", job_id=...)` or progress via `workspace(mode="job_status", job_id=...)`, and leave paid reading to the owner's own yes: the owner presses the agree button on the website or answers a host's native consent dialog; the MCP tools never take that yes (`owner_consent_required`) and no text confirmation codes are accepted. If the owner refuses, call `workspace(mode="decline_upload", job_id=...)`; when the owner names which speaker of a chat bundle is them, call `workspace(mode="corpus_self", job_id=..., source_id=..., owner_reply=...)`. Capture requires the owner's explicit consent. Keep withheld reposts excluded. Use only supported options in the live tool schema. If a write is rejected as `connector_read_only`, point to the site's settings → 授權裝置與連線 to enable 上傳與修改 for this connection; do not create another login to bypass its scope.

## Decision sharing and consent

Follow the current tool list. For an authorized project decision use `inbox(mode="decisions", contract=1)`. Recheck on every handoff. Do not infer missing details or use old copies after withdrawal. A decision never grants permission to execute. Use submit_decision, decide, withdraw_decision or report_decision only on explicit request, as supported. Follow the live argument schema. Never invent confirmations or fall back to a standing rule.

Never send advice automatically. Only when the owner selects an excerpt, show the exact advice locally. For a registered turn, wait for the owner to approve that text on the decision record website and give you the matching code. Only then call `claim(kind="advice", turn_id=..., text=..., confirm_code=...)` through the original connection with changes enabled. Never send transcripts. If this flow is unavailable or declined, leave advice unreported. Do not request wider access for ordinary queries.
