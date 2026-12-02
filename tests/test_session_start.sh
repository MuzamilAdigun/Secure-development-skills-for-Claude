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

# Negative test: the hook output is fixed. Shell syntax in stdin or in the
# environment is neither executed nor echoed.
hostile="$(printf '%s' '{"source":"$(echo INJECTED)`echo INJECTED`","session_id":"\"; echo INJECTED #"}' \
  | CLAUDE_PLUGIN_ROOT="$plugin_root" INJECT='$(echo INJECTED)' sh -c "$command" '$(echo INJECTED)')"
[ "$hostile" = "$output" ] || { echo "FAIL hook output depends on stdin, arguments or environment"; exit 1; }
case "$hostile" in *INJECTED*) echo "FAIL hook echoed its input"; exit 1 ;; esac
echo "PASS hook output is fixed whatever the input"
