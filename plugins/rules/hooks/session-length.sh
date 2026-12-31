#!/usr/bin/env bash
# Session-length guard: a warning, then a stop, for a session with many typed turns.
# It counts the typed turns in a Claude Code or Codex transcript; injected context, tool results
# and task or shell notices are excluded. hooks.json gives it to Claude Code; no file of this plugin gives it to Codex.
#
#   SESSION_TURN_WARN   the turn from which each prompt gets a warning
#   SESSION_TURN_STOP   the last permitted turn; the next prompt is blocked
#
# With no file /etc/raspy/owner, the person at the keyboard owns the machine: a part is off until its variable is set.
# A machine with separate agent users has that file, written by root, with the name of the owner in line 1. There the
# defaults are 20 and 30, and a session of the owner is never warned or blocked. The name is read from that file, never
# from the environment, so an agent cannot claim it.
set -u
input=$(cat)
if [ -e /etc/raspy/owner ]; then
  owner=$(head -n1 /etc/raspy/owner 2>/dev/null || true)
  if [ -n "$owner" ] && [ "$(/usr/bin/id -un)" = "$owner" ]; then
    exit 0
  fi
  WARN=${SESSION_TURN_WARN:-20}; STOP=${SESSION_TURN_STOP:-30}
else
  WARN=${SESSION_TURN_WARN:-}; STOP=${SESSION_TURN_STOP:-}
fi
[ -n "$WARN$STOP" ] || exit 0
# A transcript that cannot be read gives no limit. The hook input holds the prompt, which can be too long for an argument.
python3 -I - "$WARN" "$STOP" 4<<<"$input" 3>&2 2>/dev/null <<'PY'
import json, os, re, sys
try:
    warn, stop = sys.argv[1:]
    warn, stop = (int(value) if value else None for value in (warn, stop))
    path = json.load(os.fdopen(4)).get('transcript_path') or ''
    if not os.path.isfile(path):
        sys.exit(0)
    with open(path, encoding='utf-8', errors='replace') as lines:
        entries = [json.loads(line) for line in lines if line.strip()]

    def joined(content):
        return ' '.join(part.get('text') or '' for part in content)

    codex = any(entry.get('type') in ('session_meta', 'response_item') for entry in entries)
    texts = []
    for entry in entries:
        if codex:
            payload = entry.get('payload') or {}
            if entry.get('type') == 'response_item' and payload.get('type') == 'message' and payload.get('role') == 'user':
                texts.append(joined(payload['content']))
        elif entry.get('type') == 'user' and not entry.get('isMeta'):
            content = (entry.get('message') or {}).get('content')
            if isinstance(content, str):
                texts.append(content)
            elif isinstance(content, list) and not any(part.get('type') == 'tool_result' for part in content):
                texts.append(joined(content))
    notice = (r'\s*(# AGENTS\.md instructions|<environment_context|<user_instructions)' if codex
              else r'\s*<(task-notification|bash-|local-command|command-)')
    turn = sum(1 for text in texts if not re.match(notice, text)) + 1
except (ValueError, OSError, AttributeError, KeyError, TypeError):
    sys.exit(0)
if stop is not None and turn > stop:
    reason = f'Stop. Session passed {stop} turns. Start a new session with a 5-line summary.'
    if codex:
        print(json.dumps({'decision': 'block', 'reason': reason}))
        sys.exit(0)
    os.write(3, (reason + '\n').encode())
    sys.exit(2)
if warn is not None and turn >= warn:
    text = f'Session long: turn {turn}{f" of {stop}" if stop is not None else ""}. Start fresh for judgments.'
    print(json.dumps({'systemMessage': text,
                      'hookSpecificOutput': {'hookEventName': 'UserPromptSubmit', 'additionalContext': text}}))
PY
