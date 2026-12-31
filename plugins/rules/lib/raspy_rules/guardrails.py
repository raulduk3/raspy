"""Put the shared rules into the home of a client that has no plugin install of raspy, and turn on the Git hooks.

  ai-guardrails install [PART ...] [--values DIR] [--home DIR]
  ai-guardrails status  [PART ...] [--values DIR] [--home DIR]

Run it from a clone of raspy (tree_problem refuses a plugin cache). Claude Code is no part: its plugin `rules` has its
own hooks. With no PART, the command takes each client that the machine has, git
and commands. It writes no file for a client
that the machine does not have.

  codex         ~/.codex/hooks.json           the guard of each shell command (each other hook stays)
                ~/.codex/rules/default.rules  a link to hooks/codex.rules, the second layer
                ~/.codex/AGENTS.md            the marked block
  pi            ~/.pi/agent/settings.json     the guard extension in the extensions list (each other key stays)
                ~/.pi/agent/APPEND_SYSTEM.md  the marked block
  antigravity   ~/.gemini/config/hooks.json   the named hook raspy-guard (each other hook stays)
                ~/.gemini/antigravity-cli/settings.json   the entries of hooks/antigravity-deny.json in permissions.deny
                ~/.gemini/AGENTS.md           a link to the file of Codex when that part is there, else the marked block
                ~/.gemini/config/skills       a link to ~/.agents/skills. A real folder there gets a link per skill
  git           the global core.hooksPath     hooks/git, only when it is unset or names an install of raspy
  commands      ~/.local/bin/NAME             a link for each command of each plugin that the command path does not
                                              give already: the skills name the commands by their bare name

Each client part also gets ~/.agents/skills/NAME, a link for each skill of each plugin: Codex and Pi read that folder.

The marked block holds the session entry (the skill develop), the values of the machine (machine.md of the folder
that --values names), the commit rule and the words of the owner (owner-words.md of that folder).

Each path points into the tree of raspy, so an update there updates the home. Nothing else in a home is touched: a
real folder or a link of a different owner is left alone and reported, and the lines around the marked block stay.

A machine layer can call the functions of this module for the parts that it adds: link_into, write_block and
block_text take the folders and the text as arguments.
"""
import argparse
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

from . import paths

PARTS = ('codex', 'pi', 'antigravity', 'git', 'commands')
CLIENTS = PARTS[:3]
NAMES = {'codex': 'Codex', 'pi': 'Pi', 'antigravity': 'Antigravity'}
SHARED_SKILLS = '.agents/skills'
COMMANDS = '.local/bin'
BEGIN = '<!-- raspy guardrails: begin (managed by ai-guardrails; edit outside this block) -->'
END = '<!-- raspy guardrails: end -->'
# A home gets the stable path of this plugin (paths.stable_tree): in a release install, <root>/current, not the folder
# of one release.
_FOUND = Path(__file__).resolve().parents[2]
_TREE = paths.stable_tree(_FOUND.parents[1])
PLUGIN = _TREE / _FOUND.relative_to(_FOUND.parents[1])

COMMIT_RULE = (
    'Commits, pull requests and issues: at tier 3, and in each repository whose own check rejects tool or model '
    'attribution, add no Co-Authored-By trailer of a tool and no generated-with line. This rule wins over a default of '
    'the client.')
# The guard of each shell command, and the file that holds its entry for the hooks file of Codex (one source).
GUARD_SCRIPT = 'pre-tool-use-guard.sh'
CODEX_HOOKS = 'hooks/codex-hooks.json'
GUARD_EVENT = 'PreToolUse'
CODEX_TEXT = '.codex/AGENTS.md'
PI_TEXT = '.pi/agent/APPEND_SYSTEM.md'
# Antigravity: the files of its home that this module keeps, and their sources in this plugin.
ANTIGRAVITY_RULES = '.gemini/AGENTS.md'
ANTIGRAVITY_SKILLS = '.gemini/config/skills'
ANTIGRAVITY_HOOK_FILE = '.gemini/config/hooks.json'
ANTIGRAVITY_SETTINGS = '.gemini/antigravity-cli/settings.json'
ANTIGRAVITY_HOOKS = 'hooks/antigravity-hooks.json'
ANTIGRAVITY_GUARD = 'antigravity-guard.py'
ANTIGRAVITY_DENY = 'hooks/antigravity-deny.json'
ANTIGRAVITY_KEY = 'raspy-guard'
PI_GUARD = 'pi/command-guard.mjs'


def raspy_home():
    """The raspy tree that holds the plugins: RASPY_HOME, or the stable path of the tree that holds this plugin."""
    return Path(os.environ.get('RASPY_HOME') or PLUGIN.parents[1])


def is_ours(target):
    """True when TARGET, the text of a link or a path, names a file of an install of raspy: this tree, or
    <somewhere>/plugins/<a plugin of raspy>/. A clone that moved leaves such links."""
    text = str(target)
    names = '|'.join(re.escape(path.name) for path in raspy_home().glob('plugins/*') if path.is_dir()) or 'rules'
    return text.startswith(f'{raspy_home()}/') or bool(re.search(rf'/plugins/({names})/(skills|hooks|bin)/', text))


def tree_problem():
    """Why this copy of the plugin cannot equip a home, as one line, or None.

    A home gets paths into the tree that holds plugins/rules. A plugin cache (<cache>/raspy/rules/<version>) has no
    such tree, and the client deletes the folder of an old version. Paths into it would give a home a guard that does
    not run."""
    if (_FOUND.parent.name, _FOUND.name) != ('plugins', 'rules'):
        return (f'this copy is in a plugin cache ({_FOUND}), which holds no tree for a home; run it from a clone of raspy: '
                'git clone https://github.com/raulduk3/raspy.git ~/raspy && '
                '~/raspy/plugins/rules/bin/ai-guardrails install. '
                'In Claude Code the plugin needs no install: its hooks already run')
    if not (raspy_home() / 'plugins/rules/hooks' / GUARD_SCRIPT).is_file():
        return f'no plugin rules in the tree {raspy_home()}, which RASPY_HOME names; correct the variable or remove it'
    return None


def present(home, part):
    """True when the machine has the client of PART: the folder of the client in HOME, or its command."""
    if part == 'codex':
        return (home / '.codex').is_dir() or shutil.which('codex') is not None
    if part == 'pi':     # `pi` is also the name of other programs, so the folder decides
        return (home / '.pi/agent').is_dir()
    if part == 'antigravity':    # ~/.gemini can also belong to a different program
        return any((home / '.gemini').glob('antigravity*')) or (home / ANTIGRAVITY_HOOK_FILE).is_file() or \
            any(shutil.which(name) for name in ('agy', 'antigravity'))
    return part == 'commands' or shutil.which('git') is not None


def wanted_skills():
    """name -> folder, for each skill of each plugin."""
    return {folder.name: folder for folder in sorted(raspy_home().glob('plugins/*/skills/*'))
            if (folder / 'SKILL.md').is_file()}


def link_into(base, skills, notes, ours=is_ours):
    """Make one link for each skill in the folder BASE, and remove a link of ours whose skill is gone. OURS says if
    the text of a link is one of ours."""
    base.mkdir(parents=True, exist_ok=True)
    for name, folder in skills.items():
        path = base / name
        if path.is_symlink():
            if os.readlink(path) == str(folder):
                continue
            if not ours(os.readlink(path)):
                notes.append(f'{path}: a link of its own; left alone')
                continue
            path.unlink()
        elif path.exists():
            notes.append(f'{path}: a file or a folder of its own; left alone')
            continue
        path.symlink_to(folder)
    for path in base.iterdir():
        if path.is_symlink() and ours(os.readlink(path)) and path.name not in skills:
            path.unlink()


def links_status(base, skills):
    return [f'{base / name}: not linked to {folder}' for name, folder in skills.items()
            if not ((base / name).is_symlink() and os.readlink(base / name) == str(folder))]


def wanted_commands(home):
    """name -> file, for each command of each plugin that no other folder of the command path gives: a plugin install
    or the install of a machine can have the commands there."""
    own = home / COMMANDS
    others = os.pathsep.join(folder for folder in os.environ.get('PATH', '').split(os.pathsep)
                             if folder and not _same_place(Path(folder), own))
    out = {}
    for path in sorted(raspy_home().glob('plugins/*/bin/*')):
        found = shutil.which(path.name, path=others)
        if path.is_file() and os.access(path, os.X_OK) and not (found and _same_place(Path(found), path)):
            out.setdefault(path.name, path)
    return out


def commands(home):
    """Link the commands into the folder of the user, and say when that folder is not on the command path."""
    notes, wanted, folder = [], wanted_commands(home), home / COMMANDS
    if wanted or folder.is_dir():
        link_into(folder, wanted, notes)
    if wanted and not any(_same_place(Path(one), folder) for one in os.environ.get('PATH', '').split(os.pathsep) if one):
        notes.append(f'{folder} is not on the command path, so a client does not find {", ".join(wanted)}; add this line '
                     'to the profile of your shell: export PATH="$HOME/' + COMMANDS + ':$PATH"')
    return notes


def commands_status(home):
    return links_status(home / COMMANDS, wanted_commands(home))


def codex_rules(home):
    rules = home / '.codex/rules'
    rules.mkdir(parents=True, exist_ok=True)
    path, target = rules / 'default.rules', PLUGIN / 'hooks/codex.rules'
    if path.is_symlink() and (os.readlink(path) == str(target) or is_ours(os.readlink(path))):
        if os.readlink(path) != str(target):
            path.unlink()
            path.symlink_to(target)
        return []
    if path.exists() or path.is_symlink():
        return [f'{path}: rules of its own; left alone (the rules of raspy are {target})']
    path.symlink_to(target)
    return []


def guard_target():
    """The guard script as a home must name it: the stable path of this plugin."""
    return PLUGIN / 'hooks' / GUARD_SCRIPT


def codex_guard_group():
    """The guard entry for the hooks file of Codex: the PreToolUse group of hooks/codex-hooks.json (its matcher
    and its limit), with the guard script at the stable path of this plugin."""
    group = json.loads((PLUGIN / CODEX_HOOKS).read_text())['hooks'][GUARD_EVENT][0]
    hook = dict(group['hooks'][0], command=shlex.quote(str(guard_target())))
    return dict(group, hooks=[hook])


def guard_path(command):
    """The path of the guard script that a hook command names, or None for a different command. A `${NAME:-default}`
    part, a `$NAME` part and `~` get their values, as the shell of the hook gives them."""
    try:
        words = shlex.split(str(command))
    except ValueError:
        words = str(command).split()
    for word in words:
        if word.endswith(GUARD_SCRIPT):
            try:
                return str(paths.expand(word))
            except ValueError:
                return word
    return None


def codex_guard_hooks(path):
    """The data of a Codex hooks file, and each hook of its PreToolUse groups that names the guard script, as
    (group, hook, path of the script). A file that is absent is an empty file. A file that cannot be read this
    way raises ValueError with the reason."""
    try:
        data = json.loads(path.read_text()) if path.exists() else {}
    except ValueError:
        raise ValueError('not valid JSON') from None
    if not isinstance(data, dict) or not isinstance(data.get('hooks', {}), dict):
        raise ValueError('unexpected shape')
    groups = data.get('hooks', {}).get(GUARD_EVENT, [])
    if not isinstance(groups, list):
        raise ValueError('unexpected shape')
    found = []
    for group in groups:
        if not isinstance(group, dict) or not isinstance(group.get('hooks', []), list):
            raise ValueError('unexpected shape')
        for hook in group.get('hooks', []):
            script = guard_path(hook.get('command', '')) if isinstance(hook, dict) else None
            if script:
                found.append((group, hook, script))
    return data, found


def codex_guard_hook(home):
    """Keep the guard of each shell command in ~/.codex/hooks.json (each other hook stays).

    The entry is the PreToolUse group of hooks/codex-hooks.json. The install adds it when the file has no hook that
    names the guard script. It replaces a hook that names the script at a different path, or in a group with a
    different matcher: a path of an older install stays in a home after the script moves, and Codex then runs no
    guard. A command that gives the same path with a `${NAME:-default}` part is correct and stays."""
    path = home / '.codex/hooks.json'
    wanted = codex_guard_group()
    target = str(guard_target())
    by_hand = f'add the {GUARD_EVENT} entry of {PLUGIN / CODEX_HOOKS}'
    try:
        data, found = codex_guard_hooks(path)
    except ValueError as error:
        return [f'{path}: {error}; left alone ({by_hand})']
    good = [hook for group, hook, at in found if at == target and group.get('matcher') == wanted['matcher']]
    stale = [(group, hook) for group, hook, at in found if not any(hook is one for one in good)]
    if good and not stale:
        return []
    groups = data.setdefault('hooks', {}).setdefault(GUARD_EVENT, [])
    notes = []
    if not good:
        # A group that holds only the old guard keeps its place in the list: the entries after it keep their keys in
        # the hook review of Codex.
        alone = next((group for group, hook in stale if group['hooks'] == [hook]), None)
        if alone is not None:
            alone.clear()
            alone.update(wanted)
            stale = [(group, hook) for group, hook in stale if group is not alone]
        else:
            groups.append(wanted)
        notes.append(f'{path}: the guard entry is new or changed; Codex runs it only after the owner approves it '
                     'in the hook review of Codex')
    for group, hook in stale:                    # one copy: a second hook that names the guard script goes
        group['hooks'] = [one for one in group['hooks'] if one is not hook]
    groups[:] = [group for group in groups if group.get('hooks')]
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + '.new')
    tmp.write_text(json.dumps(data, indent=2) + '\n')
    os.replace(tmp, path)
    return notes


def codex_guard_status(home):
    """The problem of the guard entry in ~/.codex/hooks.json as one line, or None when the entry is correct."""
    path = home / '.codex/hooks.json'
    wanted = codex_guard_group()
    target = str(guard_target())
    try:
        _data, found = codex_guard_hooks(path)
    except ValueError as error:
        return f'{path}: {error}; the {GUARD_EVENT} guard entry cannot be read ({target})'
    if not found:
        return f'{path}: no {GUARD_EVENT} guard entry ({target})'
    here = [group for group, _hook, at in found if at == target]
    if not here:
        return f'{path}: the {GUARD_EVENT} guard entry names {found[0][2]}, not {target}'
    if not any(group.get('matcher') == wanted['matcher'] for group in here):
        return (f'{path}: the {GUARD_EVENT} guard entry has the matcher {here[0].get("matcher")!r}, '
                f'not {wanted["matcher"]!r}')
    if len(found) > 1:
        return f'{path}: {len(found)} hooks name the guard script; one is correct ({target})'
    return None


def _same_place(path, target):
    """True when the path is, or links to, the target."""
    try:
        return path.resolve() == target.resolve()
    except OSError:
        return False


def _link_beside(path, target):
    """Make the path a relative link to the target, which is in the same home."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.symlink_to(os.path.relpath(target, path.parent))


def antigravity_own_skills(home):
    """The skills folder of Antigravity when it is a real folder of its own, which gets a link per skill. None
    when the folder is absent or is a link: Antigravity then reads the shared agents folder, or a folder that the
    owner chose."""
    path = home / ANTIGRAVITY_SKILLS
    return path if path.is_dir() and not path.is_symlink() else None


def antigravity_links(home):
    """Give Antigravity the skills of raspy. A link of the owner stays, with a note."""
    notes = []
    skills, shared = home / ANTIGRAVITY_SKILLS, home / SHARED_SKILLS
    if not skills.exists() and not skills.is_symlink():
        _link_beside(skills, shared)
    elif antigravity_own_skills(home) is not None:
        link_into(skills, wanted_skills(), notes)
    elif not _same_place(skills, shared):
        notes.append(f'{skills}: a link of its own; left alone (the skills of raspy are in {shared})')
    return notes


def antigravity_guard_hook():
    """The named hook for the hook file of Antigravity: the entry of hooks/antigravity-hooks.json, with the
    wrapper at the stable path of this plugin."""
    entry = json.loads((PLUGIN / ANTIGRAVITY_HOOKS).read_text())[ANTIGRAVITY_KEY]
    group = entry[GUARD_EVENT][0]
    hook = dict(group['hooks'][0], command=shlex.quote(str(PLUGIN / 'hooks' / ANTIGRAVITY_GUARD)))
    return dict(entry, **{GUARD_EVENT: [dict(group, hooks=[hook])]})


def antigravity_deny_entries():
    return list(json.loads((PLUGIN / ANTIGRAVITY_DENY).read_text())['deny'])


def _json_object(path):
    """The object of a JSON file; an absent file is an empty object. Raises ValueError with the reason."""
    try:
        data = json.loads(path.read_text()) if path.exists() else {}
    except ValueError:
        raise ValueError('not valid JSON') from None
    if not isinstance(data, dict):
        raise ValueError('unexpected shape')
    return data


def _write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + '.new')
    tmp.write_text(json.dumps(data, indent=2) + '\n')
    os.replace(tmp, path)


def antigravity_hook(home):
    """Keep the named hook of the guard in the hook file of Antigravity (each other hook stays)."""
    path = home / ANTIGRAVITY_HOOK_FILE
    wanted = antigravity_guard_hook()
    try:
        data = _json_object(path)
    except ValueError as error:
        return [f'{path}: {error}; left alone (add the hook {ANTIGRAVITY_KEY} of {PLUGIN / ANTIGRAVITY_HOOKS})']
    if data.get(ANTIGRAVITY_KEY) != wanted:
        data[ANTIGRAVITY_KEY] = wanted
        _write_json(path, data)
    return []


def antigravity_deny_list(path):
    """The data of the settings file of agy and its deny list. Raises ValueError with the reason."""
    data = _json_object(path)
    permissions = data.get('permissions', {})
    if not isinstance(permissions, dict) or not isinstance(permissions.get('deny', []), list):
        raise ValueError('unexpected shape')
    return data, permissions.get('deny', [])


def antigravity_deny(home):
    """Keep each deny entry of raspy in the settings of agy (each other setting and entry stays)."""
    path = home / ANTIGRAVITY_SETTINGS
    try:
        data, deny = antigravity_deny_list(path)
    except ValueError as error:
        return [f'{path}: {error}; left alone (add the entries of {PLUGIN / ANTIGRAVITY_DENY} to permissions.deny)']
    missing = [entry for entry in antigravity_deny_entries() if entry not in deny]
    if missing:
        data.setdefault('permissions', {})['deny'] = deny + missing
        _write_json(path, data)
    return []


def antigravity_status(home):
    """The problems of the files of Antigravity, one line each; its rules file is in text_status."""
    out = []
    skills, shared = home / ANTIGRAVITY_SKILLS, home / SHARED_SKILLS
    if antigravity_own_skills(home) is not None:
        out += links_status(skills, wanted_skills())
    elif not _same_place(skills, shared):
        out.append(f'{skills}: not the skills of raspy ({shared})')
    path = home / ANTIGRAVITY_HOOK_FILE
    try:
        if _json_object(path).get(ANTIGRAVITY_KEY) != antigravity_guard_hook():
            out.append(f'{path}: no hook {ANTIGRAVITY_KEY}, or a different one ({PLUGIN / ANTIGRAVITY_HOOKS})')
    except ValueError as error:
        out.append(f'{path}: {error}; the hook {ANTIGRAVITY_KEY} cannot be read')
    path = home / ANTIGRAVITY_SETTINGS
    try:
        _data, deny = antigravity_deny_list(path)
        missing = [entry for entry in antigravity_deny_entries() if entry not in deny]
        if missing:
            out.append(f'{path}: {len(missing)} deny entries of raspy are absent ({PLUGIN / ANTIGRAVITY_DENY})')
    except ValueError as error:
        out.append(f'{path}: {error}; the deny list cannot be read')
    return out


def pi_guard(home):
    """Add the command guard to the extensions of the owner's Pi, when the home has one. A copy of the guard at a
    different path goes."""
    agent = home / '.pi/agent'
    if not agent.is_dir():
        return []
    settings = agent / 'settings.json'
    guard = str(PLUGIN / PI_GUARD)
    try:
        data = json.loads(settings.read_text()) if settings.is_file() else {}
    except ValueError:
        return [f'{settings}: not valid JSON; left alone (add {guard} to its extensions)']
    if not isinstance(data, dict) or not isinstance(data.get('extensions', []), list):
        return [f'{settings}: unexpected shape; left alone (add {guard} to its extensions)']
    extensions = data.get('extensions', [])
    if guard in extensions:
        return []
    data['extensions'] = [e for e in extensions if not (isinstance(e, str) and e.endswith('/' + PI_GUARD))] + [guard]
    tmp = settings.with_name(settings.name + '.new')
    tmp.write_text(json.dumps(data, indent=2) + '\n')
    os.replace(tmp, settings)
    return []


def pi_guard_status(home):
    guard, settings = str(PLUGIN / PI_GUARD), home / '.pi/agent/settings.json'
    try:
        listed = json.loads(settings.read_text()).get('extensions', [])
    except (OSError, ValueError, AttributeError):
        listed = []
    return [] if guard in listed else [f'{settings}: the command guard is not in extensions ({guard})']


def config_file(home):
    """The global config file of HOME: ~/.gitconfig, or the XDG file when only that exists."""
    xdg = home / '.config/git/config'
    return xdg if xdg.is_file() and not (home / '.gitconfig').exists() else home / '.gitconfig'


def hooks_path(home):
    """The core.hooksPath that HOME's global config sets, or None."""
    for path in (home / '.gitconfig', home / '.config/git/config'):
        if path.is_file():
            done = subprocess.run(['git', 'config', '--file', str(path), '--get', 'core.hooksPath'],
                                  capture_output=True, text=True)
            if done.returncode == 0 and done.stdout.strip():
                return done.stdout.strip()
    return None


def hooks_setting(home):
    """Point core.hooksPath at hooks/git of the plugin rules unless the home sets one of its own."""
    target = PLUGIN / 'hooks/git'
    current = hooks_path(home)
    if current == str(target):
        return []
    if current is not None and not (is_ours(current) and current.rstrip('/').endswith('/hooks/git')):
        return [f'core.hooksPath is {current}; left alone (the Git hooks of raspy are {target})']
    subprocess.run(['git', 'config', '--file', str(config_file(home)), 'core.hooksPath', str(target)],
                   check=True)
    return []


def hooks_status(home):
    wanted, current = str(PLUGIN / 'hooks/git'), hooks_path(home)
    if current is None:
        return [f'{config_file(home)}: core.hooksPath is not set (the Git hooks of raspy are {wanted})']
    return [] if current == wanted else [f'{config_file(home)}: core.hooksPath is {current}, not {wanted}']


def session_entry():
    """The file of the session entry: the skill develop of this plugin."""
    return raspy_home() / 'plugins/rules/skills/develop/SKILL.md'


def output_format(entry):
    """The part "Output format" of the session entry: a client that reads the entry late has it from the start."""
    match = re.search(r'^## Output format\n.*?(?=^## |\Z)', entry.read_text(), re.M | re.S) if entry.is_file() else None
    return match.group(0).strip() if match else ''


def values_text(values, name):
    """The text of one file of the values folder (machine.md, owner-words.md), or ''."""
    path = Path(values) / name if values else None
    return path.read_text().strip() if path is not None and path.is_file() else ''


def block_text(*parts):
    """The marked block with each part that is not empty, one blank line between two parts."""
    return f'{BEGIN}\n' + '\n\n'.join(part for part in parts if part) + f'\n{END}'


def block(values=None):
    """The block of a client that has no include: the entry by its path, then the text of each other part. The values
    of the machine follow the entry at once: they give the names for its general terms."""
    entry = session_entry()
    first = f'At session start, on resume and when the task changes, read and apply {entry} (the shared session entry).'
    return block_text(first, output_format(entry), values_text(values, 'machine.md'), COMMIT_RULE,
                      values_text(values, 'owner-words.md'))


def write_block(path, text):
    """Put the marked block in the file, replacing an earlier one; everything else stays."""
    old = path.read_text() if path.exists() else ''
    if BEGIN in old and END in old:
        head, rest = old.split(BEGIN, 1)
        new = head + text + rest.split(END, 1)[1]
    else:
        new = (old.rstrip('\n') + '\n\n' if old.strip() else '') + text + '\n'
    if new != old:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + '.new')
        tmp.write_text(new)
        os.replace(tmp, path)


def text_files(home, parts):
    """The instruction file of each client of PARTS that gets the block itself. Antigravity reads the file of Codex
    through a link when it has that link, or when the part codex is there and the file is absent."""
    files = [home / CODEX_TEXT] if 'codex' in parts else []
    files += [home / PI_TEXT] if 'pi' in parts else []
    if 'antigravity' in parts:
        rules, codex = home / ANTIGRAVITY_RULES, home / CODEX_TEXT
        shared = rules.is_symlink() and _same_place(rules, codex)
        if not shared and not ('codex' in parts and not rules.exists()):
            files.append(rules)
        elif shared and 'codex' not in parts:
            files.append(codex)
    return files


def text_status(home, parts, values):
    out = []
    for path in text_files(home, parts):
        text = path.read_text() if path.exists() else ''
        if BEGIN not in text:
            out.append(f'{path}: no session-entry block')
        elif block(values) not in text:
            out.append(f'{path}: session-entry block is out of date')
    return out


def install(home, parts, values=None):
    """Equip HOME with each part of PARTS. Returns a note for each thing that was left alone or needs the owner."""
    notes = []
    if set(parts) & set(CLIENTS):
        link_into(home / SHARED_SKILLS, wanted_skills(), notes)
        files = text_files(home, parts)
        for path in files:
            write_block(path, block(values))
        if 'antigravity' in parts and not (home / ANTIGRAVITY_RULES).exists():
            _link_beside(home / ANTIGRAVITY_RULES, home / CODEX_TEXT)
    if 'codex' in parts:
        notes += codex_rules(home) + codex_guard_hook(home)
    if 'pi' in parts:
        notes += pi_guard(home)
    if 'antigravity' in parts:
        notes += antigravity_links(home) + antigravity_hook(home) + antigravity_deny(home)
    if 'git' in parts:
        notes += hooks_setting(home)
    if 'commands' in parts:
        notes += commands(home)
    return notes


def status(home, parts, values=None):
    """Problems, one line each; empty when HOME has each part of PARTS."""
    out = []
    if set(parts) & set(CLIENTS):
        out += links_status(home / SHARED_SKILLS, wanted_skills()) + text_status(home, parts, values)
    if 'codex' in parts:
        rules, target = home / '.codex/rules/default.rules', PLUGIN / 'hooks/codex.rules'
        if not (rules.is_symlink() and os.readlink(rules) == str(target)):
            out.append(f'{rules}: not the rules of raspy ({target})')
        out += [line for line in [codex_guard_status(home)] if line]
    if 'pi' in parts:
        out += pi_guard_status(home)
    if 'antigravity' in parts:
        out += antigravity_status(home)
    if 'git' in parts:
        out += hooks_status(home)
    if 'commands' in parts:
        out += commands_status(home)
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(prog='ai-guardrails', description=__doc__.split('\n')[0])
    parser.add_argument('command', choices=('install', 'status'))
    parser.add_argument('parts', nargs='*', metavar='PART',
                        help=f'{", ".join(PARTS)} (default: each client that this machine has, git and commands)')
    parser.add_argument('--home', type=Path, default=Path.home())
    parser.add_argument('--values', type=Path, default=None,
                        help='a folder with machine.md (names, folders and rules of this machine) and owner-words.md')
    args = parser.parse_args(argv)
    problem = tree_problem()
    unknown = [part for part in args.parts if part not in PARTS]
    absent = [part for part in args.parts if part in PARTS and not present(args.home, part)]
    if not problem and unknown:
        problem = f'no part {unknown[0]}; the parts are {", ".join(PARTS)}'
        if unknown[0].startswith('claude'):
            problem += '. Claude Code gets the plugin: /plugin marketplace add raulduk3/raspy, then /plugin install rules@raspy'
    if not problem and absent:
        problem = f'this machine has no {NAMES.get(absent[0], absent[0])}; nothing written'
    if not problem and args.values is not None and not args.values.is_dir():
        problem = f'no values folder at {args.values}'
    if problem:
        print(f'ai-guardrails: {problem}', file=sys.stderr)
        return 1
    parts = [part for part in PARTS if part in args.parts or not args.parts and present(args.home, part)]
    if args.command == 'install':
        for note in install(args.home, parts, args.values):
            print(f'ai-guardrails: {note}', file=sys.stderr)
        print(f'ai-guardrails: equipped {args.home}: {", ".join(parts)}', file=sys.stderr)
        return 0
    problems = status(args.home, parts, args.values)
    for line in problems:
        print(line)
    return 1 if problems else 0
