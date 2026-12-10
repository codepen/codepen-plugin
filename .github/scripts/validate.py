#!/usr/bin/env python3
"""What every plugin in this repo must get right, whatever changed.

Run from the repo root: python3 .github/scripts/validate.py
"""
import json
import pathlib
import re
import sys

SERVER_URL = "https://mcp.codepen.io/mcp"
PLUGINS = {
    # folder: (manifest, MCP config)
    "claude": ("claude/.claude-plugin/plugin.json", "claude/.mcp.json"),
    "openai": ("openai/plugin.json", "openai/mcp.json"),
}
errors = []


def load(path):
    try:
        return json.loads(pathlib.Path(path).read_text())
    except (OSError, ValueError) as err:
        errors.append(f"{path}: {err}")
        return {}


# Every JSON file parses, including ones this script does not know about.
for path in pathlib.Path(".").rglob("*.json"):
    if ".git" not in path.parts:
        load(path)

for folder, (manifest_path, mcp_path) in PLUGINS.items():
    manifest = load(manifest_path)
    if manifest.get("name") != "codepen":
        errors.append(f'{manifest_path}: "name" must be "codepen"')
    if not re.fullmatch(r"\d+\.\d+\.\d+", str(manifest.get("version", ""))):
        errors.append(f'{manifest_path}: "version" must be MAJOR.MINOR.PATCH')
    if not manifest.get("description"):
        errors.append(f'{manifest_path}: "description" is missing')

    url = load(mcp_path).get("mcpServers", {}).get("codepen", {}).get("url")
    if url != SERVER_URL:
        errors.append(f"{mcp_path}: the codepen server URL must be {SERVER_URL}, found {url}")

    skills = sorted(pathlib.Path(folder, "skills").glob("*/"))
    if not skills:
        errors.append(f"{folder}/skills: no skills found")
    for skill in skills:
        file = skill / "SKILL.md"
        text = file.read_text() if file.exists() else ""
        front = re.match(r"---\n(.*?)\n---\n", text, re.S)
        if not front:
            errors.append(f"{file}: missing, or has no frontmatter")
            continue
        if not re.search(rf"^name: {re.escape(skill.name)}$", front.group(1), re.M):
            errors.append(f"{file}: frontmatter name must be {skill.name}")
        if not re.search(r"^description: \S", front.group(1), re.M):
            errors.append(f"{file}: frontmatter description is missing")

# The release checklist's rule: both plugins ship the same skills.
def tree(folder):
    root = pathlib.Path(folder, "skills")
    return {str(p.relative_to(root)): p.read_bytes() for p in root.rglob("*") if p.is_file()}


claude_skills, openai_skills = tree("claude"), tree("openai")
for name in sorted(set(claude_skills) | set(openai_skills)):
    if claude_skills.get(name) != openai_skills.get(name):
        errors.append(f"skills/{name} differs between claude/ and openai/ (diff -r claude/skills openai/skills)")

marketplace = load(".claude-plugin/marketplace.json")
for plugin in marketplace.get("plugins", []):
    source = plugin.get("source", "")
    if not pathlib.Path(source, ".claude-plugin", "plugin.json").exists():
        errors.append(f".claude-plugin/marketplace.json: source {source} has no .claude-plugin/plugin.json")
if not marketplace.get("plugins"):
    errors.append(".claude-plugin/marketplace.json: lists no plugins")

for error in errors:
    print(f"::error::{error}")
print("ok" if not errors else f"{len(errors)} problem(s)")
sys.exit(1 if errors else 0)
