---
name: edit-form
description: Change questions, design, wording or settings on an existing Jotform in ChatGPT, including edits based on a PDF, DOCX or image.
---

# Change an existing form

Use this plugin's `jotform` connection. Use the selected form ID from the conversation or the user's form link. Otherwise call `search` with `product_type=["form"]` and the title words in `filter.title_filter`. If matches are ambiguous, ask the user to select one. Never create a replacement.

Call `edit_form` with `form_id` and a concise natural-language `description`. Include the user's preservation rules. For a styling-only edit, keep all questions and their order. Avoid internal control names. If a document drives the change, call `upload_file` with the ChatGPT attachment first, or without a file to open the upload card. Wait for the upload result, then pass its file object unchanged as `document_file`. Omit this field otherwise.

Check the response for errors first. If the form is protected, report that no edit was made and offer the returned builder link. Do not fetch or preview protected content.

A pending edit can return a valid URL. If the message or status says processing, call `fetch` with `id` set to the operation's returned form ID. Keep the source ID for user-facing links. Follow `metadata.build_status` with one read at a time, waiting `metadata.poll_after_seconds` while processing. Zero allows an immediate read. Stop if the timing is missing, the read fails or the outcome is unknown. Never repeat an edit to poll.

For `awaiting_confirmation`, present the returned question and `metadata.confirmation.choices` and wait. For a failed edit, explain any incomplete work. On completion, summarize the verified changes alongside the widget. Preserve draft and publishing instructions. A saved draft does not mean the live form changed.
