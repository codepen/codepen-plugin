# CodePen plugin

The CodePen plugin connects Claude (Claude Code, claude.ai, Cowork), ChatGPT
and Codex to the [CodePen MCP server](https://mcp.codepen.io/mcp) and
teaches them how to work with Pens through three skills: `create-pen`,
`fix-build` and `choose-blocks`. The server creates, changes, builds,
previews and deploys Pens in your own CodePen account.

The published copy of this directory is the public repo
`codepen/codepen-plugin`; the source of truth is
`cpgo/cpengine/mcp/plugin` in CodePen's monorepo, so edit it there and copy
it over on release.

## Install

Claude Code (also registers the repo as its own marketplace):

```bash
claude plugin marketplace add codepen/codepen-plugin
claude plugin install codepen@codepen
```

Codex and ChatGPT (then install "CodePen" from the Plugins directory):

```bash
codex plugin marketplace add codepen/codepen-plugin
```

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

- `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`: Claude's
  manifest and the marketplace entry.
- `.mcp.json`: the server for Claude (`type: http`).
- `plugin.json` and `mcp.json`: OpenAI's manifest and server declaration
  (`type: streamable-http`). Both vendors' files are here because OpenAI's
  conversion of a Claude plugin drops `.mcp.json`.
- `skills/*/SKILL.md`: the shared skills.
- `.claude-plugin/icon.png`: the icon, where the Claude directory looks for it; OpenAI's manifest points at the same file.

## Release checklist

1. Raise `version` in `.claude-plugin/plugin.json` and `plugin.json`
   together, and `mcp.Version` plus `registry/server.json` in the server
   when the tool list changed.
2. `claude plugin validate .` passes.
3. Copy the directory to `codepen/codepen-plugin`, commit, tag `v<version>`.
4. `claude plugin marketplace update codepen` on a machine with it installed
   and run each skill once against production.
5. Resubmit the listings when manifests or skills changed.
