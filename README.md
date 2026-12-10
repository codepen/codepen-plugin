# CodePen plugin

The CodePen plugin connects Claude (Claude Code, claude.ai, Cowork), ChatGPT
and Codex to the [CodePen MCP server](https://mcp.codepen.io/mcp) and
teaches them how to work with Pens through three skills: `create-pen`,
`fix-build` and `choose-blocks`. The server creates, changes, builds,
previews and deploys Pens in your own CodePen account.

This repo is the plugin's only source.

## Install

Claude Code (also registers the repo as its own marketplace):

```bash
claude plugin marketplace add codepen/codepen-plugin
claude plugin install codepen@codepen
```

ChatGPT and Codex: install "CodePen" from the Plugins directory.

Without a plugin, any MCP client connects to the server directly, then
signs in:

```bash
claude mcp add --transport http --scope user codepen https://mcp.codepen.io/mcp && claude mcp login codepen
codex mcp add codepen --url https://mcp.codepen.io/mcp && codex mcp login codepen
pi mcp add codepen --url https://mcp.codepen.io/mcp && pi mcp login codepen
```

Signing in opens the browser: the server asks for your CodePen account and
shows what the application may do. API keys work too; the
[MCP guide](https://blog.codepen.io/docs/mcp/) has Cursor, VS Code, the
hosted Claude and ChatGPT, and the key variants.

## What this plugin runs, sends and fetches

- It runs no local code: no hooks, no scripts, no local MCP server.
- It declares one remote MCP server, `https://mcp.codepen.io/mcp`, run by
  CodePen. Claude connects to it after you sign in to CodePen (OAuth) and sends
  it the tool calls you approve: Pen files, settings and Assets you ask it to
  create, read or change. Requests go nowhere else.
- The three skills are Markdown instructions for Claude. They fetch nothing
  and contain no credentials.

## Layout

Each vendor gets its own folder, because Claude's plugin directory refuses
another tool's MCP server list that declares OAuth, which OpenAI's requires.

- `.claude-plugin/marketplace.json`: the marketplace entry, pointing at
  `claude/`.
- `claude/`: the Claude plugin, the folder submitted to Claude's directory.
  `.claude-plugin/plugin.json` (manifest and listing icon), `.mcp.json`
  (`type: http`) and `skills/`.
- `openai/`: the ChatGPT and Codex plugin, zipped for OpenAI's portal.
  `plugin.json` (manifest, listing, review test cases), `mcp.json`
  (`type: streamable-http`, OAuth with a Client ID Metadata Document),
  `assets/` and `skills/`.
- The two `skills/` folders are identical copies: change both.

## Release checklist

1. Raise `version` in `claude/.claude-plugin/plugin.json` and
   `openai/plugin.json` together, and `mcp.Version` plus `registry/server.json` in the server
   when the tool list changed.
2. `diff -r claude/skills openai/skills` prints nothing, and
   `claude plugin validate claude` passes.
3. Commit and tag `v<version>`. For OpenAI, zip the contents of `openai/`
   (`cd openai && zip -r ../codepen-openai.zip .`) and upload it.
4. `claude plugin marketplace update codepen` on a machine with it installed
   and run each skill once against production.
5. Resubmit the listings when manifests or skills changed.

## Checks

Every pull request runs three checks (`.github/workflows/ci.yml`):

- **Lint Typos**: spelling, with exceptions in `_typos.toml`.
- **Validate plugins**: every JSON file parses, both plugins point at
  `https://mcp.codepen.io/mcp`, each skill's frontmatter names its folder, and
  `claude/skills` matches `openai/skills`.
  Run it yourself with `python3 .github/scripts/validate.py`.
- **Version bump**: a change under `claude/` or `openai/` must raise that
  plugin's `version`, because an installed plugin only updates when its
  version changes. Run it yourself with
  `.github/scripts/check-version-bump.sh origin/main`.
