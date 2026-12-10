---
name: fix-build
description: Diagnose and fix a failing CodePen Pen build or a runtime error through the CodePen MCP server, reading only the files the diagnostics name and writing the fix against the expected version. Use when a Pen's build fails, shows diagnostics, or the preview throws.
---

# Fix a build

## Steps

1. **Read the diagnostics.** They are in the last write's answer under
   `build.diagnostics`, or from `get_build` with `build.operation_id`.
   Poll while `terminal` is false; the server may be applying patches. Once
   terminal, use `version_id` for subsequent reads and previews. Each diagnostic has a
   `type`, a `message`, a `path` and a `range`.
2. **Read only the files they name** with `read_files` (`pen_id` and
   `paths` and the terminal build's `version_id`). Do not read the whole Pen to fix one file.
3. **Write the fix** with `write_files`: the `pen_id`, the changed files,
   and the `expected_version_id` from the version returned by `read_files`. Send
   full file contents; the server saves one new version from them.
4. **Re-check** the answer's `build.status` and `build.diagnostics`, then
   `preview_pen` with `capture: ["Console"]` and the terminal build's `version_id` for what the page
   throws at runtime (`console.errors`, `console.failed_requests`, and `console.error` entries).
5. Stop when the build is `Success` and the console is clean, and say what
   was wrong.

## When the write is refused with CONFLICT

The Pen moved on since the version you expected: someone saved in the
editor, or an earlier write of yours landed. The error carries
`expected_version_id` and `head_version_id`. Call `get_pen`, read the files
you are changing again from the current version, reapply the fix, and write
with the current version id. Never write without `expected_version_id` to
get past a conflict: that is how two writers overwrite each other.

## Rules

- Apply `build.patches` only when `terminal` is true and status is `Canceled`.
  With `terminal` false, keep polling the same operation; automatic convergence
  already owns those patches.
- Diagnostics from a Block (Sass, TypeScript) name the file the Block
  processed; fix the source file, not the output.
- Do not create a new Pen to escape a broken one.
