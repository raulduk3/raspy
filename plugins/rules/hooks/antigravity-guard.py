#!/usr/bin/env python3
"""Antigravity PreToolUse hook for the tool run_command: give each shell command to the command guard.

Antigravity (the app, the IDE and the command agy) gives a hook one JSON object on stdin, with the command in
toolCall.args.CommandLine. The hook must exit with 0 and print one JSON object. This wrapper changes the input into
the input of pre-tool-use-guard.sh, which is beside this file, and prints the answer:

  the guard refuses (exit code 2)      {"decision": "deny", "reason": the line of the guard}
  the guard permits (exit code 0)      {}: no decision, so the permission rules of Antigravity apply as before.
                                       The wrapper never prints "allow": that value approves the tool with no
                                       question to the user.
  the guard is absent or fails         {"decision": "deny", ...}: a command with no guard does not run

Limit: Antigravity ignores a hook of the user that fails, exceeds its time or prints no JSON, and runs the tool.
So where this wrapper itself cannot run (no python3, no file), the command is not refused. The Git hooks and the
deny list of agy (hooks/antigravity-deny.json) stay as the second layer.
"""
import json
import subprocess
import sys
from pathlib import Path

GUARD = Path(__file__).resolve().parent / 'pre-tool-use-guard.sh'
REFUSED = 2


def command_of(data):
    """The command line and the folder of a run_command call, or ('', '') for a different input."""
    call = data.get('toolCall') if isinstance(data, dict) else None
    args = call.get('args') if isinstance(call, dict) else None
    if not isinstance(args, dict):
        return '', ''
    command = args.get('CommandLine') or args.get('commandLine') or args.get('command') or ''
    cwd = args.get('Cwd') or args.get('cwd') or data.get('cwd') or ''
    return (command if isinstance(command, str) else ''), (cwd if isinstance(cwd, str) else '')


def decide(data, guard=GUARD):
    """The answer for one hook input, as a dict."""
    command, cwd = command_of(data)
    if not command:
        return {}
    given = json.dumps({'tool_name': 'Bash', 'tool_input': {'command': command}, 'cwd': cwd})
    try:
        done = subprocess.run([str(guard)], input=given, capture_output=True, text=True, timeout=25)
    except (OSError, subprocess.SubprocessError) as error:
        return {'decision': 'deny', 'reason': f'raspy guard: the guard cannot run ({guard}: {error})'}
    if done.returncode == 0:
        return {}
    reason = done.stderr.strip().splitlines()
    if done.returncode == REFUSED and reason:
        return {'decision': 'deny', 'reason': reason[-1]}
    return {'decision': 'deny', 'reason': f'raspy guard: the guard failed with exit code {done.returncode} ({guard})'}


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        data = {}
    print(json.dumps(decide(data)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
