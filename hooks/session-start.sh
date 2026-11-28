#!/usr/bin/env bash
# SessionStart hook: remind Claude to invoke the secure-by-design skill.
set -euo pipefail

context="<secure-by-design>Before writing or modifying application code, configuration, infrastructure-as-code or CI/CD pipelines, you MUST invoke the secure-by-design:secure-by-design skill with the Skill tool and follow it. This applies to prototypes, small changes and urgent fixes. Skip it only for documentation-only edits, pure renames, formatting and comments.</secure-by-design>"

cat <<EOF
{
  "hookSpecificOutput": {
    "hookEventName": "SessionStart",
    "additionalContext": "${context}"
  }
}
EOF
