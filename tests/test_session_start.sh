#!/usr/bin/env bash
# Exercises the real hooks.json wiring: runs the registered command string
# with sh -c, CLAUDE_PLUGIN_ROOT pointing at a path that contains a space.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
HOOKS_JSON="${HOOKS_JSON:-$ROOT/hooks/hooks.json}"

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/plugin root"
ln -s "$ROOT/hooks" "$tmp/plugin root/hooks"
plugin_root="$tmp/plugin root"

matcher="$(python3 -c '
import json, sys
print(json.load(open(sys.argv[1]))["hooks"]["SessionStart"][0]["matcher"])
' "$HOOKS_JSON")"
[ "$matcher" = "startup|resume|clear|compact|fork" ] || { echo "FAIL matcher: $matcher"; exit 1; }
echo "PASS matcher"

command="$(python3 -c '
import json, sys
print(json.load(open(sys.argv[1]))["hooks"]["SessionStart"][0]["hooks"][0]["command"])
' "$HOOKS_JSON")"

output="$(printf '%s' '{"hook_event_name":"SessionStart","source":"startup","session_id":"t"}' \
  | CLAUDE_PLUGIN_ROOT="$plugin_root" sh -c "$command")"

printf '%s' "$output" | python3 -c '
import json, sys
data = json.load(sys.stdin)
hook = data["hookSpecificOutput"]
assert hook["hookEventName"] == "SessionStart", hook
ctx = hook["additionalContext"]
assert "secure-by-design:secure-by-design" in ctx, hook
assert "Skill" in ctx, hook
print("PASS session-start output via hooks.json command")
'
