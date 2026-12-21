---
name: share-form
description: Get a respondent link, embed code or QR code for a Jotform, or assign a form to an explicit recipient.
---

# Share a form

Use this plugin's `jotform` tools. Resolve a title with `search` restricted to `product_type=["form"]` unless the form is already selected. Clarify ambiguous matches.

- For a link, use the verified respondent URL from the result or `fetch` by ID. Respect draft and access restrictions. Keep the edit link private.
- For an embed, call `get_embed_code` with `form_id` and return the supplied code.
- For a respondent QR code, call `generate_qr_code` with `product_type="form"`, `asset_id` and `view_only=true`.
- Only when the user explicitly requests assignment by email, call `assign_form` with `form_id` and the specified `assignee_email`. Ask for a missing recipient. Use the user's message if supplied. A request for a share link alone never authorizes an email.

Only report delivery or publication if the service confirms it. Do not retry an ambiguous send.
