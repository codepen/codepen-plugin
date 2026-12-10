---
name: create-pen
description: Turn an idea into a working CodePen Pen with the CodePen MCP server, iterate on it, check that it builds and runs, and hand back the editor link. Use when the user wants a demo, prototype, component or page made on CodePen.
---

# Create a Pen

A Pen is a frontend web project with files and assets for one or more pages.
Saved versions capture its files. Blocks process the source files into a build
output: the compiled HTML, CSS, JavaScript and assets served by previews and
deployments.

## Steps

1. **Create once.** Call `create_pen` with a fresh `idempotency_key`, a `title` and the `files`.
   Start with `/index.html`, adding `/style.css` and `/script.js` as needed.
   Write a complete HTML document with `html`, `head` and `body` tags.
   Link its stylesheets and scripts explicitly, using paths such as
   `./style.css` and `./script.js`. Creates are a small daily allowance; writes are not,
   so keep editing the same Pen. On a lost response, retry the identical call
   with the same key; inspect any resource_id returned by an interrupted operation.
2. **Iterate on that Pen.** Read the affected source files with `read_files`
   at the final saved version. Use `write_files` or `edit_files` with the
   Pen's `pen_id` and `expected_version_id` set to the version you read.
   On `CONFLICT`, reread the affected files at the head and reapply your changes
   against that version. Send only the files that change; a file with `delete: true` is
   removed. Each write saves a version and builds it.
3. **Check the build.** While `build.terminal` is false, poll `get_build`
   using `build.operation_id` and `wait_seconds`. Once terminal, use its
   `version_id` for subsequent reads and writes. Fix `build.diagnostics` until
   `build.status` is `Success`. Apply `build.patches` yourself only on a terminal
   `Canceled` build.
4. **Verify the successful build** with `preview_pen`, the final `version_id`
   and `capture: ["Console", "Screenshot"]`. Check runtime errors, failed requests
   and appearance; fix problems on the same Pen. Use `path` for a page other than `/`.
5. **Finish with the editor URL** from the Pen's `urls.editor`, and the
   signed preview URL from `get_preview_url` with that `version_id` when the user wants to see it running
   without the editor. Deploying a saved version with `deploy_pen` requires PRO;
   a Pen with `auto_deploy` enabled publishes successful saves.

## Rules

- Use the Pen's real ids from the answers; never invent one.
- Keep titles short and descriptions one sentence; tags are optional.
- `get_profile` reports the connected account's plan, scopes, allowances and
  `features`: deployment, uploads, collaborators and the Pen file allowance.
  Check plan eligibility separately from granted scopes. `features.pen_files`
  explains the count; Pen/package/Block configuration does not consume it.
  Omitted access uses the account's default; set `access` when the user specifies it.
  For a plan refusal, explain the requirement and offer `upgrade_url`.
  After the user upgrades, refresh `get_profile` and retry the requested action.
- Do not paste the user's secrets into a Pen: Pens are web pages.
- Binary files (images, fonts) go through `create_asset_upload`; a chat
  client without HTTP access sends text files only and links images by URL.
