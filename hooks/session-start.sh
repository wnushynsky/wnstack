#!/bin/sh
# Opt-in: with WNSTACK_AUTO=1 in the environment, every session starts in engineer mode.
[ "$WNSTACK_AUTO" = 1 ] || exit 0
skill="${CLAUDE_PLUGIN_ROOT}/skills/engineer/SKILL.md"
[ -f "$skill" ] || exit 0
printf '{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"wnstack: work in engineer mode for engineering tasks this session. Read %s in full before the first code change."}}\n' "$skill"
