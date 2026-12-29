#!/usr/bin/env python3
"""The approval of one owner act: the owner said yes to it in the window of the client.

The command guard writes one record when it makes the client ask the owner (hooks/guard_owner.py). The
command of the act takes the record: it runs the act only when a record matches its verb, its repository
and the tip commit of the goal. A record is good for one use and for LIFETIME seconds. When the owner
answers no, the command does not start, and the record expires with no use.

  approval.py take VERB REPOSITORY TIP     exit 0 and delete the record when one matches, else exit 1

The records are files of the user, so the rule stops a mistake of an agent, not an agent that wants to
write a record itself. The guard refuses a command and an edit that names the folder.

The file runs with `python3 -I` and imports nothing of its package.
"""
import json
import os
import secrets
import sys
import time
from pathlib import Path

LIFETIME = 600


def folder(home=None):
    """The folder of the records of one user: ~/.local/state/raspy/approvals."""
    return Path(home or Path.home()) / '.local/state/raspy/approvals'


def records(now):
    """Each record that is not expired, as (path, data). An expired or broken record is deleted."""
    found = []
    for path in sorted(folder().glob('*.json')):
        data = None
        try:
            data = json.loads(path.read_text())
            live = isinstance(data, dict) and float(data.get('expires', 0)) > now
        except (OSError, ValueError, TypeError):
            live = False
        if live:
            found.append((path, data))
        else:
            path.unlink(missing_ok=True)
    return found


def write(verb, repository, tip, now=None):
    """Write the record of one question to the owner. Returns its path."""
    now = time.time() if now is None else now
    home = folder()
    home.mkdir(parents=True, exist_ok=True)
    home.chmod(0o700)
    records(now)
    path = home / (secrets.token_hex(8) + '.json')
    temporary = path.with_suffix('.tmp')
    descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, 'w') as handle:
        json.dump({'verb': verb, 'repository': repository, 'tip': tip, 'expires': now + LIFETIME}, handle)
    temporary.rename(path)
    return path


def take(verb, repository, tip, now=None):
    """Delete the first record that matches, and say if there was one."""
    now = time.time() if now is None else now
    if not folder().is_dir():
        return False
    for path, data in records(now):
        if (data.get('verb'), data.get('repository'), data.get('tip')) == (verb, repository, tip):
            try:
                path.unlink()
            except OSError:
                continue          # a second process took it first
            return True
    return False


def main(argv):
    if len(argv) != 4 or argv[0] != 'take' or not all(argv[1:]):
        print('usage: approval.py take VERB REPOSITORY TIP', file=sys.stderr)
        return 2
    return 0 if take(*argv[1:]) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
