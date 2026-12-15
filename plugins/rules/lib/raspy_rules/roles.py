"""The names of the three roles of the owner's account on this machine.

The roles are generic: `assistant` (a personal role with a home of its own), `engineer` and `ops`
(roles of the owner's home). A machine gives its own name to each role in the settings file
`~/.config/raspy/roles.json`, for example {"engineer": "NAME", "assistant": "NAME", "ops": "NAME"}.
A name is a lowercase slug. With no file, a bad file or a bad entry, the generic name stays.

The plugins read the names through this module only: `ai-guardrails --role`, the menu `ai`, the title
hook, the session index, the conversations and `new-repo`. A shell command runs `python3 roles.py ROLE`.
"""
import json
from pathlib import Path
import re
import sys

GENERIC = ('assistant', 'engineer', 'ops')
NAME = re.compile(r'[a-z][a-z0-9-]*')


def roles_file(home=None):
    # The folder had the name dev-platform before. A home that has only the older folder keeps it.
    base = Path(home or Path.home()) / '.config'
    folder = base / 'dev-platform' if (base / 'dev-platform').exists() and not (base / 'raspy').exists() else base / 'raspy'
    return folder / 'roles.json'


def role_names(home=None):
    """role -> name on this machine, for each of the three roles."""
    names = {role: role for role in GENERIC}
    try:
        found = json.loads(roles_file(home).read_text())
    except (OSError, ValueError):
        return names
    if isinstance(found, dict):
        names.update({k: v for k, v in found.items() if k in names and isinstance(v, str) and NAME.fullmatch(v)})
    return names


def role_of(name, home=None):
    """The generic role of a name of this machine, or None."""
    return next((role for role, value in role_names(home).items() if value == name), None)


def main(argv=None):
    """`python3 roles.py ROLE` prints the name of the role on this machine (for shell commands)."""
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1 or argv[0] not in GENERIC:
        print('usage: roles.py ' + '|'.join(GENERIC), file=sys.stderr)
        return 2
    print(role_names()[argv[0]])
    return 0


if __name__ == '__main__':
    sys.exit(main())
