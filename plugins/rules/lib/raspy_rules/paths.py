"""Where the platform lives on this machine.

One install serves every user (owner, assistant), so it cannot sit in anyone's home:

  SHARE     /opt/dev-platform            root-owned, world-readable
              releases/<commit>/         built by `ai-release activate` with git archive
              current -> releases/<sha>  the activated release; DEV_PLATFORM_HOME
              pi-runtime/<version>/      the pinned Pi package (npm ci from the lockfile)
              openrig-runtime/           the pinned OpenRig runtime and its Node
  CHECKOUT  ~/dev/dev-server               the owner's working repository (development only)

Each can be overridden by the environment, which is how tests and a second machine move them:
DEV_PLATFORM_SHARE, DEV_PLATFORM_HOME, DEV_PLATFORM_CHECKOUT. Shell surfaces (hooks, Codex
rules) use the literal `${DEV_PLATFORM_HOME:-/opt/dev-platform/current}`.
"""
import os
import platform
from pathlib import Path

DEFAULT_SHARE = '/opt/dev-platform'
SHELL_HOME = '${DEV_PLATFORM_HOME:-' + DEFAULT_SHARE + '/current}'
# The prefix of the variables of the tools before the name raspy.
OLDER_VARIABLE = 'DEV_PLATFORM_'


def variable(name):
    """The value of the tool variable RASPY_<name>. Without it, the value of the variable with the older name
    (DEV_PLATFORM_<name>), which a machine can still set for one release. None when the two are not set."""
    return os.environ.get('RASPY_' + name) or os.environ.get(OLDER_VARIABLE + name)


def share():
    return Path(os.environ.get('DEV_PLATFORM_SHARE') or DEFAULT_SHARE)


def install():
    """The activated release every user runs, whether or not it exists yet."""
    return Path(os.environ.get('DEV_PLATFORM_HOME') or share() / 'current')


def rigs():
    """Each rig's control folder is rigs()/<rig>, beside the code: rig.yaml or RIG.md, role
    guidance, start prompts, and untracked notes. One place for every project, grouped or not."""
    return Path(variable('RIGS') or Path.home() / 'dev/rigs').expanduser()


def checkout():
    return Path(os.environ.get('DEV_PLATFORM_CHECKOUT') or Path.home() / 'dev/dev-server').expanduser()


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
    DEV_PLATFORM_SERVER_HOST gives it; the default is dev-server."""
    return os.environ.get('DEV_PLATFORM_SERVER_HOST') or 'dev-server'


def pi_runtimes():
    return share() / 'pi-runtime'


def openrig_runtime():
    return share() / 'openrig-runtime'


SEAT_BIN = '/usr/local/lib/dev-server/seat-bin'


def daemon_path(*first):
    """PATH for the OpenRig daemon, which every seat inherits: the machine's seat programs
    (`claude` and `codex` that start a seat through the launcher, on a resolved account and its
    stored login) come before anything else, then `first`, then the caller's PATH. Only here:
    nobody else's PATH carries them. RASPY_SEAT_BIN moves them for tests."""
    seat = Path(variable('SEAT_BIN') or SEAT_BIN)
    parts = [str(seat)] if seat.is_dir() else []
    return os.pathsep.join([*parts, *map(str, first), os.environ.get('PATH', '')])


def node_platform():
    """The Node distribution name for this machine: linux-arm64 on dev-server, darwin-arm64 on a Mac."""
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
