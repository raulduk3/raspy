"""Where the platform lives on this machine.

One install serves every user (owner, assistant), so it cannot sit in anyone's home:

  SHARE     /opt/dev-platform            root-owned, world-readable
              releases/<commit>/         built by `ai-release activate` with git archive
              current -> releases/<sha>  the activated release; RASPY_MACHINE_HOME
              pi-runtime/<version>/      the pinned Pi package (npm ci from the lockfile)
              openrig-runtime/           the pinned OpenRig runtime and its Node
  CHECKOUT  ~/dev/dev-server               the owner's working repository (development only)

Each can be overridden by the environment, which is how tests and a second machine move them:
RASPY_MACHINE_SHARE, RASPY_MACHINE_HOME, RASPY_MACHINE_CHECKOUT. Shell surfaces (hooks, Codex
rules) use the literal `${RASPY_MACHINE_HOME:-/opt/dev-platform/current}`.
"""
import os
import platform
from pathlib import Path

DEFAULT_SHARE = '/opt/dev-platform'
SHELL_HOME = '${RASPY_MACHINE_HOME:-' + DEFAULT_SHARE + '/current}'
# The name of the folders of the tools before the name raspy.
OLDER = 'dev-platform'


def named(new, old):
    """The path `new`. Where the machine has `old` (the same place with the older name) and not `new`, the result is
    `old`: a machine keeps its older folder until its owner moves it."""
    new, old = Path(new), Path(old)
    return old if old.exists() and not new.exists() else new


def generic(place):
    """A folder of the machine below a generic folder: /var/lib/raspy, /etc/raspy or /usr/local/lib/raspy. A machine
    layer links the generic folder, or the folder below it, to its real folder. The generic folders had the name
    dev-server before the name raspy: where the machine has no entry with the new name and has the older generic
    folder, the result is the folder below the older one. The test reads the entry itself and not its target, so it
    gives the same result for root and for a user who cannot open the real folder."""
    place = str(place)
    if os.path.lexists(place):
        return Path(place)
    head, _, rest = place.partition('/raspy/')
    return Path(f'{head}/dev-server/{rest}' if rest and os.path.lexists(f'{head}/dev-server') else place)


def settings(home=None):
    """The settings folder of the tools of one user: ~/.config/raspy, or ~/.config/dev-platform where only that is there."""
    base = Path(home or Path.home()) / '.config'
    return named(base / 'raspy', base / OLDER)


def state(home=None):
    """The state folder of the tools of one user: ~/.local/state/raspy, or the folder with the older name."""
    base = Path(home or Path.home()) / '.local/state'
    return named(base / 'raspy', base / OLDER)


def system():
    """The settings folder of the tools for each user of the machine: /etc/raspy, or the folder with the older name."""
    return named('/etc/raspy', '/etc/' + OLDER)


def machine(name):
    """A place of the machine layer that the machine gives to the tools: RASPY_MACHINE_<name>, else its older name
    DEV_PLATFORM_<name>, else None."""
    return os.environ.get('RASPY_MACHINE_' + name) or os.environ.get(OLDER_VARIABLE + name)
# The prefix of the variables of the tools before the name raspy.
OLDER_VARIABLE = 'DEV_PLATFORM_'


def variable(name):
    """The value of the tool variable RASPY_<name>. Without it, the value of the variable with the older name
    (DEV_PLATFORM_<name>), which a machine can still set for one release. None when the two are not set."""
    return os.environ.get('RASPY_' + name) or os.environ.get(OLDER_VARIABLE + name)


def share():
    return Path(machine('SHARE') or DEFAULT_SHARE)


def install():
    """The activated release every user runs, whether or not it exists yet."""
    return Path(machine('HOME') or share() / 'current')


def rigs():
    """Each rig's control folder is rigs()/<rig>, beside the code: rig.yaml or RIG.md, role
    guidance, start prompts, and untracked notes. One place for every project, grouped or not."""
    return Path(variable('RIGS') or Path.home() / 'dev/rigs').expanduser()


def checkout():
    # The default is the older generic name of the machine. A machine layer gives the folder with the variable.
    return Path(machine('CHECKOUT') or Path.home() / 'dev/dev-server').expanduser()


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
    return share() / 'pi-runtime'


def openrig_runtime():
    return share() / 'openrig-runtime'


SEAT_BIN = '/usr/local/lib/raspy/seat-bin'


def daemon_path(*first):
    """PATH for the OpenRig daemon, which every seat inherits: the machine's seat programs
    (`claude` and `codex` that start a seat through the launcher, on a resolved account and its
    stored login) come before anything else, then `first`, then the caller's PATH. Only here:
    nobody else's PATH carries them. RASPY_SEAT_BIN moves them for tests."""
    seat = Path(variable('SEAT_BIN') or generic(SEAT_BIN))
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
        # A shell of a machine that sets only the older name of the release variable gets the same value.
        older = os.environ.get(OLDER_VARIABLE + 'HOME') if name == 'RASPY_MACHINE_HOME' else None
        text = text[:start] + (os.environ.get(name) or older or default) + text[end + 1:]
    return Path(os.path.expandvars(text)).expanduser()
