#!/usr/bin/env python3
"""The source control tier of a repository (docs/source-control.md).

The tier has two sources, in this sequence:

  1. the line of the repository in the registry, ~/.config/raspy/repos.conf (RASPY_REPOS names a different file);
  2. the line `Source control tier: N` (N from 1 to 3) at the start of a line of AGENTS.md in the root of the
     checkout, as the commit at HEAD holds it. A line with no commit has no effect. `new-repo` of raspy-skills
     writes that line.

Only the owner changes a tier. The guards refuse a change of these two sources by an agent (docs/guard-limits.md).

With neither, a Git checkout gets tier 3 and a different folder gets tier 0.

A repos.conf line is `owner/repo checkout [base] [key=value ...]`. The keys are:

  tier=0..3         0 no git, 1 solo trunk, 2 personal shared, 3 shared project. An older line can have tier=4 (a
                    fork); it counts as tier 3.
  off=a,b           the guardrails that are off for this repository: git (the Git rules of the hooks and the
                    guard), check (the check at a stop).
  tracker=NAME      where the goals and the issues are, for example files or github. The skills read it; no guard does.

A line can hold more: a word local, owner or bot after the checkout, each other key, and a part of `off` that is not
in this list. The reader ignores them, so a line of an older release stays good.

An example for a local folder with one person: `me/project ~/code/project tier=1`.

A line without `tier=` gets tier 3. A folder with no Git gets the line of its path, or of the
nearest folder above it. Tier 3 is the safe default for push and Git host rules.

A registry line with a fault is not read. The command prints the fault on the error stream, and the record holds it
in the field `fault`. The fault has an effect only on the repository that the line names: that repository gets the
default tier, and its file AGENTS.md does not change it. Each other repository keeps its tier.

  tiers.py [--conf FILE] [--field NAME | --json] PATH|owner/repo

prints `key=value` lines that a shell can read, one field, or JSON. The field `source` says where the tier came from
(repos.conf, AGENTS.md, default or fault). The field `note` is one sentence for a refusal: the tier, its source and
how the owner changes it.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

REPO_RE = re.compile(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+')
MODES = ('local', 'owner', 'bot')   # a word of an older line, after the checkout; no rule reads it
TIER = re.compile(r'[0-4]')   # 4 is the tier of an older line; parse_line reads it as 3
OFF = ('git', 'check')
AGENTS_FILE = 'AGENTS.md'
# The form of the line in the template of new-repo (plugins/raspy-skills/templates/AGENTS.md). Tier 0 is no tier of a
# checkout, so the line cannot give it.
AGENTS_LINE = re.compile(r'^Source control tier: ([1-3])(?![0-9])', re.M)


def _named(base, rest):
    """The path ~/base/raspy/rest. This file also runs alone (`python3 -I tiers.py`), so it does not use
    raspy_rules.paths."""
    return Path.home() / base / 'raspy' / rest


def conf_path():
    return Path(os.environ.get('RASPY_REPOS') or _named('.config', 'repos.conf'))


def identity(path):
    """The repository's common git dir, resolved; None when PATH is no checkout."""
    try:
        out = subprocess.run(['git', '-C', str(path), 'rev-parse', '--path-format=absolute', '--git-common-dir'],
                             capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if out.returncode or not out.stdout.strip():
        return None
    return str(Path(out.stdout.strip()).resolve())


def parse_line(line):
    """One repos.conf line -> dict, or None for a blank or comment line. ValueError when malformed."""
    if not line.strip() or line.lstrip().startswith('#'):
        return None
    fields = line.split()
    positional = [f for f in fields if '=' not in f]
    keys = [f for f in fields if '=' in f]
    if positional[2:3] and positional[2] in MODES:
        del positional[2]
    if len(positional) not in (2, 3) or not REPO_RE.fullmatch(positional[0]):
        raise ValueError('expected owner/repo checkout [base] [key=value ...]')
    entry = dict(repo=positional[0], path=str(Path(positional[1]).expanduser()), base=(positional + [''])[2])
    for item in keys:
        key, _, value = item.partition('=')
        if key == 'tier':
            if not TIER.fullmatch(value):
                raise ValueError(f'invalid field: {item} (tier=0 to tier=3)')
            entry['tier'] = '3' if value == '4' else value
        elif key == 'off':
            entry['off'] = ','.join(part for part in value.split(',') if part in OFF)
        elif key in ('tracker', 'base'):
            entry[key] = value
    return entry


def read_conf(conf=None, faults=None):
    """The entries of the registry. A line with a fault raises ValueError; with a list `faults`, the message and the
    line go into the list as a pair, and the next lines are read."""
    conf = Path(conf) if conf else conf_path()
    entries = []
    if conf.is_file():
        for number, line in enumerate(conf.read_text().splitlines(), 1):
            try:
                entry = parse_line(line)
            except ValueError as error:
                if faults is None:
                    raise ValueError(f'{conf}:{number}: {error}') from None
                faults.append((f'{conf}:{number}: {error}', line))
                continue
            if entry:
                entries.append(entry)
    return entries


def toplevel(path):
    """The root of the checkout that holds PATH, or None."""
    try:
        out = subprocess.run(['git', '-C', str(path), 'rev-parse', '--show-toplevel'],
                             capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return out.stdout.strip() if out.returncode == 0 and out.stdout.strip() else None


def line_tier(text):
    """The tier that the line `Source control tier: N` in TEXT gives, or None."""
    found = AGENTS_LINE.search(text)
    return found.group(1) if found else None


def agents_tier(path, revision='HEAD:'):
    """The tier that AGENTS.md in the root of the checkout gives at REVISION, or None: `HEAD:` is the last commit
    and `:` is the index. The file in the folder does not count: each agent can write it."""
    try:
        out = subprocess.run(['git', '-C', str(path), 'show', revision + AGENTS_FILE], capture_output=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return line_tier(out.stdout.decode('utf-8', 'replace')) if out.returncode == 0 else None


def change_refusal(conf=None):
    """The reason to refuse a change of the tier by an agent, with the way that the owner has."""
    return (f'only the owner changes the source control tier of a repository. The owner writes the line `Source control '
            f'tier: N` into {AGENTS_FILE} of the repository root and commits it in a terminal that no agent runs, or gives '
            f'the repository a line in {Path(conf) if conf else conf_path()}')


def complete(entry):
    """Fill the defaults of one registered entry."""
    out = dict(entry)
    out['source'] = 'repos.conf'
    out.setdefault('tier', '3')
    for name in ('fault', 'tracker', 'off'):
        out.setdefault(name, '')
    return out


def names_target(line, target, path=None, common=None):
    """True when the registry line LINE, which has a fault, names the repository: by its name TARGET, or by a path of
    the checkout. A path with a space is a fault, so the text of the line counts also."""
    words = line.split()
    if path is None:
        return target in words
    text = line.replace('~/', f'{Path.home()}/')
    if any(str(place) in text for place in (path, toplevel(path)) if place):
        return True
    places = [Path(word).expanduser() for word in words if word.startswith(('/', '~/'))]
    if common:
        return any(identity(place) == common for place in places)
    return any(place.resolve() == path or place.resolve() in path.parents for place in places)


def resolve(target, conf=None):
    """PATH or owner/repo -> the tier record."""
    faults = []
    entries = read_conf(conf, faults)
    entries = [dict(entry, fault=faults[0][0] if faults else '') for entry in entries]

    def rest(**place):
        own = next((message for message, line in faults if names_target(line, target, **place)), '')
        return dict(tracker='', base='', off='', fault=own or (faults[0][0] if faults else ''),
                    source='fault' if own else 'default')

    if REPO_RE.fullmatch(target) and not Path(target).exists():
        for entry in entries:
            if entry['repo'] == target:
                return complete(entry)
        return dict(rest(), repo=target, path='', tier='3')
    path = Path(target).expanduser().resolve()
    common = identity(path)
    if common:
        for entry in entries:
            if identity(entry['path']) == common:
                return complete(entry)
    else:   # no Git (tier 0): the line of the folder, or of the nearest folder above it
        held = [(Path(e['path']).expanduser().resolve(), e) for e in entries]
        held = [(place, e) for place, e in held if place == path or place in path.parents]
        if held:
            return complete(max(held, key=lambda pair: len(pair[0].parts))[1])
    record = dict(rest(path=path, common=common), repo='', path=str(path), tier='3' if common else '0')
    written = agents_tier(path) if common and record['source'] != 'fault' else None
    return dict(record, tier=written, source=AGENTS_FILE) if written else record


def note(record, conf=None):
    """One sentence for a refusal: the tier, where it came from and how the owner changes it."""
    conf = Path(conf) if conf else conf_path()
    source = record.get('source')
    if source == 'repos.conf':
        where = f'the line of {record["repo"]} in {conf}'
    elif source == AGENTS_FILE:
        where = f'the line `Source control tier` in {AGENTS_FILE} of the last commit'
    elif source == 'fault':
        where = f'the default, because a line of the registry has a fault and is not read: {record["fault"]}'
    elif record['tier'] == '0':
        where = f'the default for a folder with no Git: no line in {conf}'
    else:
        where = f'the default: no line in {conf} and no line `Source control tier` in {AGENTS_FILE} of the last commit'
        if record.get('fault'):
            where += f'; a line of the registry has a fault and is not read: {record["fault"]}'
    place = toplevel(record['path']) if record.get('path') else None
    place = place or record.get('path') or '<path>'
    first = f'This {"folder" if record["tier"] == "0" else "repository"} is tier {record["tier"]} ({where}).'
    if record['tier'] == '1':
        return f'{first} Tier 1 permits a push of main or master and refuses a push of develop.'
    line = f'`me/project {place} tier=1`'
    if source == 'fault':
        how = f'The owner corrects that line first. The form of a line is {line}.'
    elif source == 'repos.conf':
        how = f'Only the owner changes the tier: with the key tier= in that line, for example {line}.'
    elif record['tier'] == '0':
        how = f'Only the owner gives it a different tier: with a line such as {line} in {conf}.'
    else:
        how = (f'Only the owner changes the tier: with the line `Source control tier: 1` in {AGENTS_FILE} of the '
               f'repository root, committed in a terminal that no agent runs, or with a line such as {line} in {conf}.')
    return (f'{first} {how} Tier 1 is for one person who pushes the base branch; tiers 2 and 3 use a branch and a '
            'pull request.')


def main(argv=None):
    import argparse
    p = argparse.ArgumentParser(description='Print the source control tier of a repository.')
    p.add_argument('--conf')
    p.add_argument('--field')
    p.add_argument('--json', action='store_true')
    p.add_argument('target')
    args = p.parse_args(argv)
    record = resolve(args.target, args.conf)
    if record.get('fault'):
        print(f'tiers: {record["fault"]} (this line is not read)', file=sys.stderr)
    record['note'] = note(record, args.conf)
    if args.field:
        print(record.get(args.field, ''))
    elif args.json:
        print(json.dumps(record, sort_keys=True))
    else:
        for key in sorted(record):
            print(f'{key}={record[key]}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
