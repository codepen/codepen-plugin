#!/usr/bin/env bash
# A plugin whose folder changed since BASE must carry a higher version than
# BASE's: an installed plugin only updates when its version changes.
# Usage: check-version-bump.sh <base ref>, e.g. origin/main
set -euo pipefail

base=$(git merge-base "$1" HEAD)
failed=0

check() {
  local folder=$1 manifest=$2
  if git diff --quiet "$base" HEAD -- "$folder"; then
    echo "ok: $folder is unchanged"
    return
  fi
  local old new
  # A folder that is new in this change has no version to compare with.
  old=$(git show "$base:$manifest" 2>/dev/null | jq -r .version || true)
  new=$(jq -r .version "$manifest")
  if [ -z "$old" ]; then
    echo "ok: $folder is new at $new"
  elif [ "$old" != "$new" ] && [ "$(printf '%s\n%s\n' "$old" "$new" | sort -V | tail -n1)" = "$new" ]; then
    echo "ok: $folder changed and its version went $old -> $new"
  else
    echo "::error file=$manifest::$folder changed but its version is still $old (found $new). Raise \"version\" in $manifest."
    failed=1
  fi
}

check claude claude/.claude-plugin/plugin.json
check openai openai/plugin.json
exit $failed
