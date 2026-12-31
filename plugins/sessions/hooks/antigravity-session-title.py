#!/usr/bin/env python3
"""Antigravity hook (SessionStart, PreInvocation): give a conversation a title in the one title format.

At the start of each turn the hook reads the title of the conversation from the local conversation
service of the client and sets a title when the present one does not pass `ai-title check`. A title
that conforms is never changed. A middle part that the model or a person wrote gets the other fields.

When the hook process has no address of the service, the hook cannot set a title. Then it adds one
message at SessionStart that tells the model to run `ai-title name`. The shell of the agent has the
address.

The hook always exits 0 and prints one JSON object that the client accepts: a title failure must
never stop a turn. See docs/session-naming.md.
"""
import json
import os
from pathlib import Path
import shlex
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'lib'))


def note(naming):
    command = shlex.quote(str(ROOT / 'bin/ai-title'))
    return ('Give this session a title when the task is clear, if it has no title in this form. Run this command '
            f'in your shell: {command} name "purpose(area): Description #ref". The command adds the other fields '
            'of the title. The standard for the title: ' + naming.STYLE + ' Do not mention the title to the user.')


def run(data, env=None):
    """The hook output for this input: an object with `injectSteps`, or an empty object."""
    from raspy_sessions import antigravity_control as control, naming
    event = data.get('hookEventName')
    where = control.server(env)
    if event == 'SessionStart':
        return {} if where else {'injectSteps': [{'systemMessage': {'systemMessage': note(naming)}}]}
    conversation_id = data.get('conversationId')
    if event != 'PreInvocation' or data.get('invocationNum') not in (0, None) or not where or not conversation_id:
        return {}
    record = control.conversation(conversation_id, where)
    chosen = control.choose_what(control.title_of(record), data.get('lastUserInput'))
    if chosen:
        paths = data.get('workspacePaths') if isinstance(data.get('workspacePaths'), list) else []
        cwd = data.get('cwd') or (paths[0] if paths else None) or os.getcwd()
        title = control.title_for(chosen[0], record, cwd, data.get('modelName'), chosen[1])
        if title != control.title_of(record):
            control.set_title(conversation_id, title, where)
    return {}


def main():
    output = {}
    try:
        data = json.load(sys.stdin)
        if isinstance(data, dict):
            output = run(data)
    except Exception:  # a title hook must never stop a turn
        output = {}
    print(json.dumps(output))
    return 0


if __name__ == '__main__':
    sys.exit(main())
