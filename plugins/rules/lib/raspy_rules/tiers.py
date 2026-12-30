#!/usr/bin/env python3
"""The source control tier of a repository (docs/source-control.md).

A repos.conf line is `owner/repo checkout local|owner|bot [base] [key=value ...]`. The keys are:

  tier=0..4         0 no git, 1 solo trunk, 2 personal shared, 3 protected company, 4 fork
  forge=github|bare|none
  tracker=files|github
  off=a,b           the guardrails that are off for this repository: git (the Git rules of the hooks and the
                    guard), check (the check at a stop).

A line of an older release holds more keys (RETIRED). The reader does not use them, so an old registry stays good.

A line without `tier=` gets tier 3. A folder with no Git gets the line of its path, or of the
nearest folder above it. A path that no line names gets tier 3 if it is a Git checkout, else
tier 0. Tier 3 is the safe default for push and forge rules.

  tiers.py [--conf FILE] [--field NAME | --json] PATH|owner/repo

prints `key=value` lines that a shell can read, one field, or JSON.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

REPO_RE = re.compile(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+')
MODES = ('local', 'owner', 'bot')
KEYS = {'tier': re.compile(r'[0-4]'), 'forge': re.compile(r'github|bare|none'),
        'tracker': re.compile(r'files|github'), 'base': re.compile(r'[A-Za-z0-9._/-]+'),
        'off': re.compile(r'(git|check)(,(git|check))*')}
# The keys of an older release. A line can still hold them; the reader drops them.
RETIRED = ('tasks', 'slots', 'large', 'keep', 'spec', 'decisions', 'incoming', 'side')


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
    if len(positional) not in (3, 4) or not REPO_RE.fullmatch(positional[0]) or positional[2] not in MODES:
        raise ValueError('expected owner/repo checkout local|owner|bot [base] [key=value ...]')
    entry = dict(repo=positional[0], path=str(Path(positional[1]).expanduser()), mode=positional[2])
    if len(positional) == 4:
        entry['base'] = positional[3]
    for item in keys:
        key, _, value = item.partition('=')
        if key in RETIRED:
            continue
        if key == 'off':   # an older line can name a part that is gone
            value = ','.join(part for part in value.split(',') if part in ('git', 'check'))
            if not value:
                continue
        if key == 'tracker' and value == 'side':
            value = 'files'
        if key not in KEYS or not KEYS[key].fullmatch(value):
            raise ValueError(f'unknown or invalid field: {item}')
        entry[key] = value
    return entry


def read_conf(conf=None):
    conf = Path(conf) if conf else conf_path()
    entries = []
    if conf.is_file():
        for number, line in enumerate(conf.read_text().splitlines(), 1):
            try:
                entry = parse_line(line)
            except ValueError as error:
                raise ValueError(f'{conf}:{number}: {error}') from None
            if entry:
                entries.append(entry)
    return entries


def complete(entry):
    """Fill the defaults of one registered entry."""
    out = dict(entry)
    out['registered'] = 1
    if 'tier' not in out:
        out['tier'] = '3'
    if 'forge' not in out:
        if out['mode'] in ('owner', 'bot'):
            out['forge'] = 'github'
        else:
            remote = subprocess.run(['git', '-C', out['path'], 'remote', 'get-url', 'origin'],
                                    capture_output=True, text=True)
            out['forge'] = 'bare' if remote.returncode == 0 and remote.stdout.strip() else 'none'
    out.setdefault('tracker', 'files' if out['mode'] == 'local' else 'github')
    out.setdefault('base', '')
    out.setdefault('off', '')
    return out


def resolve(target, conf=None):
    """PATH or owner/repo -> the tier record."""
    entries = read_conf(conf)
    if REPO_RE.fullmatch(target) and not Path(target).exists():
        for entry in entries:
            if entry['repo'] == target:
                return complete(entry)
        return dict(repo=target, path='', registered=0, tier='3', mode='', forge='none', tracker='files', base='', off='')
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
    tier = '0' if not common else '3'
    return dict(repo='', path=str(path), registered=0, tier=tier, mode='', forge='none', tracker='files', base='', off='')


def main(argv=None):
    import argparse
    p = argparse.ArgumentParser(description='Print the source control tier of a repository.')
    p.add_argument('--conf')
    p.add_argument('--field')
    p.add_argument('--json', action='store_true')
    p.add_argument('target')
    args = p.parse_args(argv)
    try:
        record = resolve(args.target, args.conf)
    except ValueError as error:
        print(f'tiers: {error}', file=sys.stderr)
        return 2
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
