# Form Creator for OpenAI

The package lives in [integrations/chatgpt/form-creator](../integrations/chatgpt/form-creator/). Its manifest, skills, assets and version belong to this plugin. Form Creator and Jotform in ChatGPT share the same [MCP server](../integrations/chatgpt/form-creator/mcp.json). The server provides the tool list dynamically.

Before submission, compare both connections using the same account, workspace and OAuth scopes. Check every page of `tools/list` for matching names, schemas and annotations. Account features can affect the results.

## Test locally

From the repository root, install the development package in a temporary Codex home.

```sh
export CODEX_HOME="$(mktemp -d)"
codex plugin marketplace add "$PWD"
codex plugin add form-creator@jotform-plugins
codex plugin list --marketplace jotform-plugins --json
```

Check that Form Creator is enabled. In the plugin details, look for the Jotform connection and eight skills. Sign in with a test account before testing real workflows. Keep the account credentials out of the repository.

## Build the portal ZIP

```sh
python3 scripts/test_package_form_creator.py
python3 scripts/package_form_creator.py --output ../form-creator-openai.zip
```

The local package uses OAuth discovery. The builder adds [explicit OAuth endpoints](form-creator-oauth.json) to the archived MCP server entry. It leaves the development files unchanged. Codex CLI 0.172.0-alpha.2 skips the server when it sees that submission extension. Use the source directory for local tests and the generated ZIP for portal upload.

Check the endpoints against [OAuth discovery](https://mcp.jotform.com/.well-known/oauth-authorization-server) and the [protected resource](https://mcp.jotform.com/.well-known/oauth-protected-resource/chatgpt-v6-app). The full scope permits form creation and editing. Never include a client secret.

## Review walkthrough

Use the prompts under `extensions.com.openai.review.test_cases` in [plugin.json](../integrations/chatgpt/form-creator/plugin.json). Prepare a single editable form called Reviewer Feedback with a rating question and three sample answers of 5, 4 and 3.

1. Create Workshop RSVP. Show the completed form and both required fields.
2. Add an optional phone field to Reviewer Feedback. Preview the form and verify the existing question is intact.
3. Create the water cycle quiz and verify its difficulty and five questions.
4. Ask for the mean rating. Check that the answer is 4 across three responses.
5. Try each negative prompt and check that the plugin makes no changes.
6. Test an attachment separately. Show the upload card, choose a sample registration sheet and verify that the new fields match it. Test a document-based edit as well.

Record the actual session without credentials or personal data. Verify playback as a reviewer. Put the accessible recording URL in `extensions.com.openai.review.demo_recording_url` and rebuild, or add it in the portal. Supply reviewer access only through secure portal fields. Connect OAuth, run the review cases and check the tool annotations on the saved draft before submitting.

[Package format](https://developers.openai.com/plugins/build/plugins) · [Submission guide](https://developers.openai.com/plugins/deploy/submission)
