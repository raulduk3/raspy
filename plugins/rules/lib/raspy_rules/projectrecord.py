# <!-- spec-names: keep-file -->
"""raspy-project: the project record is the one source of the settings of a project (docs/spec/SDD.md, area PJ).

    raspy-project show   PATH|NAME        the record of a folder or a project, and the registry line that it gives
    raspy-project import [--write]        make or complete a record for each line of the registry (one time)
    raspy-project sync   [--write|--check]  make the registry and the check environment files from the records
    raspy-project connect PATH [--name N] [--ghost [--side DIR]] [--tier T] [--base B] [--check CMD] [--layout L]
                       [--same move|second] [--reason [KEY=]TEXT ...] [--yes]
                                        propose a record for a folder; write it after the owner confirms each value.
                                        Where a record holds a different clone of the repository, the owner answers
                                        first: the record moves to this folder, or this folder gets a second record
    raspy-project set NAME KEY=VALUE ... --reason [KEY=]TEXT ... [--repository R] [--yes]
                                        change settings of a record; an empty value takes a setting out. Each new
                                        value needs a reason: one text for each change, or KEY=TEXT for one key

A record keeps one reason for each setting that the owner confirmed, in the object `reasons` of the record (name,
parts, control) and of each repository (path, layout, git.tier, work.check): SDD-3.18. `connect` writes the reason of
the examination, or the reason of the owner for a value that the owner gave.
    raspy-project examine PATH [--name N] [--json]
                                        each setting of a folder with one value, its source and one reason, and the facts
                                        of the repository; it writes no file
    raspy-project brief  [PATH] [--hook]  the text for an agent at the start of a session in a connected folder

A record is ~/.config/raspy/projects/<name>.json. Beside the fields of the specification tree, a repository
of a record has:

    "remote": "owner/name",          and the record itself:  "parts": ["git", "check", "tree", "control", "loop", "team"]
    "git":  {"tier": 3, "mode": "owner", "base": "develop", "forge": "github", "keep": ["main"], "slots": 2, "large": false},
    "work": {"tracker": "github", "tasks": "md", "decisions": "none", "incoming": "state",
             "check": "bun run check", "check_path": ["~/.bun/bin"], "env": {"NAME": "value"}}

The registry (repos.conf) and the check environment files (env.d/<folder>.sh) stay as files, because the hooks, the
loop and the menu read them. They are made from the records by `sync`; a person changes the record, not the file.
The layout of the specification gives the registry field spec= with the same value, and each line gets its tier, so the personal list
is read for no line.

`connect` writes one record and changes no tracked file of the repository: it only reads the repository with Git
(SDD-PJ-05). `examine` gives the rows that `connect` proposes (SDD-3.14); a setting that no fact and no default gives is
open, and `connect --yes` refuses while a setting is open. `brief` reads the record and the rules below; it reads no instruction file of the repository (SDD-PJ-07).
"""
import argparse
import difflib
import importlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys

from raspy_spec import specnames as sn
from raspy_spec import spectree
from . import paths, tiers

# A record of @1 names the places of the specification with the old names (sdd: the requirements, tdd: the design);
# a record of @2 with the new names (srs: the requirements, sdd: the design). This module keeps the schema of each
# record that it changes, and writes @2 only for a new record of a folder whose tree has the new names.
SCHEMA = 'raspy.spec-tree@1'
SCHEMA_V2 = SCHEMA[:-1] + '2'
HEAD = '# Made by raspy-project sync from the project records. Do not edit: change the record, then run raspy-project sync.'
GIT = {'tier': int, 'mode': str, 'base': str, 'forge': str, 'keep': list, 'slots': int, 'large': bool}
WORK = {'tracker': str, 'tasks': str, 'decisions': str, 'incoming': str, 'check': str, 'check_path': list, 'env': dict}
NAME = re.compile(r'[A-Za-z_][A-Za-z0-9_]*')
# The parts of the platform that a record can turn on (SDD-PJ-03). A record with no list has each part on, and the
# control of the specification as its field `control` says. The registry carries each other part that is off.
PARTS = ('git', 'check', 'tree', 'control', 'loop', 'team')


def parts_off(record_file, data):
    parts = data.get('parts')
    if parts is None:
        return []
    if not isinstance(parts, list) or any(p not in PARTS for p in parts):
        raise Refused(f'{record_file}: parts is a list of: {", ".join(PARTS)}')
    return [p for p in PARTS if p not in parts and p != 'control']


class Refused(Exception):
    pass


def projects_dir():
    return Path(paths.variable('PROJECTS') or paths.settings() / 'projects')


def env_dir():
    return Path(paths.variable('ENV_DIR') or paths.settings() / 'env.d')


def place_fields(schema):
    """{sn.REQ: field, sn.DESIGN: field}: the place fields of a record of this schema (as spectree.record_fields)."""
    return sn.RECORD_FIELDS[sn.SCHEMA_V2 if isinstance(schema, str) and schema.endswith('@2') else sn.SCHEMA_V1]


def vocabulary_of(folder):
    """sn.OLD or sn.NEW for the files that Git tracks in a folder (a folder outside Git: its files)."""
    root = Path(folder)
    if not root.is_dir():
        return sn.OLD
    tracked = git_out(root, 'ls-files', '-co', '--exclude-standard').splitlines()
    return sn.vocabulary(tracked or [str(p.relative_to(root)) for p in root.rglob('*') if '.git' not in p.relative_to(root).parts])


def checkout(record_file, repo):
    return str((Path(record_file).parent / Path(repo.get('path', '')).expanduser()).resolve())


def load_records():
    """[(file, data)] for each record, by name. A file that is no JSON object is a problem of that file."""
    out = []
    folder = projects_dir()
    for file in sorted(folder.glob('*.json')) if folder.is_dir() else []:
        try:
            data = json.loads(file.read_text())
        except ValueError as error:
            raise Refused(f'{file}: {error}') from None
        if not isinstance(data, dict) or not isinstance(data.get('repositories'), list):
            raise Refused(f'{file}: a record is an object with a list of repositories')
        out.append((file, data))
    return out


def registry_line(record_file, repo, off=()):
    """The repos.conf line of one repository of a record, or None when the record gives no Git settings for it."""
    git, work = repo.get('git'), repo.get('work') or {}
    if not isinstance(git, dict) or not repo.get('remote'):
        return None
    where = f'{record_file}: repository {repo.get("name")}'
    for section, kinds in ((git, GIT), (work, WORK)):
        for key, value in section.items():
            if key not in kinds or not isinstance(value, kinds[key]) or (kinds[key] is int and isinstance(value, bool)):
                raise Refused(f'{where}: {"git" if section is git else "work"}.{key} is unknown or has the wrong type')
    for key in ('tier', 'mode'):
        if key not in git:
            raise Refused(f'{where}: git.{key} is necessary')
    fields = [repo['remote'], checkout(record_file, repo), git['mode']] + ([git['base']] if git.get('base') else [])
    pairs = {'tier': git['tier'], 'forge': git.get('forge'), 'tracker': work.get('tracker'), 'tasks': work.get('tasks'),
             'slots': git.get('slots'), 'large': None if 'large' not in git else int(git['large']),
             'keep': ','.join(git['keep']) if git.get('keep') else None,
             # One source for the layout: the registry field follows the record (the two were set apart before).
             'spec': repo.get('layout') or 'single',
             'decisions': work.get('decisions'), 'incoming': work.get('incoming'), 'off': ','.join(off) or None}
    if work.get('tracker') == 'side':   # a ghost project: the tasks are in the side folder that also holds its specification
        if not repo.get('spec_root'):
            raise Refused(f'{where}: work.tracker is side, so the repository needs spec_root, the side folder')
        pairs['side'] = str((Path(record_file).parent / Path(repo['spec_root']).expanduser()).resolve())
    line = ' '.join(fields + [f'{key}={value}' for key, value in pairs.items() if value is not None])
    try:
        tiers.parse_line(line)
    except ValueError as error:
        raise Refused(f'{where}: {error}: {line}') from None
    return line


def env_text(record_name, repo):
    """The check environment file of one repository, or None when the record states no check setting."""
    work = repo.get('work') or {}
    rows = []
    if work.get('check_path'):
        folders = ':'.join(str(Path(p).expanduser()) for p in work['check_path'])
        rows.append(f'export PATH={shlex.quote(folders)}:"$PATH"')
    for key, value in sorted((work.get('env') or {}).items()):
        if not NAME.fullmatch(key) or not isinstance(value, str):
            raise Refused(f'record {record_name}: work.env.{key} is no variable name with a text value')
        rows.append(f'export {key}={shlex.quote(str(Path(value).expanduser()) if value.startswith("~") else value)}')
    if work.get('check'):
        rows.append(f'export RASPY_CHECK={shlex.quote(work["check"])}')
    if not rows:
        return None
    return '\n'.join([HEAD.replace('the project records', f'the project record {record_name}')] + rows) + '\n'


def generated():
    """(the text of the registry, {name of an environment file: text}, the checkouts that the records hold)."""
    lines, envs, seen = [], {}, {}
    for file, data in load_records():
        for repo in data['repositories']:
            if not isinstance(repo, dict):
                raise Refused(f'{file}: a repository is an object')
            line = registry_line(file, repo, parts_off(file, data))
            if line is None:
                continue
            folder = checkout(file, repo)
            if folder in seen:
                raise Refused(f'{folder} is in two records: {seen[folder]} and {file.name}')
            seen[folder] = file.name
            lines.append(line)
            text = env_text(data.get('name', file.stem), repo)
            if text:
                envs[Path(folder).name + '.sh'] = text
    return '\n'.join([HEAD] + lines) + '\n', envs, seen


def read_env(file):
    """A check environment file that a person wrote -> (check_path, env), or None when a line is not `export NAME=value`."""
    path, env = [], {}
    for row in file.read_text().splitlines():
        row = row.strip()
        if not row or row.startswith('#'):
            continue
        found = re.fullmatch(r'export ([A-Za-z_][A-Za-z0-9_]*)=(.*)', row)
        if not found:
            return None
        try:
            parts = shlex.split(found.group(2))
        except ValueError:
            return None
        if len(parts) != 1 or '`' in parts[0] or '$(' in parts[0]:
            return None
        key, value = found.group(1), parts[0].replace('$HOME', '~').replace('${HOME}', '~')
        if key == 'PATH':
            folders = value.split(':')
            if folders[-1] not in ('$PATH', '${PATH}') or any('$' in f for f in folders[:-1]):
                return None
            path += folders[:-1]
        elif '$' in value or key == 'RASPY_CHECK':
            return None
        else:
            env[key] = value
    return path, env


def short(path):
    home = str(Path.home())
    return '~' + path[len(home):] if path == home or path.startswith(home + os.sep) else path


def imported():
    """{record file: data} with a record for each line of the registry. A record that exists keeps each field that it has."""
    records = {file: data for file, data in load_records()}
    by_folder = {checkout(file, repo): (file, repo) for file, data in records.items() for repo in data['repositories']}
    names = {file.stem for file in records}
    notes = []
    for entry in tiers.read_conf():
        full = tiers.complete(entry)
        folder = str(Path(entry['path']).resolve())
        if folder in by_folder:
            file, repo = by_folder[folder]
        else:
            name = entry['repo'].rpartition('/')[2].lower()
            if name in names:
                name = entry['repo'].replace('/', '-').lower()
            names.add(name)
            file = projects_dir() / f'{name}.json'
            vocab = vocabulary_of(folder)
            single = Path(folder, sn.PLACES['single'][vocab][sn.REQ]).is_file()
            layout = full['spec'] if full['spec'] != 'single' else ('single' if single else 'none')
            repo = {'name': name, 'path': short(folder), 'layout': layout}
            schema = SCHEMA_V2 if new_names(folder) else SCHEMA
            if layout == 'sections':
                # A record with the layout sections needs the two folders (record_of). The registry line does not
                # name them, so the files of the folder give them; with no such folders the record has no layout.
                found, req, design = spec_of(folder)
                fields = place_fields(schema)
                if found == 'sections':
                    repo.update({fields[sn.REQ]: req, fields[sn.DESIGN]: design})
                else:
                    repo['layout'] = 'none'
                    notes.append(f'{entry["repo"]}: the registry says spec=sections, but {folder} does not show the two '
                                 'folders of that layout; the record has the layout none until you connect the specification')
            records[file] = {'schema': schema, 'name': name, 'top': None, 'repositories': [repo]}
            by_folder[folder] = (file, repo)
            if not Path(folder).is_dir():
                notes.append(f'{entry["repo"]}: the folder {folder} does not exist')
        if 'spec' in entry and entry['spec'] != repo.get('layout'):   # a line that states no spec= says nothing of the layout
            notes.append(f'{entry["repo"]}: the registry says spec={entry["spec"]} and the record says layout {repo.get("layout")}; the record wins')
        repo.setdefault('remote', entry['repo'])
        git = repo.setdefault('git', {})
        for key, value in (('tier', int(full['tier'])), ('mode', full['mode']), ('base', full['base']), ('forge', full['forge']),
                           ('keep', [k for k in full['keep'].split(',') if k]), ('slots', int(full['slots'])),
                           ('large', full['large'] == '1')):
            if value not in ('', []):
                git.setdefault(key, value)
        work = repo.setdefault('work', {})
        for key in ('tracker', 'tasks', 'decisions', 'incoming'):
            work.setdefault(key, full[key])
        env_file = env_dir() / (Path(folder).name + '.sh')
        if env_file.is_file() and HEAD.split(' from ')[0] not in env_file.read_text():
            read = read_env(env_file)
            if read is None:
                notes.append(f'{env_file}: a line is not `export NAME=value`; this file is not in the record, and sync will not write it')
            else:
                if read[0]:
                    work.setdefault('check_path', read[0])
                if read[1]:
                    work.setdefault('env', read[1])
    return records, notes


def differences(registry, envs):
    """[(file, the text of today, the new text)] for each file that sync changes."""
    out = []
    conf = tiers.conf_path()
    now = conf.read_text() if conf.is_file() else ''
    if now != registry:
        out.append((conf, now, registry))
    for name, text in sorted(envs.items()):
        file = env_dir() / name
        now = file.read_text() if file.is_file() else ''
        if now != text:
            out.append((file, now, text))
    return out


def sync(args):
    registry, envs, seen = generated()
    for entry in tiers.read_conf():
        if str(Path(entry['path']).resolve()) not in seen:
            raise Refused(f'the registry line of {entry["repo"]} has no record with Git settings; run raspy-project import --write first')
    changed = differences(registry, envs)
    for file, now, new in changed:
        if args.write:
            file.parent.mkdir(parents=True, exist_ok=True)
            if now and not now.startswith(HEAD.split(' from ')[0]):   # a file that a person wrote: keep its notes one time
                kept = file.with_name(file.name + '.by-hand')
                if not kept.exists():
                    kept.write_text(now)
                    print(f'kept: {kept}')
            file.write_text(new)
            print(f'written: {file}')
        else:
            sys.stdout.writelines(difflib.unified_diff(now.splitlines(True), new.splitlines(True), str(file), 'from the records', n=0))
    if not changed:
        print('The registry and the check environment files are equal to the records.')
    elif not args.write:
        print(f'{len(changed)} files differ from the records. Write them with: raspy-project sync --write')
    return 1 if changed and args.check else 0


def do_import(args):
    records, notes = imported()
    before = {file: (json.loads(file.read_text()) if file.is_file() else None) for file in records}
    changed = [file for file, data in records.items() if data != before[file]]
    for file in changed:
        if args.write:
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text(json.dumps(records[file], indent=2) + '\n')
        print(f'{"written" if args.write else "to write"}: {file}  ({"new" if before[file] is None else "Git and work settings added"})')
    for note in notes:
        print(f'note: {note}')
    if not changed:
        print('Each line of the registry has a record with its settings.')
    elif not args.write:
        print(f'{len(changed)} records to write. Write them with: raspy-project import --write')
    return 0


def show(args):
    target = args.target
    wanted = str(Path(target).expanduser().resolve())
    common = tiers.identity(wanted)
    for file, data in load_records():
        for repo in data['repositories']:
            folder = checkout(file, repo)
            if data.get('name') == target or folder == wanted or (common and tiers.identity(folder) == common):
                print(f'record: {file}')
                print(json.dumps(repo, indent=2))
                print(f'parts that are on: {", ".join(data["parts"]) if "parts" in data else "each part; the control as the field control says"}')
                print(f'registry line: {registry_line(file, repo, parts_off(file, data)) or "none: the record has no Git settings"}')
                if data.get('name') != target:
                    return 0
    if not any(data.get('name') == target for _, data in load_records()):
        print(f'no record holds {target}', file=sys.stderr)
        return 1
    return 0


# ---------- connect a folder (SDD-PJ-05) and tell a session its rules (SDD-PJ-07) ----------

LAYOUTS = ('single', 'domains', 'sections', 'none')
PROJECT = re.compile(r'[A-Za-z0-9_][A-Za-z0-9._-]*')
# The landing rule of each tier (docs/source-control.md) and the rule of each part that is on (SDD-PJ-04).
LANDING = {
    0: 'no Git: no refs and no landing',
    1: 'solo trunk: work on the base branch and fast-forward it; push is allowed',
    2: 'personal shared: one goal branch; the owner lands it with raspy-implement land',
    3: 'protected company: one goal branch; one push, then one draft pull request; the owner merges',
    4: 'fork: one local/* patch branch; never push upstream',
}
RULES = {
    'git': 'the Git hooks and the guard apply the rules of the tier',
    'check': 'a stop runs the full check (hooks/check-once.sh) on a changed tree',
    'tree': 'raspy-spec compiles the specification tree',
    'control': 'change the specification only with the raspy-spec write commands; the guard refuses an edit',
    'loop': 'the loop starts, dispatches, folds and lands the work of a goal',
    'team': 'the seats of a team can start in the project',
}


def git_out(folder, *args):
    """The output of a Git command that only reads, or '' when it fails."""
    done = subprocess.run(['git', '-C', str(folder), *args], capture_output=True, text=True)
    return done.stdout.strip() if done.returncode == 0 else ''


def remote_of(url, folder):
    """(owner/name, forge, mode) from the URL of origin. A folder with no origin gets local/<folder>."""
    found = re.search(r'([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(\.git)?/?$', url or '')
    name = f'{found.group(1)}/{found.group(2)}' if found else f'local/{Path(folder).name}'
    if not url:
        return name, 'none', 'local'
    return (name, 'github', 'owner') if 'github.com' in url else (name, 'bare', 'local')


def check_of(folder):
    """The check command that hooks/check-once.sh finds in a repository, in the same order; '' when there is none."""
    root = Path(folder)
    if (root / 'bin/check').is_file() and os.access(root / 'bin/check', os.X_OK):
        return 'bin/check'
    try:
        if isinstance(json.loads((root / 'package.json').read_text()).get('scripts', {}).get('check'), str):
            return 'bun run check'
    except (OSError, ValueError, AttributeError):
        pass
    if (root / 'scripts/check').is_file() and os.access(root / 'scripts/check', os.X_OK):
        return 'scripts/check'
    return ''


def spec_of(folder):
    """(layout, requirements, design) that the files of a folder show: the default paths of a layout, else one file of
    the requirements and one file of the design that Git tracks (new names: SRS.md and SDD.md; old names: SDD.md and
    TDD.md). The two places are '' where the layout gives them. vocabulary_of() gives the names of the folder."""
    root = Path(folder)
    vocab = vocabulary_of(root)
    single, sections = sn.PLACES['single'][vocab], sn.PLACES['sections'][vocab]
    if (root / 'docs/spec/index.json').is_file():
        return 'domains', '', ''
    if (root / single[sn.REQ]).is_file():
        return 'single', '', ''
    if vocab == sn.NEW and all((root / 'docs/spec' / sections[k]).is_dir() for k in (sn.REQ, sn.DESIGN)):
        return 'sections', f'docs/spec/{sections[sn.REQ]}', f'docs/spec/{sections[sn.DESIGN]}'
    lower = {k: sections[k].lower() for k in sections}   # an old tree has the sections in docs/spec/sdd and docs/spec/tdd
    if vocab == sn.OLD and all((root / 'docs/spec' / lower[k]).is_dir() for k in (sn.REQ, sn.DESIGN)):
        return 'sections', f'docs/spec/{lower[sn.REQ]}', f'docs/spec/{lower[sn.DESIGN]}'
    files = git_out(root, 'ls-files').splitlines() if root.is_dir() else []
    names = [Path(single[k]).name.upper() for k in (sn.REQ, sn.DESIGN)]
    req = [f for f in files if Path(f).name.upper() == names[0]]
    design = [f for f in files if Path(f).name.upper() == names[1]]
    if len(req) == 1 and len(design) == 1:
        return 'single', req[0], design[0]
    return 'none', '', ''


def side_of(file, repo):
    return str((Path(file).parent / Path(repo['spec_root']).expanduser()).resolve()) if repo.get('spec_root') else ''


def new_names(folder):
    """True where a record of this folder has the schema of the new names (SRS-PJ-14): its tracked files have the new
    names, or it has no specification file, so that a new specification gets the new names (SRS-SW-16 of the plugin spec)."""
    return Path(folder).is_dir() and (vocabulary_of(folder) == sn.NEW or spec_of(folder)[0] == 'none')


def record_at(folder):
    """(record file, data, repository) of the record that holds a folder: the checkout, a folder in it, a worktree of
    it, or the side folder. None when no record holds it."""
    folder = Path(folder).expanduser().resolve()
    places = []
    for file, data in load_records():
        for repo in data['repositories']:
            if isinstance(repo, dict):
                places += [(Path(place), (file, data, repo)) for place in (checkout(file, repo), side_of(file, repo)) if place]
    for place, held in places:
        if folder == place or place in folder.parents:
            return held
    common = tiers.identity(folder)   # a worktree outside the checkout: the same Git repository
    for place, held in places if common else []:
        if tiers.identity(place) == common:
            return held
    return None


def proposal(args):
    """(checkout, {key: value}, the open keys) that connect proposes for a folder. The values are the rows of the
    examination (SDD-3.14), so the two commands give the same values. It runs only Git commands that read."""
    folder, common = main_checkout(args.path)
    held = record_at(folder)
    if held:
        raise Refused(f'the record {held[0]} already holds {folder}; change that record with raspy-project set, or see it with: '
                      f'raspy-project show {folder}')
    name = args.name or folder.name.lower()
    if not PROJECT.fullmatch(name):
        raise Refused(f'{name} is no project name; give --name with letters, digits, ".", "_" and "-"')
    if (projects_dir() / f'{name}.json').exists():
        raise Refused(f'the record {name}.json exists for a different folder; give --name')
    rows = {(row['level'], row['key']): row for row in proposed_rows(folder, common, name, args.ghost, args.side)}
    fields = place_fields(rows[P, 'schema']['value'])
    keys = [('name', (P, 'name')), ('remote', (R, 'remote')), ('tier', (R, 'git.tier')), ('mode', (R, 'git.mode')),
            ('base', (R, 'git.base')), ('forge', (R, 'git.forge')), ('tracker', (R, 'work.tracker')),
            ('decisions', (R, 'work.decisions')), ('check', (R, 'work.check')), ('tasks', (R, 'work.tasks'))]
    keys += [('side', (R, 'spec_root'))] if args.ghost else []
    keys += [('layout', (R, 'layout')), (fields[sn.REQ], (R, fields[sn.REQ])), (fields[sn.DESIGN], (R, fields[sn.DESIGN]))]
    values = {key: '' if rows[at]['value'] is None else rows[at]['value'] for key, at in keys}
    still_open = [key for key, at in keys if rows[at]['source'] == OPEN]
    # The reason of each value, by the key that the record gives it (SDD-3.18): the reason of the examination row, or
    # the reason of the owner for a value that the owner gave.
    labels = {key: at[1] for key, at in keys}
    reasons = {labels[key]: rows[at]['reason'] for key, at in keys}
    reasons.update({'path': rows[R, 'path']['reason'], 'work.incoming': rows[R, 'work.incoming']['reason']})
    keyed, general = given_reasons(args.reason, rows[P, 'schema']['value'])
    for key in ('tier', 'base', 'check', 'layout'):
        if getattr(args, key) is not None:   # the owner gives the value: the setting is not open
            values[key] = getattr(args, key)
            still_open = [k for k in still_open if k != key]
            reasons[labels[key]] = general or BY_OWNER
    reasons.update(keyed)
    return folder, values, still_open, reasons, labels


def record_of(folder, values, reasons=None):
    """The record of one repository from the values that the owner confirmed, with the reason of each setting that the
    record states (SRS-PJ-21). A wrong value stops it."""
    if str(values['tier']) not in ('0', '1', '2', '3', '4'):
        raise Refused(f'tier is {values["tier"]}; use 0, 1, 2, 3 or 4')
    if values['layout'] not in LAYOUTS:
        raise Refused(f'layout is {values["layout"]}; use one of {", ".join(LAYOUTS)}')
    # The values of connect name the places as the tree does: srs and sdd give a record of @2, sdd and tdd of @1.
    schema = SCHEMA_V2 if 'srs' in values else SCHEMA
    fields = place_fields(schema)
    if values['layout'] == 'sections' and not (values.get(fields[sn.REQ]) and values.get(fields[sn.DESIGN])):
        raise Refused(f'the sections layout needs {fields[sn.REQ]} and {fields[sn.DESIGN]}: the folder of the requirements (SRS) '
                      'and the folder of the design (SDD)')
    if not PROJECT.fullmatch(values['name']) or (projects_dir() / f'{values["name"]}.json').exists():
        raise Refused(f'{values["name"]} is no free project name')
    repo = {'name': values['name'], 'path': short(str(folder)), 'layout': values['layout']}
    for key in (fields[sn.REQ], fields[sn.DESIGN]):
        if values.get(key):
            repo[key] = values[key]
    if values.get('side'):
        repo['spec_root'] = short(values['side'])
    repo['remote'] = values['remote']
    repo['git'] = {'tier': int(values['tier']), 'mode': values['mode'], 'base': values['base'], 'forge': values['forge']}
    if not values['base']:   # tier 0 has no base
        del repo['git']['base']
    repo['work'] = {'tracker': values['tracker'], 'tasks': values.get('tasks') or 'md', 'decisions': values['decisions'], 'incoming': 'state'}
    if values['check']:
        repo['work']['check'] = values['check']
    file = projects_dir() / f'{values["name"]}.json'
    registry_line(file, repo)   # the parser of tiers.py examines each Git and work value
    data = {'schema': schema, 'name': values['name'], 'top': None, 'repositories': [repo]}
    if reasons:
        stated = [key for key in repo if key not in ('name', 'git', 'work')] + [f'git.{key}' for key in repo['git']] + [f'work.{key}' for key in repo['work']]
        repo['reasons'] = {key: reasons[key] for key in stated if reasons.get(key)}
        if reasons.get('name'):
            data['reasons'] = {'name': reasons['name']}
    return file, data


def connect(args):
    folder, common = main_checkout(args.path)
    clones = same_repository(folder) if common and not record_at(folder) else []
    answer = args.same
    if clones and answer is None:   # SRS-PJ-13: a moved clone and a fork look equal, so the owner answers
        print(f'A record holds a clone of the repository in {folder}:')
        for clone in clones:
            print(f'  {clone["file"]}: {clone["folder"]}{"" if clone["exists"] else " (this folder does not exist)"}; '
                  f'it shares {" and ".join(clone["shares"])}')
        print('Give one answer: --same move (the record moves to this folder; --name gives it a new name) or '
              '--same second (the two folders are two projects, and this folder gets a record with its own name).')
        if not sys.stdin.isatty():
            print('Nothing written.')
            return 0
        answer = input('move or second: ').strip().lower()
        if answer not in ('move', 'second'):
            print('Nothing written.')
            return 0
    if clones and answer == 'move':
        if len(clones) > 1:
            raise Refused('more than one record holds a clone of this repository; change one record with raspy-project set')
        other = [flag for flag, value in (('--tier', args.tier), ('--base', args.base), ('--check', args.check),
                                          ('--layout', args.layout), ('--ghost', args.ghost), ('--side', args.side))
                 if value not in (None, False)]
        if other:   # SRS-PJ-13: a move changes the folder and the remote name only
            raise Refused(f'--same move changes only the folder and the remote name of the record; it does not use {", ".join(other)}. '
                          f'Move the record first, then change each other value with: raspy-project set {clones[0]["data"].get("name")} KEY=VALUE')
        pairs = [('path', str(folder)), ('remote', remote_of(git_out(folder, 'remote', 'get-url', 'origin'), folder)[0])]
        pairs += [('name', args.name)] if args.name else []
        keyed, general = given_reasons(args.reason, clones[0]['data'].get('schema'))
        moved = {'path': 'the owner moved the record to this clone of the repository', 'remote': 'the address of origin of this clone',
                 'name': BY_OWNER}
        return write_change(clones[0]['file'], clones[0]['data'], clones[0]['repo'], pairs, args.yes,
                            {key: general or text for key, text in moved.items()} | keyed)
    folder, values, still_open, reasons, labels = proposal(args)
    print(f'Proposed record for {folder}. The repository gets no file.')
    for key, value in values.items():
        print(f'  {key}: {"(open)" if key in still_open else value if value != "" else "(none)"}')
    if still_open:
        print(f'Open settings: {", ".join(still_open)}. See each one with its candidates: raspy-project examine {folder}')
    if not args.yes:
        if not sys.stdin.isatty():
            print('Nothing written. Run connect in a terminal to confirm each value, or give --yes.')
            return 0
        print('Confirm each value: push Enter to keep it, type a new value, or type - for none.')
        for key in values:
            answer = input(f'  {key} [{"open" if key in still_open else values[key]}]: ').strip()
            values[key] = '' if answer == '-' else (answer or values[key])
            if answer:
                still_open = [k for k in still_open if k != key]
                reasons[labels[key]] = input(f'    reason [{BY_OWNER}]: ').strip() or BY_OWNER
    if still_open:   # SRS-PJ-12: no value is written for a setting that nothing gives
        raise Refused(f'open settings: {", ".join(still_open)}; give a value for each one, or say that the project has none '
                      '(for the check: --check CMD, or --check "" for none)')
    if not args.yes:
        if input('Write the record? [y/N] ').strip().lower() not in ('y', 'yes'):
            print('Nothing written.')
            return 0
    file, data = record_of(folder, values, reasons)
    if values.get('side'):   # the side folder is the top folder of its own Git repository, outside the checkout
        side = Path(values['side'])
        if side == folder or folder in side.parents:
            raise Refused(f'the side folder {side} is in the checkout; it must be outside the repository')
        if not side.exists():
            side.mkdir(parents=True)
            subprocess.run(['git', 'init', '-q', str(side)], check=True)
            print(f'made: {side} (a new Git repository for the specification and the tasks)')
        elif os.path.realpath(git_out(side, 'rev-parse', '--show-toplevel') or '/') != str(side):
            raise Refused(f'the side folder {side} must be the top folder of its own Git repository')
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(json.dumps(data, indent=2) + '\n')
    print(f'written: {file}')
    print('Next: write the registry line and the check environment file with: raspy-project sync --write')
    return 0


# ---------- examine a folder (SDD-3.14) ----------

# A row is one setting: its level (the project or the repository), its key, one value, one source and one reason.
# The keys of the repository level are the fields of a repository, with `git.` and `work.` before a key of these objects.
P, R = 'project', 'repository'
REPOSITORY, RECORD, DEFAULT, OPEN = 'repository', 'record', 'default', 'open'
LANGUAGES = {'.py': 'Python', '.ts': 'TypeScript', '.tsx': 'TypeScript', '.js': 'JavaScript', '.jsx': 'JavaScript',
             '.mjs': 'JavaScript', '.sh': 'Shell', '.rs': 'Rust', '.go': 'Go', '.rb': 'Ruby', '.java': 'Java', '.kt': 'Kotlin',
             '.swift': 'Swift', '.c': 'C', '.h': 'C', '.cpp': 'C++', '.cs': 'C#', '.php': 'PHP', '.sql': 'SQL'}
BUILD_FILES = ('package.json', 'pyproject.toml', 'setup.py', 'requirements.txt', 'Cargo.toml', 'go.mod', 'Makefile',
               'Gemfile', 'pom.xml', 'build.gradle')
DOCUMENTS = ('README.md', 'README.rst', 'README.txt', 'README', 'CONTRIBUTING.md', 'AGENTS.md', 'CLAUDE.md')
# A line of a document that is one test command.
TEST_COMMAND = re.compile(r'\s*(?:\$ )?`?((?:python3? -m (?:unittest|pytest)|pytest|tox|cargo test|go test|make (?:test|check)|'
                          r'(?:npm|pnpm|yarn|bun)(?: run)? (?:test|check))\b[^`]*?)`?\s*')
# The forms of a key in a line of text: a private key block, a token with a known start, and a long value with letters
# and digits that a name with key, secret, token or password gets.
KEY_FORMS = (re.compile(r'-----BEGIN [A-Z ]*PRIVATE KEY-----'),
             re.compile(r'(?<![A-Za-z0-9])(?:sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|'
                        r'AKIA[0-9A-Z]{16}|xox[abprs]-[A-Za-z0-9-]{10,}|AIza[0-9A-Za-z_-]{30,})'))
KEY_VALUE = re.compile(r'(?i)[\w.-]*(?:key|secret|token|passw(?:or)?d)[\w.-]*["\']?\s*[:=]\s*["\']([A-Za-z0-9_+/=-]{20,})["\']')
TEXT_LIMIT = 1_000_000   # a larger file is not read for the form of a key
GENERAL = 'the default of the platform'
BY_OWNER = 'the owner gave this value'   # the reason of a value that the owner gave with no reason of their own
NO_REASON = 'no reason in the record'    # a value that a record states with no reason (a record of before SDD-3.18, or a hand edit)
# The fields of the form of a record. The owner confirms none of them as a setting, so each one has a fixed reason (SDD-3.18).
FORM = {(P, 'schema'): 'the form of the record: the schema gives the names of the place fields',
        (P, 'top'): 'the form of the record: the top document of the project, or none',
        (P, 'repositories'): 'the form of the record: the repositories that the record holds',
        (R, 'name'): 'the form of the record: the name of the repository in the project'}
REASONS = {
    (P, 'top'): 'the project has no top document',
    (P, 'note'): 'a record needs no note',
    (P, 'control'): 'the control of the specification is off until the owner turns it on',
    (P, 'page'): 'the page of the tree is in the Git folder of the repository',
    (P, 'parts'): 'a record with no list has each part on',
    (P, 'config'): 'the project has no config file of its own in the repository',
    (R, 'title'): 'the name of the repository is its title',
    (R, 'source'): 'the compiler reads the files of the checkout',
    (R, 'test'): 'the compiler runs no test of the repository',
    (R, 'prepare'): 'the tests need no command before them',
    (R, 'spec_root'): 'the specification is in the repository, not in a side folder',
    (R, 'git.keep'): 'the tidy keeps only the base',
    (R, 'git.slots'): 'two worker slots are the default of the loop',
    (R, 'git.large'): 'a worker gets the full checkout',
    (R, 'work.tasks'): 'a task is a Markdown file',
    (R, 'work.decisions'): 'a registered repository keeps no decision record',
    (R, 'work.incoming'): 'the candidates are in the state folder of the platform',
    (R, 'work.check_path'): 'the check needs no folder before the command path',
    (R, 'work.env'): 'the check needs no variable',
}


def setting(level, key, value, source, reason, candidates=None):
    row = {'level': level, 'key': key, 'value': value, 'source': source, 'reason': reason}
    if candidates is not None:
        row['candidates'] = candidates
    return row


def main_checkout(path):
    """(the folder that a command works on, its Git common folder or None): the main checkout of a Git folder, or the
    folder itself where it is in no Git repository (tier 0, SRS-SC-35)."""
    here = Path(path).expanduser().resolve()
    common = tiers.identity(here)
    if not common and not here.is_dir():
        raise Refused(f'{here} is no folder')
    if not common:
        return here, None
    return (Path(common).parent if Path(common).name == '.git' else Path(git_out(here, 'rev-parse', '--show-toplevel') or here)), common


def tracked_files(folder, common):
    """The paths that Git tracks in a checkout; for a folder with no Git, its files."""
    if common:
        return sorted(git_out(folder, 'ls-files').splitlines())
    return sorted(str(p.relative_to(folder)) for p in folder.rglob('*') if p.is_file() and '.git' not in p.relative_to(folder).parts)


def text_lines(folder, path):
    """The lines of a tracked text file, or [] for a link, a large file, a binary file and a file that is not there."""
    file = folder / path
    try:
        if file.is_symlink() or not file.is_file() or file.stat().st_size > TEXT_LIMIT:
            return []
        raw = file.read_bytes()
    except OSError:
        return []
    return [] if b'\0' in raw[:8192] else raw.decode('utf-8', 'replace').splitlines()


def check_candidates(folder, files):
    """[{command, file, line}]: each test command that a build file or a document of the repository states."""
    found, top = [], set(files)

    def add(command, file, line=None):
        if all(row['command'] != command for row in found):
            found.append({'command': command, 'file': file, 'line': line})

    check = check_of(folder)   # the check file of the platform form is the first candidate
    if check:
        add(check, 'package.json' if check == 'bun run check' else check)
    for name in DOCUMENTS:
        for number, line in enumerate(text_lines(folder, name) if name in top else [], 1):
            match = TEST_COMMAND.fullmatch(line)
            if match:
                add(match.group(1).strip(), name, number)
    lines = text_lines(folder, 'package.json') if 'package.json' in top else []
    try:
        scripts = json.loads('\n'.join(lines)).get('scripts') or {}
    except (ValueError, AttributeError):
        scripts = {}
    if isinstance(scripts.get('test'), str):
        manager = next((m for m, lock in (('bun', 'bun.lock'), ('bun', 'bun.lockb'), ('pnpm', 'pnpm-lock.yaml'), ('yarn', 'yarn.lock'))
                        if lock in top), 'npm')
        add(f'{manager} run test', 'package.json', next((n for n, line in enumerate(lines, 1) if '"test"' in line), None))
    for number, line in enumerate(text_lines(folder, 'Makefile') if 'Makefile' in top else [], 1):
        target = re.match(r'(test|check):', line)
        if target:
            add(f'make {target.group(1)}', 'Makefile', number)
    for number, line in enumerate(text_lines(folder, 'pyproject.toml') if 'pyproject.toml' in top else [], 1):
        if line.startswith('[tool.pytest'):
            add('python3 -m pytest -q', 'pyproject.toml', number)
    for name, command in (('pytest.ini', 'python3 -m pytest -q'), ('tox.ini', 'tox'), ('Cargo.toml', 'cargo test'), ('go.mod', 'go test ./...')):
        if name in top:
            add(command, name)
    return found


def guard_module(name):
    """A module of the guard in hooks/ of this plugin. The examination uses its reader of live agents and its secret names."""
    hooks = str(Path(__file__).resolve().parents[2] / 'hooks')
    if hooks not in sys.path:
        sys.path.insert(0, hooks)
    return importlib.import_module(name)


def worktrees_of(folder):
    """[{path, branch, live}]: each worktree of the repository, with the agent processes of other sessions that work in
    it (the reader of the shared worktree rule, SDD-5.7). live is None where the processes cannot be read."""
    out = []
    for line in git_out(folder, 'worktree', 'list', '--porcelain').splitlines():
        if line.startswith('worktree '):
            out.append({'path': line[len('worktree '):], 'branch': None, 'live': []})
        elif line.startswith('branch ') and out:
            out[-1]['branch'] = line[len('branch '):].removeprefix('refs/heads/')
    tops = {os.path.realpath(row['path']): row for row in out}
    try:
        guard = guard_module('guard_git')
        mine, agents = guard.ancestors(), guard.live_agents()
    except Exception:   # no guard in this install, or no process table: the fact is not known
        for row in out:
            row['live'] = None
        return out
    for pid, name, cwd in sorted(agents):   # as the guard: the agent that runs this command is in `mine`; a worker that it started is not
        real = os.path.realpath(cwd)
        if pid in mine or not any(real == top or real.startswith(top.rstrip('/') + '/') for top in tops):
            continue
        top = os.path.realpath(git_out(real, 'rev-parse', '--show-toplevel') or real)   # a nested worktree is a different one
        if top in tops:
            tops[top]['live'].append({'pid': pid, 'name': name})
    return out


def secrets_of(folder, files):
    """[{path, line, kind}]: each tracked file with a secret name (SRS-GD-40) and each tracked line with the form of a
    key. The place only: no text of a line leaves this function."""
    try:
        secret_name = guard_module('guard_files').secret_name
    except Exception:
        secret_name = lambda path: None
    out = []
    for path in files:
        if secret_name(path):
            out.append({'path': path, 'line': None, 'kind': 'a secret name'})
            continue
        for number, line in enumerate(text_lines(folder, path), 1):
            value = KEY_VALUE.search(line)
            if any(form.search(line) for form in KEY_FORMS) or (
                    value and re.search(r'[0-9]', value.group(1)) and re.search(r'[A-Za-z]', value.group(1))):
                out.append({'path': path, 'line': number, 'kind': 'the form of a key'})
    return out


def facts_of(folder, common):
    """The facts of a repository that the owner needs for a decision (SRS-PJ-11)."""
    files = tracked_files(folder, common)
    count = {}
    for path in files:
        language = LANGUAGES.get(Path(path).suffix)
        if language:
            count[language] = count.get(language, 0) + 1
    remotes, branches = [], []
    for line in git_out(folder, 'remote', '-v').splitlines() if common else []:
        name, _, rest = line.partition('\t')
        url, _, kind = rest.rpartition(' ')
        if kind == '(fetch)':   # a login in the address is not printed
            remotes.append({'name': name, 'url': re.sub(r'(?<=://)[^/@]+@', '', url)})
    form = '%(refname:short)%09%(upstream:short)%09%(upstream:track,nobracket)'
    for line in git_out(folder, 'for-each-ref', f'--format={form}', 'refs/heads').splitlines() if common else []:
        name, upstream, track = (line.split('\t') + ['', ''])[:3]
        distance = {word: int(number) for word, number in re.findall(r'(ahead|behind) (\d+)', track)}
        branches.append({'name': name, 'upstream': upstream or None, 'ahead': distance.get('ahead', 0), 'behind': distance.get('behind', 0)})
    return {'languages': [{'language': name, 'files': number} for name, number in sorted(count.items(), key=lambda pair: (-pair[1], pair[0]))],
            'build_files': [name for name in BUILD_FILES if name in files],
            'check_candidates': check_candidates(folder, files),
            'remotes': remotes, 'branches': branches,
            'worktrees': worktrees_of(folder) if common else [{'path': str(folder), 'branch': None, 'live': []}],
            'records_of_clones': [{'record': str(clone['file']), 'folder': clone['folder'], 'exists': clone['exists'], 'shares': clone['shares']}
                                  for clone in same_repository(folder)],
            'secrets': secrets_of(folder, files)}


def default_rows(rows, schema, name):
    """Add a row with the default of the platform for each key of the tables that ROWS does not hold yet."""
    held = {(row['level'], row['key']) for row in rows}

    def add(level, key, value):
        if (level, key) not in held:
            held.add((level, key))
            rows.append(setting(level, key, value, DEFAULT, REASONS.get((level, key), GENERAL)))

    for key in spectree.TOP_FIELDS:
        if key != 'reasons':   # the object of the reasons is no setting
            add(P, key, {'control': False, 'repositories': [name]}.get(key))
    listed = next((row['value'] for row in rows if (row['level'], row['key']) == (P, 'parts')), None)
    control = next((row['value'] for row in rows if (row['level'], row['key']) == (P, 'control')), False)
    for part in PARTS:
        on = part in listed if isinstance(listed, list) else (part != 'control' or control is True)
        add(P, f'parts.{part}', 'on' if on else 'off')
    for key, (_, default) in spectree.repo_fields(schema).items():
        if key not in ('git', 'work', 'reasons'):
            add(R, key, default)
    for key, value in (('keep', []), ('slots', 2), ('large', False)):
        add(R, f'git.{key}', value)
    for key in GIT:
        add(R, f'git.{key}', None)
    for key, value in (('tasks', 'md'), ('decisions', 'none'), ('incoming', 'state'), ('check_path', []), ('env', {})):
        add(R, f'work.{key}', value)
    for key in WORK:
        add(R, f'work.{key}', None)
    return rows


def proposed_rows(folder, common, name, ghost=False, side=None, facts=None):
    """The rows for a folder that no record holds: what connect proposes. A setting that no fact of the repository and
    no default gives has the source open and no value (SRS-PJ-12)."""
    rows = []
    add = lambda *args, **more: rows.append(setting(*args, **more))
    if not PROJECT.fullmatch(name):
        add(P, 'name', None, OPEN, 'the name of the folder is no project name')
    elif (projects_dir() / f'{name}.json').exists():
        add(P, 'name', None, OPEN, 'a record with the name of the folder exists for a different folder')
    else:
        add(P, 'name', name, REPOSITORY, 'the name of the folder in small letters')
    add(R, 'name', name, REPOSITORY, 'one repository: it has the name of the project')
    add(R, 'path', short(str(folder)), REPOSITORY, 'the main checkout of the repository' if common else 'the folder itself: it is in no Git repository')
    if not common:   # tier 0 has no remote, no forge and no base (SRS-SC-35)
        add(R, 'remote', f'local/{name}', DEFAULT, 'a folder with no Git gets a local name')
        add(R, 'git.tier', 0, REPOSITORY, 'the folder is in no Git repository')
        add(R, 'git.mode', 'local', DEFAULT, 'a folder with no Git has no forge')
        add(R, 'git.base', None, DEFAULT, 'tier 0 has no base')
        add(R, 'git.forge', 'none', REPOSITORY, 'the folder is in no Git repository')
        forge = 'none'
    else:
        url = git_out(folder, 'remote', 'get-url', 'origin')
        remote, forge, mode = remote_of(url, folder)
        where = 'origin is a GitHub address' if forge == 'github' else 'origin is no GitHub address' if url else 'the repository has no origin'
        add(R, 'remote', remote, *((REPOSITORY, 'the last two parts of the address of origin') if url else (DEFAULT, 'a repository with no origin gets a local name')))
        if git_out(folder, 'remote', 'get-url', 'upstream'):
            add(R, 'git.tier', 4, REPOSITORY, 'a remote has the name upstream: the repository is a fork')
        else:   # the rule of tiers.py for a folder that no line names
            add(R, 'git.tier', int(tiers.resolve(str(folder))['tier']), DEFAULT, 'the tier of a Git repository that the registry does not hold')
        add(R, 'git.mode', mode, REPOSITORY, where)
        head = git_out(folder, 'symbolic-ref', '--short', 'refs/remotes/origin/HEAD')
        branch = git_out(folder, 'symbolic-ref', '--short', 'HEAD')
        if head:
            add(R, 'git.base', head.partition('/')[2], REPOSITORY, 'the default branch of origin')
        elif branch:
            add(R, 'git.base', branch, REPOSITORY, 'origin states no default branch; this branch is checked out')
        else:
            add(R, 'git.base', None, OPEN, 'origin states no default branch, and no branch is checked out')
        add(R, 'git.forge', forge, REPOSITORY, where)
    add(R, 'work.tracker', 'github' if forge == 'github' else 'files', DEFAULT,
        'GitHub issues are the tracker of a GitHub forge' if forge == 'github' else 'task files are the tracker where the forge is not GitHub')
    if list((folder / 'docs/tasks').glob('*.json')):   # the template of new-repo copies the schema: the repository keeps that format
        add(R, 'work.tasks', 'json', REPOSITORY, 'the task folder holds JSON task files')
    check = check_of(folder)
    if check:
        add(R, 'work.check', check, REPOSITORY, 'the check that the stop check finds first in the repository')
    else:
        candidates = (facts or {}).get('check_candidates')
        add(R, 'work.check', None, OPEN, 'the repository has no check file of the platform',
            candidates=check_candidates(folder, tracked_files(folder, common)) if candidates is None else candidates)
    if ghost:   # a ghost project: the specification and the tasks are in the side folder (SDD-PJ-10)
        place = Path(side or Path.home() / 'dev/rigs' / name).expanduser().resolve()
        layout, req, design = spec_of(place)
        layout = 'single' if layout == 'none' else layout
        rows[:] = [row for row in rows if (row['level'], row['key']) != (R, 'work.tracker')]
        add(R, 'work.tracker', 'side', DEFAULT, 'the tasks of a ghost project are in its side folder')
        add(R, 'work.decisions', 'frozen', DEFAULT, 'only the owner changes the specification of a ghost project')
        add(R, 'spec_root', str(place), DEFAULT, 'the side folder holds the specification, and the repository gets no file')
    else:
        place = folder
        layout, req, design = spec_of(folder)
    vocab = vocabulary_of(place)
    schema = SCHEMA_V2 if new_names(place) else SCHEMA
    fields = place_fields(schema)
    add(P, 'schema', schema, REPOSITORY, 'the tree has an SRS file: the new names' if vocab == sn.NEW
        else 'the folder has no specification file: a new specification gets the new names' if schema == SCHEMA_V2
        else 'the tree has no SRS file: the old names')
    add(R, 'layout', layout, REPOSITORY, 'the folder has no specification file' if layout == 'none' else f'the files of the specification show the layout {layout}')
    for key, value in ((fields[sn.REQ], req), (fields[sn.DESIGN], design)):
        add(R, key, value or None, *((REPOSITORY, 'the one file with this name that Git tracks') if value else (DEFAULT, 'the default place of the layout')))
    return default_rows(rows, schema, name)


def record_rows(file, data, repo):
    """The rows for a folder that a record holds: each value that the record states, and the default for each other key."""
    schema = data.get('schema') if isinstance(data.get('schema'), str) else SCHEMA
    top, own = (level.get('reasons') if isinstance(level.get('reasons'), dict) else {} for level in (data, repo))
    reason = lambda level, held, key: held.get(key) or FORM.get((level, key), NO_REASON)   # noqa: E731
    rows = [setting(P, key, data[key] if key != 'repositories' else [r.get('name') for r in data[key] if isinstance(r, dict)], RECORD, reason(P, top, key))
            for key in spectree.TOP_FIELDS if key in data and key != 'reasons']
    rows += [setting(R, key, repo[key], RECORD, reason(R, own, key)) for key in spectree.repo_fields(schema)
             if key in repo and key not in ('git', 'work', 'reasons')]
    for part, kinds in (('git', GIT), ('work', WORK)):
        section = repo.get(part) if isinstance(repo.get(part), dict) else {}
        rows += [setting(R, f'{part}.{key}', section[key], RECORD, reason(R, own, f'{part}.{key}')) for key in kinds if key in section]
    held = {(row['level'], row['key']) for row in rows}
    folder = checkout(file, repo)
    line = tiers.resolve(folder)   # the values in force: the registry line of the record, or the rule for an unknown folder
    in_force = {'tier': int(line['tier']), 'mode': line.get('mode') or None, 'base': line.get('base') or None,
                'forge': line.get('forge'), 'tracker': line.get('tracker')}
    for key, value in in_force.items():
        at = (R, f'{"git" if key in GIT else "work"}.{key}')
        if at not in held:
            rows.append(setting(*at, value, DEFAULT, 'the registry line of the record gives it' if line.get('registered')
                                else 'the record has no Git settings: the rule for a repository that the registry does not hold'))
    if (R, 'work.check') not in held:
        found = check_of(folder)
        rows.append(setting(R, 'work.check', found or None, *((REPOSITORY, 'the check that the stop check finds first in the repository') if found
                                                              else (DEFAULT, 'the record states no check, and the repository has no check file'))))
    return default_rows(rows, schema, data.get('name', file.stem))


def examination(path, name=None):
    """{folder, record, settings, open, facts} for a folder. It runs only Git commands that read, and it writes no file."""
    folder, common = main_checkout(path)
    facts = facts_of(folder, common)
    held = record_at(folder)
    if held:
        rows = record_rows(*held)
    else:
        rows = proposed_rows(folder, common, name or folder.name.lower(), facts=facts)
    rows.sort(key=lambda row: (row['level'] != P, row['key']))
    return {'folder': str(folder), 'record': str(held[0]) if held else None, 'settings': rows,
            'open': [row['key'] for row in rows if row['source'] == OPEN], 'facts': facts}


def shown(value):
    return '(none)' if value in (None, '', [], {}) else json.dumps(value) if isinstance(value, (list, dict, bool)) else str(value)


def examine(args):
    data = examination(args.path, args.name)
    if args.json:
        print(json.dumps(data, indent=2))
        return 0
    facts = data['facts']
    print(f'Examination of {data["folder"]}. No file is written.')
    print(f'Record: {data["record"] or "none; the settings below are the proposal of connect"}')
    for level in (P, R):
        print(f'Settings of the {level}:')
        for row in (row for row in data['settings'] if row['level'] == level):
            print(f'  {row["key"]}: {"(open)" if row["source"] == OPEN else shown(row["value"])}  [{row["source"]}] {row["reason"]}')
            for found in row.get('candidates') or []:
                print(f'      candidate: {found["command"]}  ({found["file"]}{":" + str(found["line"]) if found["line"] else ""})')
    print('Facts:')
    print('  languages: ' + (', '.join(f'{row["language"]} ({row["files"]} files)' for row in facts['languages']) or 'none found'))
    print('  build files: ' + (', '.join(facts['build_files']) or 'none'))
    for row in facts['remotes']:
        print(f'  remote: {row["name"]}  {row["url"]}')
    for row in facts['branches']:
        distance = f'ahead {row["ahead"]}, behind {row["behind"]}' if row['upstream'] else 'no remote branch'
        print(f'  branch: {row["name"]}  ({row["upstream"] + ": " if row["upstream"] else ""}{distance})')
    for row in facts['worktrees']:
        live = ('not known' if row['live'] is None else
                ', '.join(f'{agent["name"]} (process {agent["pid"]})' for agent in row['live']) or 'none')
        print(f'  worktree: {row["path"]}  [{row["branch"] or "no branch"}]  live: {live}')
    for row in facts['records_of_clones']:
        print(f'  record of a clone: {row["record"]}  {row["folder"]}{"" if row["exists"] else " (this folder does not exist)"}  '
              f'(it shares {" and ".join(row["shares"])})')
    for row in facts['secrets']:
        print(f'  possible secret: {row["path"]}{":" + str(row["line"]) if row["line"] else ""}  ({row["kind"]})')
    if not facts['secrets']:
        print('  possible secrets: none found in the tracked files')
    print('Open settings: ' + (', '.join(data['open']) or 'none'))
    return 0


# ---------- a clone in a record, and the change of a record (SDD-3.15) ----------

def address(url):
    """The address of a remote for a compare: no scheme, no login, no ending .git, small letters."""
    text = re.sub(r'^[a-z+]+://', '', url.strip())
    text = re.sub(r'^[^/@:]+@', '', text)
    text = re.sub(r'^([^/:]+):(?!\d+/)', r'\1/', text)   # host:path, the short form of an SSH address
    return re.sub(r'(\.git)?/*$', '', text).lower()


def remote_addresses(folder):
    return {address(line.split()[1]) for line in git_out(folder, 'remote', '-v').splitlines() if len(line.split()) > 1}


def same_repository(folder):
    """[{file, data, repo, folder, exists, shares}] for each record that holds a different clone of the repository in
    FOLDER: the two share the first commit or the address of a remote. A fork shares the first commit also, so the
    caller asks the owner and does not decide (SRS-PJ-13)."""
    mine = tiers.identity(folder)
    if not mine:
        return []
    roots = set(git_out(folder, 'rev-list', '--max-parents=0', 'HEAD').split())
    addresses = remote_addresses(folder)
    out = []
    for file, data in load_records():
        for repo in data['repositories']:
            if not isinstance(repo, dict):
                continue
            place = checkout(file, repo)
            exists = Path(place).is_dir()
            if exists and tiers.identity(place) == mine:   # the same repository on the disk: record_at finds it
                continue
            shares = []
            if exists and roots & set(git_out(place, 'rev-list', '--max-parents=0', 'HEAD').split()):
                shares.append('the same first commit')
            if exists and addresses & remote_addresses(place):
                shares.append('the address of a remote')
            name = str(repo.get('remote') or '').lower()
            if not shares and name and not name.startswith('local/') and any(a == name or a.endswith('/' + name) for a in addresses):
                shares.append('the remote name of the record')
            if shares:
                out.append({'file': file, 'data': data, 'repo': repo, 'folder': place, 'exists': exists, 'shares': shares})
    return out


def setting_place(key, schema):
    """(the object of the record that holds a key: project, repository, git or work; the name in it; its type)."""
    fields = place_fields(schema)
    for part, kinds in (('git', GIT), ('work', WORK)):
        name = key.removeprefix(part + '.')
        if name in kinds and (key == name or key == f'{part}.{name}'):
            return part, name, kinds[name]
    if key in ('name', 'parts', 'control'):
        return 'project', key, {'name': str, 'parts': list, 'control': bool}[key]
    if key in ('path', 'remote', 'layout', fields[sn.REQ], fields[sn.DESIGN]):
        return 'repository', key, str
    raise Refused(f'{key} is no setting that this command changes; the keys are those of git ({", ".join(GIT)}) and of work '
                  f'({", ".join(WORK)}), and name, path, remote, layout, parts, control, {fields[sn.REQ]} and {fields[sn.DESIGN]}')


def typed(label, kind, text):
    """The value of a setting from the text of the command line."""
    if kind is int:
        if not re.fullmatch(r'\d+', text):
            raise Refused(f'{label} needs a number, not {text}')
        return int(text)
    if kind is bool:
        if text.lower() not in ('true', 'false'):
            raise Refused(f'{label} needs true or false, not {text}')
        return text.lower() == 'true'
    if kind is list:
        return [part for part in text.split(',') if part]
    if kind is dict:
        pairs = [part.partition('=') for part in text.split(',') if part]
        if any(not sep or not name for name, sep, _ in pairs):
            raise Refused(f'{label} needs NAME=value pairs with commas between them')
        return {name: value for name, _, value in pairs}
    return text


def given_reasons(texts, schema):
    """({the key of a setting: its reason}, the reason for each other change) from the --reason options: KEY=TEXT gives
    the reason of one key, and a text with no key of a setting before `=` is the reason of each other change."""
    keyed, general = {}, None
    for text in texts or []:
        key, sep, rest = text.partition('=')
        try:
            where, name, _ = setting_place(key.strip(), schema) if sep and rest.strip() else (None, None, None)
        except Refused:
            where = None
        if where:
            keyed[name if where in ('project', 'repository') else f'{where}.{name}'] = rest.strip()
        elif text.strip():
            general = text.strip()
    return keyed, general


def changed_record(file, data, repo, pairs, keyed=None, general=None):
    """(the record file, the record, [(key, old value, new value)], the registry line, the keys whose reason only changes,
    the keys that have a new value and no reason) after the changes of PAIRS, a list of (key, text). An empty text takes
    the setting and its reason out. KEYED and GENERAL are the reasons (given_reasons). A wrong key or value stops it;
    nothing is written here."""
    new = json.loads(json.dumps(data))
    target = new['repositories'][data['repositories'].index(repo)]
    schema = data.get('schema') if isinstance(data.get('schema'), str) else SCHEMA
    new_file, lines, notes, missing = file, [], [], []
    for key, text in pairs:
        where, name, kind = setting_place(key, schema)
        label = name if where in ('project', 'repository') else f'{where}.{name}'
        holder = new if where == 'project' else target if where == 'repository' else target.get(where)
        old = holder.get(name) if isinstance(holder, dict) else None
        value = typed(label, kind, text) if text != '' else None
        if label in ('name', 'path') and value is None:
            raise Refused(f'{label} is necessary')
        if label == 'name':
            if not PROJECT.fullmatch(value):
                raise Refused(f'{value} is no project name; use letters, digits, ".", "_" and "-"')
            new_file = projects_dir() / f'{value}.json'
            if new_file.exists() and new_file != file:
                raise Refused(f'the record {new_file.name} exists; give a different name')
            if target.get('name') == data.get('name'):   # the repository of a project with one repository has its name
                target['name'] = value
        elif label == 'path':
            folder = Path(value).expanduser().resolve()
            if not folder.is_dir():
                raise Refused(f'{folder} is no folder')
            held = record_at(folder)
            if held and held[0] != file:
                raise Refused(f'the record {held[0]} already holds {folder}')
            value = short(str(folder))
        elif label == 'layout' and value not in LAYOUTS:
            raise Refused(f'layout is {value}; use one of {", ".join(LAYOUTS)}')
        level = new if where == 'project' else target   # the reasons are beside the settings of their level (SDD-3.18)
        if value is None:
            if isinstance(holder, dict):
                holder.pop(name, None)
            (level.get('reasons') or {}).pop(label, None)
        else:
            if holder is None:
                holder = target.setdefault(where, {})
            holder[name] = value
            reason = (keyed or {}).get(label) or general
            if reason:
                if old == value and (level.get('reasons') or {}).get(label) != reason:
                    notes.append(label)
                level.setdefault('reasons', {})[label] = reason
            elif old != value:
                missing.append(label)
        if old != value:
            lines.append((label, old, value))
    if not str(schema).endswith('@2') and len(new['repositories']) == 1 and new_names(side_of(file, target) or checkout(file, target)):
        # SRS-PJ-14: the tree has the new names, or the folder has no specification file. The place fields get their new names.
        old_fields, new_fields = place_fields(schema), place_fields(SCHEMA_V2)
        renamed = {old_fields[kind]: new_fields[kind] for kind in (sn.REQ, sn.DESIGN)}
        for holder in (target, target.get('reasons') or {}):
            holder.update({renamed[key]: holder.pop(key) for key in list(renamed) if key in holder})
        new['schema'] = SCHEMA_V2
        lines.append(('schema', schema, SCHEMA_V2))
    for level in (new, target):
        if level.get('reasons') == {}:
            del level['reasons']
    return new_file, new, lines, registry_line(new_file, target, parts_off(new_file, new)), notes, missing


def drop_line(folder):
    """Take the registry line of a checkout out of the registry, and return it. The record of the line left that
    folder, and sync refuses a line with no record, because a line can be the work of a person or of new-repo."""
    conf = tiers.conf_path()
    kept, gone = [], None
    for line in conf.read_text().splitlines(True) if conf.is_file() else []:
        try:
            entry = tiers.parse_line(line)
        except ValueError:
            entry = None
        if entry and str(Path(entry['path']).resolve()) == folder:
            gone = line.strip()
        else:
            kept.append(line)
    if gone:
        conf.write_text(''.join(kept))
    return gone


def write_change(file, data, repo, pairs, yes, keyed=None, general=None):
    """Show a change of a record, and write the record file one time after the confirmation (SRS-PJ-14). Each new value
    needs a reason (SRS-PJ-21): in a terminal the command asks for it, and with no terminal it stops."""
    new_file, new, lines, line, notes, missing = changed_record(file, data, repo, pairs, keyed, general)
    if missing:
        if not sys.stdin.isatty():
            raise Refused(f'no reason for: {", ".join(missing)}; give --reason TEXT for each change of the command, or '
                          '--reason KEY=TEXT for one key')
        keyed = dict(keyed or {})
        for label in missing:
            keyed[label] = input(f'  reason for {label}: ').strip()
            if not keyed[label]:
                raise Refused(f'no reason for {label}; the record stays unchanged')
        new_file, new, lines, line, notes, missing = changed_record(file, data, repo, pairs, keyed, general)
    if not lines and not notes:
        print(f'The record {file} has these values already. Nothing written.')
        return 0
    print(f'Change of the record {file}:')
    for label, old, value in lines:
        print(f'  {label}: {shown(old)} -> {shown(value)}')
    for label in notes:
        print(f'  {label}: the reason changes')
    print(f'registry line: {line or "none: the record has no Git settings"}')
    if not yes:
        if not sys.stdin.isatty():
            print('Nothing written. Run the command in a terminal to confirm the change, or give --yes.')
            return 0
        if input('Write the record? [y/N] ').strip().lower() not in ('y', 'yes'):
            print('Nothing written.')
            return 0
    new_file.write_text(json.dumps(new, indent=2) + '\n')
    if new_file != file:
        file.unlink()
        print(f'removed: {file}')
    print(f'written: {new_file}')
    before, after = checkout(file, repo), checkout(new_file, new['repositories'][data['repositories'].index(repo)])
    gone = drop_line(before) if before != after else None
    if gone:
        print(f'removed from the registry, the line of the old folder: {gone}')
    print('Next: write the registry line and the check environment file with: raspy-project sync --write')
    return 0


def set_command(args):
    found = [(file, data) for file, data in load_records() if args.name in (data.get('name'), file.stem)]
    if not found:
        raise Refused(f'no record has the name {args.name}')
    file, data = found[0]
    repos = [repo for repo in data['repositories'] if isinstance(repo, dict)]
    if args.repository:
        repos = [repo for repo in repos if repo.get('name') == args.repository]
    if len(repos) != 1:
        raise Refused(f'the record {file.name} has {len(repos)} repositories with this name; give --repository with the name of one')
    pairs = []
    for change in args.changes:
        key, sep, text = change.partition('=')
        if not sep or not key:
            raise Refused(f'{change} is no change; give KEY=VALUE, with an empty value to take a setting out')
        pairs.append((key, text))
    return write_change(file, data, repos[0], pairs, args.yes, *given_reasons(args.reason, data.get('schema')))


def brief_text(folder):
    """The text for an agent at the start of a session in a connected folder, or None. It comes from the record and
    from the rules of the platform; no instruction file of the repository holds it (SDD-PJ-07)."""
    held = record_at(folder)
    if not held:
        return None
    file, data, repo = held
    git, work = repo.get('git') or {}, repo.get('work') or {}
    listed = data.get('parts')
    on = [p for p in PARTS if (p in listed if isinstance(listed, list) else (p != 'control' or data.get('control') is True))]
    lines = [f'raspy: this folder belongs to the project {data.get("name", file.stem)} (record {short(str(file))}). '
             f'The record holds its settings; the files of the repository do not. Change a setting with: raspy-project set '
             f'{data.get("name", file.stem)} KEY=VALUE.']
    if isinstance(git.get('tier'), int) and git['tier'] in LANDING:
        lines.append(f'- Tier {git["tier"]}, {LANDING[git["tier"]]}. Base branch: {git.get("base") or "the default branch"}.')
    else:
        lines.append('- The record states no tier: the rules of tier 3 apply.')
    lines.append('- Parts that are on: ' + ('; '.join(f'{p} ({RULES[p]})' for p in on) if on else 'none') + '.')
    off = [p for p in PARTS if p not in on]
    if off:
        lines.append(f'- Parts that are off: {", ".join(off)}. The platform does not act through them.')
    side = side_of(file, repo)
    place = side or checkout(file, repo)
    layout = repo.get('layout', 'none')
    if layout == 'none':
        lines.append('- Specification: none.')
    else:
        fields = place_fields(data.get('schema'))
        paths = ', '.join(filter(None, (repo.get(fields[sn.REQ]), repo.get(fields[sn.DESIGN])))) or 'the default paths'
        lines.append(f'- Specification: layout {layout} in {short(place)} ({paths}). Read and change it with raspy-spec.'
                     + (' It is in the side folder: put no file of the specification into the repository.' if side else ''))
    tasks = {'side': f'task files in {short(side)}/docs/tasks', 'github': f'GitHub issues of {repo.get("remote")}',
             'files': 'task files in docs/tasks of the repository'}.get(work.get('tracker'), 'none stated')
    lines.append(f'- Tasks: {tasks}.' + (' Decisions are frozen: add no decision record and change no specification '
                                        'by hand.' if work.get('decisions') == 'frozen' else ''))
    command = work.get('check') or check_of(checkout(file, repo))
    lines.append(f'- Check: {command}, run once through hooks/check-once.sh.' if command else '- Check: none.')
    return '\n'.join(lines)


def brief(args):
    if args.hook:   # the session start hook: the folder is in the hook input; a fault never stops the session
        try:
            payload = json.loads(sys.stdin.read() or '{}')
            text = brief_text(payload.get('cwd') or os.getcwd())
        except (Refused, ValueError, OSError, AttributeError):
            return 0
        if text:
            print(json.dumps({'hookSpecificOutput': {'hookEventName': 'SessionStart', 'additionalContext': text}}))
        return 0
    text = brief_text(args.path)
    if not text:
        print(f'no record holds {Path(args.path).resolve()}; connect it with: raspy-project connect {args.path}', file=sys.stderr)
        return 1
    print(text)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog='raspy-project', description='The project record is the source of the settings of a project.')
    sub = ap.add_subparsers(dest='command', required=True)
    sub.add_parser('show', help='the record of a folder or a project').add_argument('target')
    p = sub.add_parser('connect', help='propose a record for a folder; write it after the owner confirms each value')
    p.add_argument('path')
    p.add_argument('--name', help='the name of the project; the default is the name of the folder')
    p.add_argument('--ghost', action='store_true', help='keep the specification and the tasks in a side folder')
    p.add_argument('--side', help='with --ghost: the side folder; the default is ~/dev/rigs/<name>')
    p.add_argument('--tier', type=int, choices=range(5))
    p.add_argument('--base')
    p.add_argument('--check', help='the check command; give "" for none')
    p.add_argument('--layout', choices=LAYOUTS)
    p.add_argument('--same', choices=('move', 'second'), help='where a record holds a clone of the same repository: move that '
                   'record to this folder, or write a second record; a move takes no option for a different setting')
    p.add_argument('--reason', action='append', metavar='[KEY=]TEXT', help='the reason of a value that the owner gives: KEY=TEXT '
                   'for one key (tier, base, check, layout), or one text for each of them')
    p.add_argument('--yes', action='store_true', help='write the proposal with no questions')
    p = sub.add_parser('set', help='change settings of a record; the owner confirms the change')
    p.add_argument('name', help='the name of the project')
    p.add_argument('changes', nargs='+', metavar='KEY=VALUE', help='a key of git or work, or name, path, remote, layout, parts, '
                   'control or a place of the specification; an empty value takes the setting out')
    p.add_argument('--reason', action='append', metavar='[KEY=]TEXT', help='the reason of the new values: one text for each '
                   'change of the command, or KEY=TEXT for one key; a new value with no reason is refused')
    p.add_argument('--repository', help='the repository of a record that has more than one')
    p.add_argument('--yes', action='store_true', help='write the change with no question')
    p = sub.add_parser('examine', help='each setting of a folder with its value, its source and its reason; it writes no file')
    p.add_argument('path')
    p.add_argument('--name', help='the name of the project for a folder that no record holds; the default is the name of the folder')
    p.add_argument('--json', action='store_true', help='print the data as JSON')
    p = sub.add_parser('brief', help='the text for an agent at the start of a session in a connected folder')
    p.add_argument('path', nargs='?', default='.')
    p.add_argument('--hook', action='store_true', help='read the folder from the hook input and print the hook output')
    p = sub.add_parser('import', help='make or complete a record for each line of the registry')
    p.add_argument('--write', action='store_true')
    p = sub.add_parser('sync', help='make the registry and the check environment files from the records')
    p.add_argument('--write', action='store_true')
    p.add_argument('--check', action='store_true', help='exit with 1 when a file differs from the records')
    args = ap.parse_args(argv)
    try:
        return {'show': show, 'import': do_import, 'sync': sync, 'connect': connect, 'set': set_command, 'examine': examine, 'brief': brief}[args.command](args)
    except Refused as error:
        print(f'raspy-project: refused: {error}', file=sys.stderr)
        return 1
    except ValueError as error:   # a malformed line of the registry
        print(f'raspy-project: {error}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
