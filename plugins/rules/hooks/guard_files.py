#!/usr/bin/env python3
"""File rules of the command guard: a delete of a home or system folder, and a file with a secret name.

It also refuses a change of the source control tier by an edit tool: the line `Source control tier` of AGENTS.md in
the root of a checkout, and the tiers of the registry (lib/raspy_rules/tiers.py). Only the owner changes a tier.

Two callers use this file.

  1. hooks/guard_git.py imports it for two shell rules. The rules get command words, not raw text,
     so quoted text and a search pattern never match.
       rule_delete   `rm` of a refused folder (docs/guard-limits.md)
       rule_add      `git add` of a file with a secret name
  2. A client with hooks of this form (Claude Code) runs it before each call of an edit tool:

       guard_files.py < hook input

     The hook input is JSON with tool_name, tool_input and cwd. Exit 2 with the reason on standard
     error refuses the tool call. Exit 0 permits it.

A secret file is not in the history of a repository, so a write to it destroys the only copy, and a
commit of it keeps the secret readable after a revert. A new file passes: an agent can make an
environment file from its template.
"""
import fnmatch
import json
import os
import sys

# The tier reader has no import from this plugin. The guard runs with -I, so its folder goes on the module path here.
sys.dont_write_bytecode = True
sys.path.append(os.path.join(os.path.dirname(os.path.realpath(__file__)), '../lib/raspy_rules'))
import tiers  # noqa: E402

# The last part of a path with a secret name. The match reads letter case.
SECRET_NAMES = ('.env', '.env.*', '*.pem', '*.p12', '*.pfx', 'id_rsa', 'id_dsa', 'id_ecdsa', 'id_ed25519')
# A template of a secret file holds no secret.
TEMPLATE_ENDINGS = ('.example', '.sample', '.template', '.dist')
# The root and the system folders of the first level, on Linux and on macOS.
SYSTEM_FOLDERS = ('/', '/bin', '/boot', '/etc', '/home', '/lib', '/opt', '/root', '/sbin', '/srv', '/usr', '/var',
                  '/Applications', '/Library', '/System', '/Users')
# A last part that names all the content of the folder before it.
ALL_CONTENT = ('*', '.*', '.[!.]*', '..?*', '{*,.*}', '{.*,*}')
EDIT_TOOLS = ('Edit', 'Write', 'MultiEdit', 'NotebookEdit')


def secret_name(path):
    """The pattern of SECRET_NAMES that the last part of PATH matches, or None."""
    base = os.path.basename(path.rstrip('/'))
    if base.endswith(TEMPLATE_ENDINGS):
        return None
    for pattern in SECRET_NAMES:
        if fnmatch.fnmatchcase(base, pattern):
            return pattern
    return None


def expand_home(text, home):
    """TEXT with a leading ~, $HOME or ${HOME} replaced by HOME."""
    for prefix in ('${HOME}', '$HOME', '~'):
        if text == prefix or text.startswith(prefix + '/'):
            return home + text[len(prefix):]
    return text


def refused_folder(target, folder, home):
    """(folder, all its content?) when TARGET names a refused folder or all its content, else None."""
    text = expand_home(target, home)
    path = os.path.normpath(text if os.path.isabs(text) else os.path.join(str(folder), text))
    whole = os.path.basename(path) in ALL_CONTENT
    if whole:
        path = os.path.dirname(path)
    refused = set(SYSTEM_FOLDERS)
    if home:
        for name in (home, os.path.realpath(home)):
            refused.update((os.path.normpath(name), os.path.dirname(os.path.normpath(name))))
    if path in refused or os.path.realpath(path) in refused:
        return path, whole
    return None


def rule_delete(words, folder):
    """The reason to refuse the `rm` command WORDS that runs in FOLDER, or None."""
    home = os.environ.get('HOME') or os.path.expanduser('~')
    recursive, options, targets = False, True, []
    for arg in words[1:]:
        if options and arg == '--':
            options = False
        elif options and arg.startswith('--'):
            recursive = recursive or arg == '--recursive'
        elif options and arg.startswith('-') and len(arg) > 1:
            recursive = recursive or 'r' in arg or 'R' in arg
        else:
            targets.append(arg)
    for target in targets:
        found = refused_folder(target, folder, home)
        if found and (recursive or found[1]):
            what = f'all the content of {found[0]}' if found[1] else found[0]
            return (f'rm of {what} is refused; it is a home folder or a system folder, and a delete has no undo. '
                    'Name the folder below it that the task needs.')
    return None


def rule_add(args):
    """The reason to refuse `git add` with the arguments ARGS, or None."""
    options = True
    for arg in args:
        if options and arg == '--':
            options = False
        elif options and arg.startswith('-'):
            continue
        else:
            pattern = secret_name(arg)
            if pattern:
                return (f'git add of {arg} is refused; a file with a secret name ({pattern}) does not enter the '
                        'history. Commit a template of it, for example with the ending .example.')
    return None


def text_after(tool_input, before):
    """The text of a file after the call of an edit tool, or BEFORE when the input has a different form."""
    if isinstance(tool_input.get('content'), str):
        return tool_input['content']
    edits = tool_input.get('edits')
    for edit in edits if isinstance(edits, list) else [tool_input]:
        old, new = (edit.get('old_string'), edit.get('new_string')) if isinstance(edit, dict) else (None, None)
        if isinstance(old, str) and isinstance(new, str):
            before = before.replace(old, new, -1 if edit.get('replace_all') else 1) if old else before + new
    return before


def registry_tiers(text):
    """What the registry text TEXT says about each repository: the tier and the rules that are off."""
    found = []
    for line in text.splitlines():
        try:
            entry = tiers.parse_line(line)
        except ValueError:
            entry = {'path': line}
        if entry:
            found.append((entry['path'], entry.get('tier', ''), entry.get('off', '')))
    return found


def rule_tier(full, tool_input):
    """The reason to refuse a call of an edit tool that changes a tier, or None. FULL is the path of the file."""
    real = os.path.realpath(full)
    if real == os.path.realpath(tiers.conf_path()):
        read = registry_tiers
    elif os.path.basename(real) == tiers.AGENTS_FILE and os.path.lexists(os.path.join(os.path.dirname(real), '.git')):
        read = tiers.line_tier
    else:
        return None
    try:
        with open(real, encoding='utf-8', errors='replace') as file:
            before = file.read()
    except OSError:
        before = ''
    return tiers.change_refusal() if read(before) != read(text_after(tool_input, before)) else None


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return 0
    if not isinstance(data, dict) or data.get('tool_name') not in EDIT_TOOLS:
        return 0
    tool_input = data.get('tool_input')
    tool_input = tool_input if isinstance(tool_input, dict) else {}
    path = tool_input.get('file_path') or tool_input.get('notebook_path')
    if not isinstance(path, str) or not path:
        return 0
    cwd = data.get('cwd')
    full = path if os.path.isabs(path) else os.path.join(cwd if isinstance(cwd, str) and cwd else os.getcwd(), path)
    pattern = secret_name(full)
    if pattern and os.path.lexists(full):
        print(f'raspy guard: {path} is a file with a secret name ({pattern}). No agent changes it: the file '
              'is not in the history, so a write destroys the only copy. The owner edits it in a terminal.',
              file=sys.stderr)
        return 2
    reason = rule_tier(full, tool_input)
    if reason:
        print(f'raspy guard: this call changes a tier, and {reason}.', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
