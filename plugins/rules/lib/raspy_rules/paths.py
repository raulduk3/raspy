"""The folders of the tools of raspy on a machine.

  ~/.config/raspy          the settings of one user
  ~/.local/state/raspy     the state of one user
  /etc/raspy               the settings for each user of the machine
"""
import os
from pathlib import Path


def settings(home=None):
    """The settings folder of the tools of one user: ~/.config/raspy."""
    return Path(home or Path.home()) / '.config/raspy'


def state(home=None):
    """The state folder of the tools of one user: ~/.local/state/raspy."""
    return Path(home or Path.home()) / '.local/state/raspy'


def system():
    """The settings folder of the tools for each user of the machine: /etc/raspy."""
    return Path('/etc/raspy')


def variable(name):
    """The value of the tool variable RASPY_<name>, or None when it is not set."""
    return os.environ.get('RASPY_' + name)


def stable_tree(tree):
    """The folder that holds the plugins, as a home or a settings file must name it.

    A machine can install raspy as <root>/releases/<name> with a link <root>/current. When `tree` is such a release
    folder and <root>/current resolves to the same folder, the stable name is <root>/current: a path written into a
    home then survives the next install. A checkout or a plugin cache keeps its own path."""
    tree = Path(tree)
    current = tree.parent.parent / 'current'
    if tree.parent.name == 'releases' and current.is_symlink() and current.resolve() == tree.resolve():
        return current
    return tree


def expand(value):
    """Expand a shell-style path, including ${VAR:-default}, the way a hook's shell would."""
    text = str(value)
    while '${' in text:
        start = text.index('${')
        end = text.index('}', start)
        name, _, default = text[start + 2:end].partition(':-')
        text = text[:start] + (os.environ.get(name) or default) + text[end + 1:]
    return Path(os.path.expandvars(text)).expanduser()
