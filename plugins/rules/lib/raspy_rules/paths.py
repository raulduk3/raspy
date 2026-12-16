"""Where the tools and the machine layer are on this machine.

The tools have their own places:

  ~/.config/raspy          the settings of one user
  ~/.local/state/raspy     the state of one user
  /etc/raspy               the settings for each user of the machine

A machine layer can install a shared folder of releases for each user. The tools know its places only when the
machine gives them, with a variable or with one line in the file /etc/raspy/machine:

  RASPY_MACHINE_SHARE      the shared folder: releases/<commit>/, current, pi-runtime/, openrig-runtime/
  RASPY_MACHINE_HOME       the active release (default: SHARE/current)
  RASPY_MACHINE_CHECKOUT   the working repository of the owner (development only)

The file has one NAME=VALUE line for each place; a line that starts with # is a comment. A variable wins over the
file. With neither, the machine has no machine layer, and each of these functions gives None.
"""
import os
import platform
from pathlib import Path

MACHINE_FILE = 'machine'   # the file of the machine places in the system folder of the tools


def settings(home=None):
    """The settings folder of the tools of one user: ~/.config/raspy."""
    return Path(home or Path.home()) / '.config/raspy'


def state(home=None):
    """The state folder of the tools of one user: ~/.local/state/raspy."""
    return Path(home or Path.home()) / '.local/state/raspy'


def system():
    """The settings folder of the tools for each user of the machine: /etc/raspy."""
    return Path('/etc/raspy')


def machine_file(path=None):
    """The NAME=VALUE lines of the file of the machine places, as a dict. An absent file gives no lines."""
    try:
        text = Path(path or system() / MACHINE_FILE).read_text()
    except OSError:
        return {}
    values = {}
    for line in text.splitlines():
        name, sep, value = line.strip().partition('=')
        if sep and name and not name.startswith('#'):
            values[name.strip()] = value.strip()
    return values


def machine(name):
    """A place of the machine layer: the variable RASPY_MACHINE_<name>, else its line in the file of the machine
    places, else None."""
    key = 'RASPY_MACHINE_' + name
    return os.environ.get(key) or machine_file().get(key) or None


def variable(name):
    """The value of the tool variable RASPY_<name>, or None when it is not set."""
    return os.environ.get('RASPY_' + name)


def share():
    """The shared folder of the machine layer, or None."""
    value = machine('SHARE')
    return Path(value) if value else None


def install():
    """The active release of the machine layer, or None. It is the place, whether or not it exists yet."""
    value = machine('HOME')
    if value:
        return Path(value)
    return share() / 'current' if share() else None


def rigs():
    """Each rig's control folder is rigs()/<rig>, beside the code: rig.yaml or RIG.md, role
    guidance, start prompts, and untracked notes. One place for every project, grouped or not."""
    return Path(variable('RIGS') or Path.home() / 'dev/rigs').expanduser()


def checkout():
    """The working repository of the owner that the machine layer names, or None."""
    value = machine('CHECKOUT')
    return Path(value).expanduser() if value else None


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


def server_host():
    """The host name of the server that carries the platform, as a client machine reaches it (`ssh HOST`).
    RASPY_SERVER_HOST gives it; the default is server."""
    return variable('SERVER_HOST') or 'server'


def pi_runtimes():
    """The pinned Pi runtimes in the shared folder, or None."""
    return share() / 'pi-runtime' if share() else None


def openrig_runtime():
    """The pinned OpenRig runtime in the shared folder, or None."""
    return share() / 'openrig-runtime' if share() else None


SEAT_BIN = '/usr/local/lib/raspy/seat-bin'


def daemon_path(*first):
    """PATH for the OpenRig daemon, which every seat inherits: the machine's seat programs
    (`claude` and `codex` that start a seat through the launcher, on a resolved account and its
    stored login) come before anything else, then `first`, then the caller's PATH. Only here:
    nobody else's PATH carries them. RASPY_SEAT_BIN moves them for tests."""
    seat = Path(variable('SEAT_BIN') or SEAT_BIN)
    parts = [str(seat)] if seat.is_dir() else []
    return os.pathsep.join([*parts, *map(str, first), os.environ.get('PATH', '')])


def node_platform():
    """The Node distribution name for this machine: linux-arm64 on the server, darwin-arm64 on a Mac."""
    system = {'Darwin': 'darwin', 'Linux': 'linux'}.get(platform.system(), platform.system().lower())
    machine = {'aarch64': 'arm64', 'arm64': 'arm64', 'x86_64': 'x64', 'AMD64': 'x64'}.get(
        platform.machine(), platform.machine())
    return f'{system}-{machine}'


def expand(value):
    """Expand a shell-style path, including ${VAR:-default}, the way a hook's shell would."""
    text = str(value)
    while '${' in text:
        start = text.index('${')
        end = text.index('}', start)
        name, _, default = text[start + 2:end].partition(':-')
        text = text[:start] + (os.environ.get(name) or default) + text[end + 1:]
    return Path(os.path.expandvars(text)).expanduser()
