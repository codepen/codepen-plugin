---
name: choose-blocks
description: Pick and configure the Blocks (Sass, TypeScript, Babel, PostCSS, frameworks) a CodePen Pen needs through the CodePen MCP server, using list_blocks, get_block and update_pen_blocks. Use when a Pen should use a preprocessor, a framework or a Block option.
---

# Choose Blocks

Blocks are what the CodePen compiler runs on a Pen's files: Sass compiles
`.scss`, TypeScript compiles `.ts`, Babel handles JSX, PostCSS runs
Autoprefixer, and so on. Most Blocks turn on by the files you write: a
`/style.scss` brings Sass in. Options, and Blocks that are not implied by a
file extension, are set with `update_pen_blocks`.

## Steps

1. **See what exists** with `list_blocks`; **read one** with `get_block`
   (its `name`) for the extensions it handles and its options schema.
2. **Prefer the file extension** when a Block is implied by one: write
   `/style.scss` instead of adding Sass by hand.
3. **Add, remove or configure** with `update_pen_blocks`: `pen_id`, `add`
   and `remove` lists of Block names, `options` keyed by Block name with the
   values from its schema, and the `expected_version_id`. It saves a
   version and builds it like a write.
4. **Check the build** as in the fix-build skill.

## Rules

- Never hand-edit `/.codepen/pen.config.json` or a Block's config file
  through `write_files`; `update_pen_blocks` writes them in the shape the
  editor expects.
- Only options the Block's schema allows are accepted; the error names the
  field otherwise.
- Keep the Pen's stack small: one preprocessor per language, one framework.
