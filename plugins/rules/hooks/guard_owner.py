#!/usr/bin/env python3
"""The owner acts of the loop command in the platform guard (hooks/pre-tool-use-guard.sh).

An owner act lands, finishes or merges a goal: `raspy-implement land`, `finish`, and `close` with
`--merge` or `--ready`. An agent can start one only when the client asks the owner first.

  guard_owner.py < hook input

  exit 0, no output      the command is no owner act; the other rules decide
  exit 2, the reason     the command is refused
  exit 0, one JSON line  Claude Code asks the owner; the guard wrote one approval record for the act

The guard asks only in a Claude Code session that can show a question (the permission modes of
ASK_MODES). In each other case it refuses: a session with all permissions approved, a run with no
person, and a client that this file does not know. It also refuses an owner act that is not one plain
command (a pipe, a second command, a wrapper, a changed variable), so the question shows what runs.

The file runs with `python3 -I`.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(HERE.parent / 'lib/raspy_rules')]
import approval  # noqa: E402
import guard_git  # noqa: E402

COMMANDS = ('raspy-implement', 'implement.sh')
ASK_MODES = ('default', 'acceptEdits', 'auto')
SHELL_TOOLS = ('Bash', 'mcp__terminal__run_in_terminal')
# Programs that give a command a pseudo terminal or run a text as a program.
RUNNERS = ('script', 'unbuffer', 'expect', 'socat', 'python', 'python3', 'perl', 'ruby', 'node')
ACT_TEXT = re.compile(r'(?:raspy-implement|implement\.sh)["\'\s,]+(?:land|finish|close)\b')
RECORDS = 'state/raspy/approvals'
TIERS = HERE.parent / 'lib/raspy_rules/tiers.py'


class Refuse(Exception):
    pass


def act_of(words):
    """(index, verb, repository) when WORDS hold an owner act, else None."""
    for i, word in enumerate(words):
        if os.path.basename(word) in COMMANDS and i + 1 < len(words):
            verb, rest = words[i + 1], words[i + 2:]
            repository = next((a for a in rest if not a.startswith('-')), None)
            if verb in ('land', 'finish') or verb == 'close' and ('--merge' in rest or '--ready' in rest):
                return i, verb, repository
    return None


def find(command):
    """The owner act of COMMAND as (verb, repository, the command word), or None. Refuses an act that is not plain."""
    if RECORDS in command:
        raise Refuse('the approval records of the owner are not for an agent; no command names their folder')
    raw = guard_git.parse(command)
    segments = guard_git.expand(raw)
    acts = [(words, act_of(words)) for words in segments]
    acts = [(words, act) for words, act in acts if act]
    for words in segments:
        if os.path.basename(words[0]) in RUNNERS and any(ACT_TEXT.search(word) for word in words[1:]):
            raise Refuse('an owner act of the loop runs as one plain command, not inside a different program')
    if not acts:
        return None
    words, (index, verb, repository) = acts[0]
    plain = len(raw) == 1 and len(acts) == 1 and index == 0 and raw[0] == words
    if not plain:
        raise Refuse('an owner act of the loop runs as one plain command: no pipe, no second command, no '
                     'wrapper and no changed variable')
    if not repository:
        raise Refuse(f'the owner act {verb} names no repository')
    return verb, repository, words[0]


def output(args, cwd=None):
    try:
        done = subprocess.run(args, capture_output=True, text=True, timeout=20, cwd=cwd or None)
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout.strip() if done.returncode == 0 else None


def facts(verb, repository, program, cwd):
    """The goal of the act as (branch, base, ahead, tip), or None when no goal is open."""
    if verb == 'land' and output([sys.executable, '-I', str(TIERS), '--field', 'tier', repository]) == '1':
        return None                        # the land of a solo trunk is no owner act
    text = output([program, 'state', repository], cwd)
    try:
        state = json.loads(text or '')
    except ValueError:
        raise Refuse(f'the guard cannot read the state of the goal of {repository}, so the owner act is refused')
    branch = state.get('rig') if isinstance(state, dict) else None
    if not branch:
        return None                        # no goal is open: the command gives its own message
    checkout = output([sys.executable, '-I', str(TIERS), '--field', 'path', repository])
    tip = output(['git', '-C', checkout or cwd or '.', 'rev-parse', '-q', '--verify', f'refs/heads/{branch}'])
    if not tip:
        raise Refuse(f'the guard cannot find the goal branch {branch} of {repository}, so the owner act is refused')
    return branch, state.get('base') or 'the base', state.get('ahead'), tip


def claude_code(data):
    """True for the hook input of a Claude Code session that can show a question to the owner."""
    return (data.get('hook_event_name') == 'PreToolUse' and data.get('tool_name') in SHELL_TOOLS
            and data.get('permission_mode') in ASK_MODES and bool(os.environ.get('CLAUDE_PROJECT_DIR')))


def decide(data):
    """None when the command is no owner act, else the text of the question. Raises Refuse."""
    tool_input = data.get('tool_input') if isinstance(data.get('tool_input'), dict) else {}
    command = tool_input.get('command')
    if not isinstance(command, str) or not command:
        return None
    found = find(command)
    if not found:
        return None
    verb, repository, program = found
    own = tool_input.get('cwd')
    cwd = own if isinstance(own, str) and own.startswith('/') else data.get('cwd') or ''
    goal = facts(verb, repository, program, cwd)
    if not goal:
        return None
    if not claude_code(data):
        raise Refuse(f'the owner act {verb} needs the yes of the owner. Run it from a Claude Code session that can '
                     'ask the owner (not one with all permissions approved, and not a run with no person), or '
                     'the owner runs it in a terminal')
    branch, base, ahead, tip = goal
    approval.write(verb, repository, tip)
    count = f'{ahead} commit(s)' if ahead not in (None, '') else 'its commits'
    act = {'land': 'Land', 'finish': 'Finish', 'close': 'Close and merge or mark ready'}[verb]
    return f'{act} {branch} on {base} of {repository}: {count}, tip {tip[:7]}. This is an owner act of the loop.'


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return 0
    if not isinstance(data, dict):
        return 0
    try:
        question = decide(data)
    except (Refuse, guard_git.Refuse) as refusal:
        print(refusal)
        return 2
    if question:
        print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'ask',
                                                 'permissionDecisionReason': question}}))
    return 0


if __name__ == '__main__':
    sys.exit(main())
