---
name: create-form
description: Create a new Jotform survey, application, RSVP or registration form from a description or attachment in ChatGPT. Also use for copying a Jotform or importing a public Google Form.
---

# Create a form in ChatGPT

Use the tools on this plugin's `jotform` connection. Follow the current input schema. If access is missing, use the ChatGPT sign-in flow. Never ask for a token in chat.

## Choose one operation

- For a new form, call `create_form` once. Put the user's title, questions, required fields, language and design constraints in `description`. Use `workspace_type="personal"` and `team_id=""` by default. Resolve a named team with `get_teams` and use its numeric ID as a string with `workspace_type="team"`. Clarify ambiguous teams.
- To duplicate an existing Jotform, pass its verified form URL as `form_url` to `clone_form`. When necessary, find it with `search` and `product_type=["form"]`. For a public Google Forms respondent or forms.gle link, use `import_form_from_url` with `url`. Import only the structure. Apply any requested edits to the new ID.
- Use `create_quiz` for scored assessments and `edit_form` for changes to an existing form.

If the user also requests another Jotform action, use the matching tool advertised by this connection. For example, use `create_workflow` for a requested approval workflow after verifying the new form ID. Check the live schema and only perform the steps the user requested.

## Attachments

For a PDF, DOCX or image, give the selected ChatGPT attachment to `upload_file` first. ChatGPT supplies the file reference. If the user hasn't selected a file, call `upload_file` without arguments to open the upload card and wait for the selection. Never invent a download URL.

Pass the returned file object (`url`, `name`, `mime_type`) as `document_file` to `create_form`. Include only the user's additional instructions in `description`. Omit the file field for text-only requests. Do not transcribe the attachment or silently create a generic form after upload failure. If the user explicitly wants the original layout preserved as a Smart PDF, use `create_smart_pdf_form` with the uploaded object in `file` instead.

## Verify the result

Read `is_success`, `error`, `message` and `data.related_asset`. A widget can appear before the form is ready. For an `in_progress` URL or pending build, call `fetch` with `id` set to the returned `asset_id`. Keep one request in flight. Never repeat a write to check progress.

- While `metadata.build_status` is `processing`, wait `metadata.poll_after_seconds` between reads. Zero means fetch immediately. Without an ID or retry timing, report the pending state.
- On `awaiting_confirmation`, show the question and choices and wait. On failure or timeout, report the known state and stop.
- For a confirmed result, identify the form and keep the returned Edit and Share links. Preserve any draft or Go Live instructions. Never invent links or claim a draft is public.
