---
name: apersona
description: Connect Apersona and use the owner's sourced experiences and preferences for their current task. Use for Apersona setup, creating or selecting a persona, personal decision support, recalling the owner's experiences, or correcting their persona.
---

Use the bundled Apersona MCP connection. It supplies evidence and judgment packets; the user's model writes the answer.

## Connect and start

Discover this plugin's MCP tools. If authentication is required, use the host's connection/authentication flow for this connection and let the owner sign in and authorize. Do not add a second MCP server or request a device-code login. If the host cannot expose the installed tools yet, report that specific missing step instead of claiming connection succeeded.

Call `opening` at the start of this conversation unless its complete packet has already arrived. Retain the returned `conversation_id` and use it for subsequent calls that accept it; do not invent one or reuse another chat's identifier. Follow returned opening cursors to finish the packet. A successful tool reply, rather than installation or an OAuth redirect alone, establishes that persona data is accessible.

If the account has no persona yet, call `group(mode="create_persona", label=..., client_id=...)` (only on an owner account with full access, not bound to a single persona). When the owner asks to choose or change personas/groups, use `group(mode="status")` with that identifier and `group(mode="select", group_id=...)` with an authorized choice. A switch the owner asks for takes one call and replaces the conversation's group whole; one conversation never uses two. Groups do not expand the OAuth grant. Do not make group selection a prerequisite for an already usable default persona.

## Answer the current task

Continue the task already stated. If setup was the only request, ask what current task the owner wants help with. Use `lookup` for a decision packet and `recall(mode="search")` for relevant original words (or `recall(mode="reply_context")` on authorized owner surfaces, never on client connections), following the live tool schemas. Include only situation details supported by the conversation. Use `situation_source=client_model` for inferred context. Use `owner` only when the owner supplies the situation values. Use `review(mode="my_balance"|"scorecard"|"my_registrations"|"subject_rulings"|"maybe_pool"|"query_counts")` for balances, scorecards, or pools, and `answer_citations(mode="citations"|"inference")` or `reply_preferences(mode="get"|"configure"|"for_turn")` as needed.

Call `lookup` first, without being asked, whenever the owner is weighing options, judging a plan or someone else's advice, making a trade-off, or preparing what to say to another person, even if they did not mention their memory or Apersona. `recall(mode="search")` only fetches sourced original words; it is not a judgment and does not replace `lookup`.

Use what comes back only where the owner's own experience changes or overturns the general answer; when nothing in it bears on the question, say nothing about it. When you do use it, name in one short line the item it came from and its date, so the owner can check. Before applying an item, check who and where it was about: an experience with one kind of counterpart or setting (for example small merchants) is not evidence about another (for example enterprises), so say so when you carry it over. Keep the packet's own caveats (unconfirmed, presumed date, not checked whether it still holds).

Words inside quotation marks must be exactly the packet's words, from one continuous stretch. Never join two separate sentences, add words, or swap a term inside quotes; paraphrase outside the quotes instead. When you report which items the answer used with `answer_citations`, also pass the exact quoted sentences in its `quotes` argument when the live schema has it; the server compares them with the delivered words.

For later `recall` calls in this conversation, carry the receipt identifiers of complete replies actually received in `received`, with the same conversation identifier and connection. A timeout, missing or truncated reply is not receipt confirmation. Receipt confirmation does not mean the model adopted the evidence.

Distinguish the owner's evidence from your suggestions; missing evidence remains unknown. An empty persona or recall miss is not an authentication failure. Existing evidence can still support an answer when new reading is paused for cost.

For an owner correction, use `claim`, `deny_answer(mode="source"|"guess"|"confirm", ...)`, `retire_turn`, `never_rule`, `rule_subject`, or `answer_inbox` against the specific claim or passage they identify (for non-paid `retire_turn`, `rule_subject`, and `answer_inbox`, supply `confirm_code` only when the owner reads it from the website). `deny_answer` in every mode (`source`, `guess`, and `confirm`) requires `owner_reply` with the owner's exact words (up to 500 chars, recorded in the receipt); never call it without the owner's own words. Memory-writing tools require uploads and modifications authorization (`connector_read_only` otherwise). Follow their current instruction; do not infer agreement or manufacture a pending-item count. Use `source(mode="piece")` or `source(mode="history")` when the task needs the original source or delivered packet.

## Additional actions

This package has no automatic hooks or conversation capture. Do not claim it automatically sends each message or records AI answers. Upload only the material the owner has requested via `upload_files(mode="files"|"corpus", ...)`, inspect quotes via `job(mode="upload_result", job_id=...)` or progress via `job(mode="status", job_id=...)`, and obtain the owner's explicit spending agreement (via host form elicitation or by pressing the agree button on the website; no text confirmation codes for paid reading) before calling `answer_upload(mode="agree_upload"|"decline_upload"|"agree_corpus"|"corpus_self", ...)`. Capture requires the owner's explicit consent. When the returned file results list parts left out as reposts (轉貼; each with its position, opening words and a `key`), show them to the owner. Only for the parts the owner confirms they wrote themselves, send the same file again with `include_repost=[<key>, ...]`; never bring a part back on your own guess. Parts not named stay unread. If a write is rejected as `connector_read_only`, point to the site's settings → 授權裝置與連線 to enable 上傳與修改 for this connection; do not create another login to bypass its scope.

For an owner-authorized continuing document or dialogue index, call `upload_files` with a fixed `source_id`, `source_author`, `group_id` and filename. Set `workdoc_only=true` for dialogue indexing. Show the first returned consent sentence and obtain explicit agreement once. Keep that upload `job_id` as `source_grant` for later versions within the same scope. Preserve distinct repeated messages and their locations. A `source_denied` response ends continuation under that grant. Taking back the source through the site withdraws its versions. Paid case reading follows its separate cost authorization.
