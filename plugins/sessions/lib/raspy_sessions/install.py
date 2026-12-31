"""`ai-title install` and `ai-title status`: the title parts that a client reads in the home of the user.

Claude Code loads hooks/hooks.json of this plugin when the plugin is installed. Codex, Pi and
Antigravity read hook files in the home of the user, so this module writes there:

  ~/.codex/hooks.json                         one command hook for each of four events
  ~/.pi/agent/extensions/session-title.ts     a copy of pi/session-title.mjs with the path of ai-title
  ~/.gemini/config/hooks.json                 the named hook `raspy-title`

The model of a session writes the middle part of a title. One rule tells it how. The rule goes as a
marked block into the instruction file of each client:

  ~/.claude/CLAUDE.md   ~/.codex/AGENTS.md   ~/.pi/agent/APPEND_SYSTEM.md   ~/.gemini/AGENTS.md

A client with no home folder gets nothing. Each other hook, each other key and each other line of a
file stays.
The commands name the files of this plugin by path. Set RASPY_HOME to a stable path of the tree
when the path of this file changes with each release.
"""
import json
import os
import re
from pathlib import Path
import shlex
import sys

CLIENTS = ('claude', 'codex', 'pi', 'antigravity')
RULE_BEGIN = '<!-- raspy session title: begin (managed by ai-title install) -->'
RULE_END = '<!-- raspy session title: end -->'
RULE_BLOCK = re.compile(r'<!-- raspy session title: begin[^>]*-->.*?' + re.escape(RULE_END), re.S)
# client: (the folder that shows that the client is in use, the instruction file)
RULE_FILES = {'claude': ('.claude', '.claude/CLAUDE.md'), 'codex': ('.codex', '.codex/AGENTS.md'),
              'pi': ('.pi/agent', '.pi/agent/APPEND_SYSTEM.md'), 'antigravity': ('.gemini', '.gemini/AGENTS.md')}
CODEX_FILE = '.codex/hooks.json'
CODEX_HOOK = 'codex-session-title.py'
CODEX_EVENTS = ('SessionStart', 'UserPromptSubmit', 'PostToolUse', 'Stop')
PI_SOURCE = 'pi/session-title.mjs'
PI_FILE = '.pi/agent/extensions/session-title.ts'
PI_MARK = 'const INSTALLED = "";'
ANTIGRAVITY_FILE = '.gemini/config/hooks.json'
ANTIGRAVITY_HOOK = 'antigravity-session-title.py'
ANTIGRAVITY_KEY = 'raspy-title'
ANTIGRAVITY_EVENTS = ('SessionStart', 'PreInvocation')
TIMEOUT = 10


def plugin():
    """The tree of this plugin: below RASPY_HOME when that tree holds the plugin, else the tree of this file."""
    stable = Path(os.environ.get('RASPY_HOME') or '') / 'plugins/sessions'
    if os.environ.get('RASPY_HOME') and (stable / 'hooks' / CODEX_HOOK).is_file():
        return stable
    return Path(__file__).resolve().parents[2]


def read(path):
    """The object of a JSON file; an absent file is an empty object. Raises ValueError with the reason."""
    try:
        data = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    except (OSError, ValueError):
        raise ValueError('not valid JSON') from None
    if not isinstance(data, dict):
        raise ValueError('not a JSON object')
    return data


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    new = path.with_name(path.name + '.new')
    new.write_text(text, encoding='utf-8')
    os.replace(new, path)


def command(hook):
    return 'python3 ' + shlex.quote(str(plugin() / 'hooks' / hook))


def script_of(text):
    """The path of the hook file in a command, or None."""
    try:
        return next((Path(part).expanduser() for part in shlex.split(text) if part.endswith(CODEX_HOOK)), None)
    except ValueError:
        return None


def codex_missing(data):
    """The events of the hooks file of Codex that have no title hook whose file exists."""
    hooks = data.get('hooks') if isinstance(data.get('hooks'), dict) else {}
    missing = []
    for event in CODEX_EVENTS:
        groups = hooks.get(event) if isinstance(hooks.get(event), list) else []
        found = [script_of(str(h.get('command') or '')) for g in groups if isinstance(g, dict)
                 for h in (g.get('hooks') or []) if isinstance(h, dict)]
        if not any(path is not None and path.is_file() for path in found):
            missing.append(event)
    return missing


def codex(home, change):
    path = home / CODEX_FILE
    if not path.parent.is_dir():
        return None, 'no folder ~/.codex: nothing to install'
    try:
        data = read(path)
    except ValueError as error:
        return False, f'{path}: {error}; left alone'
    missing = codex_missing(data)
    if not missing:
        return True, f'{path}: the title hook is there for {len(CODEX_EVENTS)} events'
    if not change:
        return False, f'{path}: no title hook for {", ".join(missing)} (run ai-title install)'
    hooks = data['hooks'] = data['hooks'] if isinstance(data.get('hooks'), dict) else {}
    for event in missing:
        groups = hooks[event] = hooks[event] if isinstance(hooks.get(event), list) else []
        # A title hook whose file is gone is replaced: two entries would set the title two times.
        groups[:] = [g for g in groups if not (isinstance(g, dict) and any(
            isinstance(h, dict) and CODEX_HOOK in str(h.get('command') or '') for h in g.get('hooks') or []))]
        groups.append({'hooks': [{'type': 'command', 'command': command(CODEX_HOOK), 'timeout': TIMEOUT}]})
    write(path, json.dumps(data, indent=2) + '\n')
    return True, f'{path}: added the title hook for {", ".join(missing)}. Codex asks you to review a new hook: accept it'


def pi_text():
    source = (plugin() / PI_SOURCE).read_text(encoding='utf-8')
    if PI_MARK not in source:
        raise ValueError(f'{plugin() / PI_SOURCE} has no line {PI_MARK}')
    return source.replace(PI_MARK, f'const INSTALLED = {json.dumps(str(plugin() / "bin/ai-title"))};', 1)


def pi(home, change):
    path = home / PI_FILE
    if not (home / '.pi/agent').is_dir():
        return None, 'no folder ~/.pi/agent: nothing to install'
    wanted = pi_text()
    if path.is_file() and path.read_text(encoding='utf-8') == wanted:
        return True, f'{path}: the title extension is there'
    if not change:
        return False, f'{path}: {"differs from the extension of this plugin" if path.exists() else "absent"} (run ai-title install)'
    write(path, wanted)
    return True, f'{path}: wrote the title extension'


def antigravity_entry():
    handler = {'type': 'command', 'command': command(ANTIGRAVITY_HOOK), 'timeout': TIMEOUT}
    return {event: [dict(handler)] for event in ANTIGRAVITY_EVENTS}      # these two events take a flat list


def antigravity(home, change):
    path = home / ANTIGRAVITY_FILE
    if not (home / '.gemini').is_dir():
        return None, 'no folder ~/.gemini: nothing to install'
    try:
        data = read(path)
    except ValueError as error:
        return False, f'{path}: {error}; left alone'
    if data.get(ANTIGRAVITY_KEY) == antigravity_entry():
        return True, f'{path}: the named hook {ANTIGRAVITY_KEY} is there'
    if not change:
        return False, f'{path}: {"the named hook " + ANTIGRAVITY_KEY + " differs" if ANTIGRAVITY_KEY in data else "no named hook " + ANTIGRAVITY_KEY} (run ai-title install)'
    data[ANTIGRAVITY_KEY] = antigravity_entry()
    write(path, json.dumps(data, indent=2) + '\n')
    return True, f'{path}: wrote the named hook {ANTIGRAVITY_KEY}'


def rule_text():
    """The rule for the model of a session, with the paths of this plugin."""
    return (
        'Session title: change ONLY the middle part, `purpose(area): Description #ref`, for example '
        '`fix(ui): Align photo captions #12`. With a session-title tool, send the full title that the title hook '
        'gives you, with only that part changed; with `/rename` or a thread-name control, write only that part. Do '
        'not change the other fields of the title: the hook keeps them correct. Omit `#ref` when none exists. No '
        'secrets, account identifiers or customer data. For a session that you start for another agent, set its '
        f"title to the output of `{plugin() / 'bin/ai-title'} format '<purpose(area): Description>' --client "
        '<its client> --type subagent --who <worker>@<parent> --cwd <its folder>`. '
        f"See {plugin() / 'docs/session-naming.md'}.")


def rule(client):
    folder, name = RULE_FILES[client]

    def step(home, change):
        path = home / name
        if not (home / folder).is_dir():
            return None, f'no folder ~/{folder}: no title rule'
        block = f'{RULE_BEGIN}\n{rule_text()}\n{RULE_END}'
        text = path.read_text(encoding='utf-8') if path.exists() else ''
        found = RULE_BLOCK.search(text)
        if found and found.group(0) == block:
            return True, f'{path}: the title rule is there'
        if not change:
            return False, f'{path}: {"the title rule differs" if found else "no title rule"} (run ai-title install)'
        if found:
            text = text[:found.start()] + block + text[found.end():]      # a block of an older install is replaced
        else:
            text = (text.rstrip('\n') + '\n\n' if text.strip() else '') + block + '\n'
        write(path, text)
        return True, f'{path}: wrote the title rule'
    return step


STEPS = {'claude': (rule('claude'),), 'codex': (codex, rule('codex')), 'pi': (pi, rule('pi')),
         'antigravity': (antigravity, rule('antigravity'))}


def main(action, home=None, clients=None, out=sys.stdout):
    """Install or show the title parts. Exit 1 when a client that has a home has a part that is not correct."""
    home = Path(home).expanduser() if home else Path.home()
    bad = False
    for name in clients or CLIENTS:
        for step in STEPS[name]:
            try:
                ok, line = step(home, action == 'install')
            except (OSError, ValueError) as error:
                ok, line = False, str(error)
            bad = bad or ok is False
            print(f'{name}: {line}', file=out)
    return 1 if bad else 0
