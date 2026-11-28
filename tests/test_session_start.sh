#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

output="$("$ROOT/hooks/session-start.sh")"
printf '%s' "$output" | python3 -c '
import json, sys
data = json.load(sys.stdin)
hook = data["hookSpecificOutput"]
assert hook["hookEventName"] == "SessionStart", hook
assert "secure-by-design:secure-by-design" in hook["additionalContext"], hook
print("PASS session-start output")
'

python3 -c '
import json, sys
data = json.load(open(sys.argv[1]))
entry = data["hooks"]["SessionStart"][0]
assert "session-start.sh" in entry["hooks"][0]["command"], entry
print("PASS hooks.json")
' "$ROOT/hooks/hooks.json"
