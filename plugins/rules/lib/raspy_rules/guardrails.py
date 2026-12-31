"""Guardrails in one home: the skills, the guards and the session entry of raspy.

Each user runs it for their own home, from a clone of raspy (`ai-guardrails install`). A copy in a plugin cache
refuses (tree_problem). The hooks of Claude Code go into the settings of the user, but not where the managed settings
of the machine hold them: a machine layer can make a root-owned file from hooks/claude-settings.hooks.json for each
user. Codex, Pi and Antigravity have no such file, so the guard of each shell command goes into the home.

"The release" below is the active release of a machine layer: an optional private tree of one machine (paths.py,
docs/roles.md). A machine with no such layer has none, and the home gets the skills of the plugins alone.

What a home gets. Each path points into the tree of raspy or into the release, so an update there updates the home:

  ~/.claude/skills/NAME, ~/.agents/skills/NAME (Codex and Pi read the shared folder; ~/.codex/skills keeps no link of ours)
        the owner: a link per skill of the release and of each plugin of raspy. A role: the session entry (the
        skill develop) and the skills agents/skills.json gives it, the same table its Pi sessions load from.
        An entry of the table is a path in the release, or the name of a skill of a plugin
  ~/.claude/agents/ROLE.md             the owner: a link per agents/ROLE/role.md, so that
        `claude --agent ROLE` starts a main session in that role
  ~/.codex/rules/default.rules         a link to hooks/codex.rules of the plugin rules
  ~/.codex/config.toml                 sandbox_mode = "workspace-write" when it says nothing
  ~/.codex/hooks.json                  the PreToolUse entry of hooks/codex-hooks.json of the plugin rules: the
        guard of each shell command, at the stable path of the plugin (the other hooks stay)
  ~/.claude/CLAUDE.md, ~/.claude-accounts/*/CLAUDE.md, ~/.codex/AGENTS.md, ~/.pi/agent/APPEND_SYSTEM.md
        one marked block: the shared session entry (the skill develop: the one of the release when it has one, else
        the public base of this plugin), the values of the machine (skills/develop/machine.md of the release, when
        it has the file), the commit rule, the title rule and the owner's words (skills/develop/owner-words.md of
        the release). The values and the words are an include for Claude and the text for the others.
  ~/.pi/agent/settings.json            when ~/.pi/agent exists: pi/command-guard.mjs of the plugin rules in
        its extensions list (the other keys and extensions stay)
  ~/.gemini/AGENTS.md, ~/.gemini/config/skills   the owner: Antigravity (the app, the IDE and the command agy) reads
        the rules file of Codex through a link, and the shared agents folder through a link. A skills folder of its
        own gets a link per skill
  ~/.gemini/config/hooks.json          the owner: the named hook raspy-guard of hooks/antigravity-hooks.json of the
        plugin rules: the guard of each shell command of Antigravity (each other hook stays)
  ~/.gemini/antigravity-cli/settings.json   the owner: each entry of hooks/antigravity-deny.json in permissions.deny,
        for the command agy (each other setting stays)
  global core.hooksPath                hooks/git of the plugin rules (pre-push, commit-msg), only when
        it is unset or already points into an install of raspy; a value of its own is left alone
  ~/.claude/settings.json              the hooks of Claude Code of the plugin rules with RASPY_HOOKS=settings, only
        where no managed settings of the machine hold them (a machine that is not the server)

With --release none the home gets the skills of the plugins of raspy alone, and the values of the owner from the
folder that --values names (machine.md, owner-words.md).

Nothing else in a home is touched: a real folder or someone else's link with a skill's name is
left alone and reported, the owner's own lines around the marked block are kept, and only links
into an install of raspy or of the machine layer are ever removed (when their skill is gone).
"""
import argparse
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

from . import paths, roles

SKILL_DIRS = ('.claude/skills', '.agents/skills')
# An older install also linked each skill here. Codex reads ~/.agents/skills too, so the links of ours here are removed.
OLD_SKILL_DIRS = ('.codex/skills',)
BEGIN = '<!-- raspy guardrails: begin (managed by ai-guardrails; edit outside this block) -->'
END = '<!-- raspy guardrails: end -->'
# The installer of bin/ai-title-bundle names its hooks below this folder.
NAMING_MARKS = ('raspy-naming/hooks/',)
# Links into an install of raspy. A link into the shared folder of the machine layer (paths.share) is also ours.
OURS = ('/opt/raspy/',)
# The plugin rules of raspy: the Codex rules, the Git hooks and the Pi guard are its own files. A home gets the stable
# path of the plugin (paths.stable_tree): in a release install, <root>/current, not the folder of one release.
_FOUND = Path(__file__).resolve().parents[2]
_TREE = paths.stable_tree(_FOUND.parents[1])
PLUGIN = _TREE / _FOUND.relative_to(_FOUND.parents[1])
# The folder of the releases, when the stable path is a link to one of them: a link into it is a link of ours.
RELEASES = _FOUND.parents[2] if _TREE != _FOUND.parents[1] else None


def raspy_home():
    """The raspy tree that holds the plugins: RASPY_HOME, or the stable path of the tree that holds this plugin."""
    return Path(os.environ.get('RASPY_HOME') or PLUGIN.parents[1])


def sessions_plugin():
    """The folder of the plugin sessions, by the home rule of the commands. It is optional: the installer takes the
    Codex title hook, the Pi title extension and the naming document from it by path, and imports no code of it."""
    return raspy_home() / 'plugins' / 'sessions'


def naming_document():
    path = sessions_plugin() / 'docs/session-naming.md'
    return str(path) if path.is_file() else NAMING_IN_WORDS


COMMIT_RULE = (
    "Commits, pull requests and issues: where a repository's own commit check rejects tool or "
    "model attribution (scripts/checks/hygiene.py in a repository that new-repo "
    "made), add no Co-Authored-By trailer and no generated-with line. The repository's "
    "check wins over any default.")

NAMING_CORE = (
    "Session title: change ONLY the middle part, `purpose(area): Description #ref`, for example "
    "`fix(ui): Align photo captions #12`. With a session-title tool, send the full title the title hook gives "
    "you, with only that part changed; with `/rename` or a thread-name control, write only that part. Do not "
    "change host, project, who, client, model, type or date: the hook keeps them correct. Omit `#ref` when none exists. No secrets, account "
    "identifiers or customer data. For a session you start for another agent, set its title to the output of "
    "`ai-title format '<purpose(area): Description>' --client claude-desktop --type subagent --who <worker>@<parent> "
    "--cwd <its folder>`.")
# The naming document in words, where the plugin sessions is not installed.
NAMING_IN_WORDS = 'docs/session-naming.md of the plugin sessions'


def naming_rule(document):
    return f'{NAMING_CORE} See {document}.'


# On this machine the rule names the document by its stable path.
NAMING_RULE = naming_rule(naming_document())
TITLE_HOOK = 'codex-session-title.py'
TITLE_EVENTS = ('SessionStart', 'UserPromptSubmit', 'PostToolUse', 'Stop')
# The guard of each shell command, and the file that holds its entry for the hooks file of Codex (one source).
GUARD_SCRIPT = 'pre-tool-use-guard.sh'
CODEX_HOOKS = 'hooks/codex-hooks.json'
GUARD_EVENT = 'PreToolUse'
# Antigravity: the files of its home that this module keeps, and their sources in this plugin.
ANTIGRAVITY_RULES = '.gemini/AGENTS.md'
ANTIGRAVITY_SKILLS = '.gemini/config/skills'
ANTIGRAVITY_HOOK_FILE = '.gemini/config/hooks.json'
ANTIGRAVITY_SETTINGS = '.gemini/antigravity-cli/settings.json'
ANTIGRAVITY_HOOKS = 'hooks/antigravity-hooks.json'
ANTIGRAVITY_GUARD = 'antigravity-guard.py'
ANTIGRAVITY_DENY = 'hooks/antigravity-deny.json'
ANTIGRAVITY_KEY = 'raspy-guard'
# The guard of each shell command of Pi, and the names of its file that a home can still hold.
PI_GUARD = 'pi/command-guard.mjs'
PI_GUARD_NAMES = ('/command-guard.mjs', '/seat-guard.mjs')


def _ours(target):
    text = str(target)
    share = paths.share()
    return any(mark in text for mark in OURS) or text.startswith(f'{raspy_home()}/') or \
        bool(RELEASES and text.startswith(f'{RELEASES}/')) or bool(share and text.startswith(f'{share}/'))


def tree_problem():
    """Why this copy of the plugin cannot equip a home, as one line, or None.

    A home gets paths into the tree that holds plugins/rules. A plugin cache (<cache>/raspy/rules/<version>) has no
    such tree, and the client deletes the folder of an old version. Paths into it would give a home a guard that does
    not run, and RASPY_HOOKS=settings would also stop the hooks of the plugin."""
    if (_FOUND.parent.name, _FOUND.name) != ('plugins', 'rules'):
        return (f'this copy is in a plugin cache ({_FOUND}), which holds no tree for a home; run it from a clone of raspy: '
                'git clone https://github.com/raulduk3/raspy.git ~/raspy && '
                '~/raspy/plugins/rules/bin/ai-guardrails install --release none. '
                'In Claude Code the plugin needs no install: its hooks already run')
    if not (raspy_home() / 'plugins/rules/hooks' / GUARD_SCRIPT).is_file():
        return f'no plugin rules in the tree {raspy_home()}, which RASPY_HOME names; correct the variable or remove it'
    return None


class NoSkill(Exception):
    """An entry of the role table names no skill."""


def wanted_skills(release, role=None):
    """name -> folder, for every skill the home should see."""
    # With no release (a machine that is not the server), the home gets the skills of the plugins only.
    folders = sorted((release / 'skills').iterdir()) if release is not None and (release / 'skills').is_dir() else []
    # The roles are roles of the owner's own account: `claude --agent engineer` needs the skill that its role file names.
    folders += sorted((release / 'agents').glob('*/skills/*')) if release is not None else []
    # The skills of the installed raspy plugins. A skill of the release wins over a plugin skill of the same name.
    folders = sorted(raspy_home().glob('plugins/*/skills/*')) + folders
    every = {folder.name: folder for folder in folders if (folder / 'SKILL.md').is_file()}
    if not role:
        return every
    # A role gets the session entry and its row of the table. An entry of the row is the path of a skill folder in
    # the release; an entry with no such folder names a skill by its last part, for example a skill of a plugin.
    table = json.loads((release / 'agents/skills.json').read_text())
    chosen = {ENTRY: every[ENTRY]} if ENTRY in every else {}
    for entry in table[role]:
        folder = release / entry
        if not (folder / 'SKILL.md').is_file():
            folder = every.get(Path(entry).name)
        if folder is None:
            raise NoSkill(f'agents/skills.json: the entry {entry} of the role {role} names no skill')
        chosen[folder.name] = folder
    return chosen


def _link_into(base, skills, notes):
    """Make one link for each skill in one skill folder, and remove a link of ours whose skill is not wanted."""
    base.mkdir(parents=True, exist_ok=True)
    for name, folder in skills.items():
        path = base / name
        if path.is_symlink():
            if os.readlink(path) == str(folder):
                continue
            if not _ours(os.readlink(path)):
                notes.append(f'{path}: a link of its own; left alone')
                continue
            path.unlink()
        elif path.exists():
            notes.append(f'{path}: a folder of its own; left alone')
            continue
        path.symlink_to(folder)
    for path in base.iterdir():
        if path.is_symlink() and _ours(os.readlink(path)) and path.name not in skills:
            path.unlink()              # a skill of ours that is gone, or another role's


def link_skills(home, release, role=None):
    """Make each skill folder a link into the release; returns notes for what was left alone."""
    notes = []
    skills = wanted_skills(release, role)
    for rel in SKILL_DIRS:
        _link_into(home / rel, skills, notes)
    for rel in OLD_SKILL_DIRS:
        base = home / rel
        for path in sorted(base.iterdir()) if base.is_dir() else []:
            if path.is_symlink() and _ours(os.readlink(path)):
                path.unlink()              # each skill is in ~/.agents/skills, which Codex reads
    return notes


def wanted_agents(release):
    """role -> role file, for each role of the release that has a role.md."""
    if release is None:
        return {}
    return {path.parent.name: path for path in sorted((release / 'agents').glob('*/role.md'))}


def link_agents(home, release):
    """Make ~/.claude/agents/ROLE.md a link to each role file; returns notes for what was left alone."""
    notes = []
    agents = wanted_agents(release)
    base = home / '.claude/agents'
    if agents:
        base.mkdir(parents=True, exist_ok=True)
    for role, target in agents.items():
        path = base / f'{role}.md'
        if path.is_symlink():
            if os.readlink(path) == str(target):
                continue
            if not _ours(os.readlink(path)):
                notes.append(f'{path}: a link of its own; left alone')
                continue
            path.unlink()
        elif path.exists():
            notes.append(f'{path}: a file of its own; left alone')
            continue
        path.symlink_to(target)
    if base.is_dir():
        for path in base.iterdir():
            if path.is_symlink() and _ours(os.readlink(path)) and os.readlink(path).endswith('/role.md') \
                    and path.name[:-3] not in agents:
                path.unlink()              # a role file that is gone
    return notes


def codex_rules(home, release):
    rules = home / '.codex/rules'
    rules.mkdir(parents=True, exist_ok=True)
    path, target = rules / 'default.rules', PLUGIN / 'hooks/codex.rules'
    if path.is_symlink() and (os.readlink(path) == str(target) or _ours(os.readlink(path))):
        if os.readlink(path) != str(target):
            path.unlink()
            path.symlink_to(target)
        return []
    if path.exists() or path.is_symlink():
        return [f'{path}: rules of its own; left alone (the rules of raspy are {target})']
    path.symlink_to(target)
    return []


def codex_config(home):
    """sandbox_mode = "workspace-write" at the top level, unless the config already says one."""
    path = home / '.codex/config.toml'
    text = path.read_text() if path.exists() else ''
    lines = text.splitlines()
    top = []
    for line in lines:
        if line.strip().startswith('['):
            break
        top.append(line)
    if any(line.split('=')[0].strip() == 'sandbox_mode' for line in top if '=' in line):
        return
    new = 'sandbox_mode = "workspace-write"\n' + (text if text.endswith('\n') or not text else text + '\n')
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + '.new')
    tmp.write_text(new)
    os.replace(tmp, path)


def codex_title_hook(home, release):
    """Link the Codex naming hook into the home and list it in hooks.json (other hooks stay).

    A home where bin/ai-title-bundle's installer already put the hook keeps that one copy. The hook is a file of the
    plugin sessions; without that plugin the home gets no hook and the note says so."""
    source = sessions_plugin() / 'hooks' / TITLE_HOOK
    hooks_json = home / '.codex/hooks.json'
    if not source.is_file():
        return [f'no Codex title hook: {source} is missing (install the plugin sessions)']
    if hooks_json.exists() and any(mark in hooks_json.read_text() for mark in NAMING_MARKS):
        return []
    link = home / '.codex/hooks' / TITLE_HOOK
    link.parent.mkdir(parents=True, exist_ok=True)
    if link.is_symlink() and os.readlink(link) != str(source) and _ours(os.readlink(link)) or \
            link.is_symlink() and not link.exists():
        link.unlink()
    if link.exists() or link.is_symlink():
        if not (link.is_symlink() and os.readlink(link) == str(source)):
            return [f'{link}: a file of its own; left alone']
    else:
        link.symlink_to(source)
    path = home / '.codex/hooks.json'
    try:
        data = json.loads(path.read_text()) if path.exists() else {}
    except ValueError:
        return [f'{path}: not valid JSON; left alone']
    hooks = data.setdefault('hooks', {})
    command = f"python3 '{link}'"
    changed = False
    for event in TITLE_EVENTS:
        groups = hooks.setdefault(event, [])
        if not any(TITLE_HOOK in h.get('command', '') for g in groups for h in g.get('hooks', [])):
            groups.append({'hooks': [{'type': 'command', 'command': command, 'timeout': 10}]})
            changed = True
    if changed:
        tmp = path.with_name(path.name + '.new')
        tmp.write_text(json.dumps(data, indent=2) + '\n')
        os.replace(tmp, path)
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


def codex_guard_hook(home, release):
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


def antigravity_links(home, release):
    """Give Antigravity the rules file of Codex and the skills of raspy. A file, a folder or a link of the owner
    in these places stays, with a note."""
    notes = []
    rules, target = home / ANTIGRAVITY_RULES, home / '.codex/AGENTS.md'
    if not rules.exists() and not rules.is_symlink():
        _link_beside(rules, target)
    elif not _same_place(rules, target):
        notes.append(f'{rules}: a file of its own; left alone (the rules of raspy are in {target})')
    skills, shared = home / ANTIGRAVITY_SKILLS, home / SKILL_DIRS[1]
    if not skills.exists() and not skills.is_symlink():
        _link_beside(skills, shared)
    elif antigravity_own_skills(home) is not None:
        _link_into(skills, wanted_skills(release), notes)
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


def antigravity_hook(home, release):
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


def antigravity_deny(home, release):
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


def antigravity(home, release):
    """Equip Antigravity in the home of the owner: the rules, the skills, the guard hook and the deny list."""
    return antigravity_links(home, release) + antigravity_hook(home, release) + antigravity_deny(home, release)


def antigravity_status(home, release):
    """The problems of the files of Antigravity, one line each."""
    out = []
    rules, target = home / ANTIGRAVITY_RULES, home / '.codex/AGENTS.md'
    if not _same_place(rules, target):
        out.append(f'{rules}: not the rules file of raspy ({target})')
    skills, shared = home / ANTIGRAVITY_SKILLS, home / SKILL_DIRS[1]
    if antigravity_own_skills(home) is not None:
        for name, folder in wanted_skills(release).items():
            path = skills / name
            if not (path.is_symlink() and os.readlink(path) == str(folder)):
                out.append(f'{path}: not linked to {folder}')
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


def pi_title_extension(home, release):
    """Copy the Pi naming extension where plain `pi` loads user extensions (it loads .ts files). The extension is a
    file of the plugin sessions; without that plugin the home gets no extension and the note says so."""
    source = sessions_plugin() / 'pi/session-title.mjs'
    if not (home / '.pi/agent').is_dir():
        return []
    if not source.is_file():
        return [f'no Pi title extension: {source} is missing (install the plugin sessions)']
    dest = home / '.pi/agent/extensions/session-title.ts'
    text = source.read_text()
    if dest.exists() and dest.read_text() == text:
        return []
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + '.new')
    tmp.write_text(text)
    os.replace(tmp, dest)
    return []


def pi_guard(home, release):
    """Add the command guard to the extensions of the owner's Pi, when the home has one. A copy of the guard at a
    different path, or with its older name, goes."""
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
    data['extensions'] = [e for e in extensions if not (isinstance(e, str) and e.endswith(PI_GUARD_NAMES))] + [guard]
    tmp = settings.with_name(settings.name + '.new')
    tmp.write_text(json.dumps(data, indent=2) + '\n')
    os.replace(tmp, settings)
    return []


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


def hooks_setting(home, release):
    """Point core.hooksPath at hooks/git of the plugin rules unless the home sets one of its own."""
    target = PLUGIN / 'hooks/git'
    current = hooks_path(home)
    if current == str(target):
        return []
    if current is not None and not (_ours(current) and current.rstrip('/').endswith('/hooks/git')):
        return [f'core.hooksPath is {current}; left alone (the Git hooks of raspy are {target})']
    subprocess.run(['git', 'config', '--file', str(config_file(home)), 'core.hooksPath', str(target)],
                   check=True)
    return []


# The hooks of Claude Code. The managed settings of a machine can hold them (a machine layer makes that file).
# A machine with no such settings gets them in the settings of the user, with RASPY_HOOKS=settings, so that a plugin
# that a project enables runs no hook a second time.
HOOKS_FILE = 'hooks/claude-settings.hooks.json'
HOOKS_MARK = 'plugins/rules/hooks/pre-tool-use-guard.sh'
MANAGED = (Path('/etc/claude-code'), Path('/Library/Application Support/ClaudeCode'))


def managed_folders():
    """The folders of the managed settings: RASPY_MANAGED_SETTINGS (a test), else the folders of Linux and macOS."""
    named = os.environ.get('RASPY_MANAGED_SETTINGS')
    return (Path(named),) if named else MANAGED


def managed_hooks():
    """True when a managed settings file of the machine holds the hooks of the plugin rules."""
    for folder in managed_folders():
        for path in [folder / 'managed-settings.json', *sorted(folder.glob('managed-settings.d/*.json'))]:
            try:
                if HOOKS_MARK in path.read_text():
                    return True
            except OSError:
                continue
    return False


def wanted_hooks():
    """The settings of the hooks of the plugin rules, with the stable path of the install of raspy."""
    text = (PLUGIN / HOOKS_FILE).read_text()
    return json.loads(re.sub(r'\$\{RASPY_HOME:-[^}]*\}', lambda m: str(raspy_home()), text))


def _our_hook(command):
    # The last two parts name hooks that raspy no longer has. The settings of a user that still hold one lose it here.
    return any(part in command for part in ('/plugins/rules/hooks/', '/plugins/rules/bin/raspy-project',
                                            '/plugins/spec/hooks/'))


def merged_settings(data):
    """The settings of a user with the hooks of raspy in place of each older copy; each other key and hook stays."""
    wanted = wanted_hooks()
    data = json.loads(json.dumps(data))
    data.setdefault('env', {}).update(wanted['env'])
    hooks = data.setdefault('hooks', {})
    for event in list(hooks):
        kept = [group for group in hooks[event] if not any(_our_hook(h.get('command', '')) for h in group.get('hooks', []))]
        if kept:
            hooks[event] = kept
        else:
            del hooks[event]
    for event, groups in wanted['hooks'].items():
        hooks.setdefault(event, []).extend(groups)
    return data


def claude_hooks(home):
    """Write the hooks of raspy into ~/.claude/settings.json where no managed settings hold them."""
    if managed_hooks():
        return []
    path = home / '.claude/settings.json'
    try:
        data = json.loads(path.read_text()) if path.is_file() else {}
    except ValueError:
        return [f'{path}: not valid JSON; left alone (the hooks of the plugin rules are not in it)']
    if not isinstance(data, dict):
        return [f'{path}: unexpected shape; left alone']
    new = merged_settings(data)
    if new != data:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + '.new')
        tmp.write_text(json.dumps(new, indent=2) + '\n')
        os.replace(tmp, path)
    return []


def claude_hooks_status(home):
    if managed_hooks():
        return []
    path = home / '.claude/settings.json'
    try:
        data = json.loads(path.read_text()) if path.is_file() else {}
    except ValueError:
        data = None
    if not isinstance(data, dict) or merged_settings(data) != data:
        return [f'{path}: the hooks of the plugin rules are missing or old (no managed settings hold them)']
    return []


OWNER_WORDS = 'skills/develop/owner-words.md'
# The values of one machine for the session entry: the names of the owner and of the roles, and the rules that only
# this machine has. The public base (skills/develop of this plugin) names them by general terms.
MACHINE_VALUES = 'skills/develop/machine.md'
ENTRY = 'develop'


def session_entry(release):
    """The folder of the session entry that a home gets: the skill develop of the release when it has one (a release
    from before the public base), else the public base, a skill of this plugin."""
    base = raspy_home() / 'plugins/rules/skills' / ENTRY
    return wanted_skills(release).get(ENTRY, release / 'skills' / ENTRY if release is not None else base)


def values_folder(release, values=None):
    """The folder of the values of a machine: the folder that --values names, else skills/develop of the release,
    else None. It holds machine.md (the names for the general terms) and owner-words.md (the words of the owner)."""
    if values is not None:
        return Path(values)
    return release / 'skills/develop' if release is not None else None


def machine_values(release, values=None):
    """The values file of the machine for the session entry, or None when there is none."""
    folder = values_folder(release, values)
    path = folder / Path(MACHINE_VALUES).name if folder is not None else None
    return path if path is not None and path.is_file() else None


def words_file(release, values=None):
    folder = values_folder(release, values)
    return folder / Path(OWNER_WORDS).name if folder is not None else None


def owner_words(release, values=None):
    """The owner's word list and the ask-first rule (one source file), or ''."""
    path = words_file(release, values)
    return path.read_text().strip() if path is not None and path.is_file() else ''


# A part that an earlier setup wrote by hand in its own markers, with the heading of its text in the block. The copy
# goes when the block gives the part, so that each part has one source.
HAND_COPIES = {'output-rule': '## Output format', 'break-the-loop': '## Break the loop'}


def output_format(entry):
    """The part "Output format" of the session entry, for a client that has no include."""
    match = re.search(r'^## Output format\n.*?(?=^## |\Z)', entry.read_text(), re.M | re.S)
    return match.group(0).strip() if match else ''


def drop_hand_copies(text, given):
    """The text without each hand-made copy of a part that `given` holds."""
    for name, heading in HAND_COPIES.items():
        if re.search(rf'^{re.escape(heading)}$', given, re.M):
            text = re.sub(rf'<!-- {name}: begin.*?<!-- {name}: end -->\n*', '', text, flags=re.S)
    return text


def block(kind, release, values=None):
    entry = session_entry(release) / 'SKILL.md'
    words = owner_words(release, values)
    words_path = words_file(release, values)
    values = machine_values(release, values)
    if kind == 'claude':
        first = f'@{entry}'
        # Claude Code follows the include, so an activation updates the values and the words with no reinstall.
        values = f'@{values}' if values else ''
        words = f'@{words_path}' if words else ''
    else:
        first = (f'At session start, on resume and when the task changes, read and apply {entry} '
                 '(the shared session entry).')
        values = values.read_text().strip() if values else ''
    # The values of the machine follow the entry at once: they give the names for its general terms.
    form = '' if kind == 'claude' or not entry.is_file() else output_format(entry)
    parts = [BEGIN, first] + (['', form] if form else []) + (['', values] if values else []) + ['', COMMIT_RULE, '', NAMING_RULE]
    if words:
        parts += ['', words]
    return '\n'.join(parts + [END])


def write_block(path, text, given=''):
    """Put the marked block in the file, replacing an earlier one. A hand-made copy of a part that the block or
    `given`, the text of its includes, holds goes; everything else stays."""
    old = path.read_text() if path.exists() else ''
    marked = drop_hand_copies(old, text + '\n' + given)
    if BEGIN in marked and END in marked:
        head, rest = marked.split(BEGIN, 1)
        tail = rest.split(END, 1)[1]
        new = head + text + tail
    else:
        new = (marked.rstrip('\n') + '\n\n' if marked.strip() else '') + text + '\n'
    if new != old:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + '.new')
        tmp.write_text(new)
        os.replace(tmp, path)


def prompt_files(home):
    """Every global prompt file in a home that gets the block, with its kind."""
    files = [(home / '.claude/CLAUDE.md', 'claude'), (home / '.codex/AGENTS.md', 'codex')]
    files += [(path / 'CLAUDE.md', 'claude') for path in sorted((home / '.claude-accounts').glob('*/'))
              if (path / 'settings.json').exists() or (path / '.claude.json').exists()]
    if (home / '.pi/agent').is_dir():
        files.append((home / '.pi/agent/APPEND_SYSTEM.md', 'pi'))
    return files


def install(home, release, role=None, values=None):
    notes = link_skills(home, release, role)
    if not role:
        notes += link_agents(home, release)
    notes += codex_rules(home, release)
    codex_config(home)
    notes += codex_title_hook(home, release)
    notes += codex_guard_hook(home, release)
    notes += pi_title_extension(home, release)
    sources = (session_entry(release) / 'SKILL.md', machine_values(release, values), words_file(release, values))
    given = '\n'.join(path.read_text() for path in sources if path and path.is_file())
    for path, kind in prompt_files(home):
        write_block(path, block(kind, release, values), given)
    notes += pi_guard(home, release)
    if not role:
        notes += antigravity(home, release)      # after the prompt files: the rules of Antigravity are a link to one
    notes += hooks_setting(home, release)
    notes += claude_hooks(home)
    return notes


def status(home, release, role=None, values=None):
    """Problems, one line each; empty when the home is fully equipped."""
    out = []
    for rel in SKILL_DIRS:
        for name, folder in wanted_skills(release, role).items():
            path = home / rel / name
            if not (path.is_symlink() and os.readlink(path) == str(folder)):
                out.append(f'{path}: not linked to {folder}')
    for rel in OLD_SKILL_DIRS:
        base = home / rel
        for path in sorted(base.iterdir()) if base.is_dir() else []:
            if path.is_symlink() and _ours(os.readlink(path)):
                out.append(f'{path}: an old link of raspy (Codex reads ~/.agents/skills)')
    for name, target in ({} if role else wanted_agents(release)).items():
        path = home / '.claude/agents' / f'{name}.md'
        if not (path.is_symlink() and os.readlink(path) == str(target)):
            out.append(f'{path}: not linked to {target}')
    rules = home / '.codex/rules/default.rules'
    if not (rules.is_symlink() and os.readlink(rules) == str(PLUGIN / 'hooks/codex.rules')):
        out.append(f'{rules}: not the rules of raspy')
    guard_entry = codex_guard_status(home)
    if guard_entry:
        out.append(guard_entry)
    for path, kind in prompt_files(home):
        text = path.read_text() if path.exists() else ''
        if BEGIN not in text:
            out.append(f'{path}: no session-entry block')
        elif block(kind, release, values) not in text:
            out.append(f'{path}: session-entry block is out of date')
    if (home / '.pi/agent').is_dir():
        guard = str(PLUGIN / PI_GUARD)
        try:
            listed = json.loads((home / '.pi/agent/settings.json').read_text()).get('extensions', [])
        except (OSError, ValueError, AttributeError):
            listed = []
        if guard not in listed:
            out.append(f'{home / ".pi/agent/settings.json"}: the command guard is not in extensions ({guard})')
    wanted = str(PLUGIN / 'hooks/git')
    current = hooks_path(home)
    if current is None:
        out.append(f'{config_file(home)}: core.hooksPath is not set (the Git hooks of raspy are {wanted})')
    elif current != wanted:
        out.append(f'{config_file(home)}: core.hooksPath is {current}, not {wanted}')
    if not role:
        out += antigravity_status(home, release)
    out += claude_hooks_status(home)
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(prog='ai-guardrails', description=__doc__.split('\n')[0])
    parser.add_argument('command', choices=('install', 'status'))
    parser.add_argument('--home', type=Path, default=Path.home())
    parser.add_argument('--release', default=None,
                        help='the release to point at (default: the activated one); none: the plugins of raspy alone')
    parser.add_argument('--values', type=Path, default=None,
                        help='the folder of the values of the machine (machine.md, owner-words.md); '
                             'default: skills/develop of the release')
    # Assistant is the one role with a home of its own; Engineer and Ops are roles of the owner's home.
    # The name of the role on this machine comes from roles.json (raspy_rules.roles).
    parser.add_argument('--role', choices=(roles.role_names()['assistant'],), default=None,
                        help="link only this role's skills (agents/skills.json)")
    args = parser.parse_args(argv)
    release = None if args.release == 'none' else Path(args.release) if args.release else paths.install()
    if release is None and args.role:
        print('ai-guardrails: a role needs a release: its row is in agents/skills.json of the release', file=sys.stderr)
        return 1
    if release is not None and not (release / 'skills').is_dir():
        print(f'ai-guardrails: no release of a machine layer at {release} (--release none equips a home from raspy alone)',
              file=sys.stderr)
        return 1
    if args.values is not None and not args.values.is_dir():
        print(f'ai-guardrails: no values folder at {args.values}', file=sys.stderr)
        return 1
    try:
        wanted_skills(release, args.role)       # a wrong role table stops the command before it changes the home
    except NoSkill as fault:
        print(f'ai-guardrails: {fault}', file=sys.stderr)
        return 1
    problem = tree_problem()
    if problem:
        print(f'ai-guardrails: {problem}', file=sys.stderr)
        return 1
    if args.command == 'install':
        for note in install(args.home, release, args.role, args.values):
            print(f'ai-guardrails: {note}', file=sys.stderr)
        return 0
    problems = status(args.home, release, args.role, args.values)
    for line in problems:
        print(line)
    return 1 if problems else 0
