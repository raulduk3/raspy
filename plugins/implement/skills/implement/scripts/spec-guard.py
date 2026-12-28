#!/usr/bin/env python3
# <!-- spec-names: keep-file -->
"""The fold's specification guard for one worker branch.

  spec-guard.py <checkout> <rig> <commit> <spec single|domains|sections|none> <decisions none|frozen|open> <spec-task 0|1>
  spec-guard.py --names <checkout> <ref>     the requirements file and the design file of a domain, in the names of REF

The task's body (the text `implement-tasks.py view` gives) comes on stdin. Prints one problem a line
and exits 1 when the branch may not fold; prints nothing and exits 0 otherwise.

- decisions=none or frozen: no task adds, changes or deletes a file under docs/decisions/ or adds a
  SPEC-AMENDMENTS.md, a spec task included. With decisions=none a deletion is allowed.
- spec=domains, a task that is not a spec task: under docs/spec/ it may change only the `status:`,
  `tests:` and `code:` metadata lines of the items its body cites, and the generated
  docs/spec/index.json. A spec task may edit docs/spec/<domain>/ freely. The tree of the commit has
  the old names (sdd.md and tdd.md, items `SDD-…` and `TDD-…`) or the new names (srs.md and sdd.md,
  items `SRS-…` and `SDD-…`; raspy_spec/specnames.py of the plugin spec). In a tree with the new names an old
  cite of the task body (`SDD-GR1`, `TDD-4.1`) also cites the item under its new name.
- spec=single keeps the rule in implement.sh: a build branch moves only `<!-- id: … -->` and
  `<!-- spec-lock … -->` lines.
"""
import os
from pathlib import Path
import re
import subprocess
import sys

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parents[3]
home = Path(os.environ.get('RASPY_HOME') or root.parents[1])
sys.path[:0] = [str(root / 'lib'), str(home / 'plugins' / 'spec' / 'lib')]
from raspy_spec import specnames as sn  # noqa: E402

KINDS = (sn.REQ, sn.DESIGN)
REST = r'-[A-Za-z0-9][A-Za-z0-9._-]*'
# For each vocabulary: the heading of an item, and a file of a domain.
HEADING = {v: re.compile(rf'^#{{2,6}} +((?:{"|".join(sn.PREFIX[v][k] for k in KINDS)}){REST})') for v in (sn.OLD, sn.NEW)}
DOMAIN_FILE = {v: re.compile(rf'^docs/spec/[a-z0-9-]+/({"|".join(re.escape(sn.PLACES["domains"][v][k]) for k in KINDS)})$')
               for v in (sn.OLD, sn.NEW)}
# An ID in a task body, in each vocabulary; cited() keeps the IDs of the vocabulary of the tree.
CITED = re.compile(rf'\b((?:{"|".join(sorted({sn.PREFIX[v][k] for v in (sn.OLD, sn.NEW) for k in KINDS}))}){REST})')
MARKER = re.compile(r'^(status|tests|code): ')
HUNK = re.compile(r'^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@')


def git(checkout, *args):
    return subprocess.run(['git', '-C', checkout, *args], capture_output=True, text=True, check=True).stdout


def ident(text):
    return text.rstrip('.,;:)')


def record_problems(names, decisions):
    out = []
    for status, path in names:
        if decisions == 'none' and status == 'D':
            continue   # the owner's removal of the old records
        if path.startswith('docs/decisions/'):
            out.append(f'{path}: decision records are read-only (decisions={decisions})')
        elif status == 'A' and (path == 'SPEC-AMENDMENTS.md' or path.endswith('/SPEC-AMENDMENTS.md')):
            out.append(f'{path}: an amendment ledger is refused (decisions={decisions}); git records spec changes')
    return out


def cited(body, vocab):
    """The IDs that a task body cites. An old tree: the old IDs, as before. A new tree: each ID, and an old cite also
    in its new name (SDD-GR1 is SRS-GR1, TDD-4.1 is SDD-4.1) by the shape rule of specnames."""
    found = {ident(m) for m in CITED.findall(body)}
    if vocab == sn.OLD:
        return {i for i in found if i.split('-', 1)[0] in sn.PREFIX[sn.OLD].values()}
    return found | {sn.to_new(i) for i in found}


def vocab_of(checkout, ref):
    """The vocabulary of the tree of REF."""
    return sn.vocabulary(git(checkout, 'ls-tree', '-r', '--name-only', ref).splitlines())


def owner_of(lines, number, heading):
    """The id of the item whose heading is at or above line NUMBER (1-based), or ''."""
    for text in reversed(lines[:number]):
        m = heading.match(text)
        if m:
            return ident(m.group(1))
    return ''


def domain_problems(checkout, base, commit, names, cited, vocab):
    out = []
    heading = HEADING[vocab]
    for _, path in names:
        if not path.startswith('docs/spec/') or path == 'docs/spec/index.json':
            continue
        if not DOMAIN_FILE[vocab].match(path):
            out.append(f'{path}: only a spec task changes this file')
            continue
        old = git(checkout, 'show', f'{base}:{path}').splitlines() if exists(checkout, base, path) else []
        new = git(checkout, 'show', f'{commit}:{path}').splitlines() if exists(checkout, commit, path) else []
        diff = git(checkout, 'diff', '-U0', '--no-renames', base, commit, '--', path).splitlines()
        o = n = 0
        for line in diff:
            m = HUNK.match(line)
            if m:
                o, n = int(m.group(1)), int(m.group(3))
                continue
            if line.startswith(('+++', '---')) or not line[:1] in ('+', '-'):
                continue
            text = line[1:]
            if line[0] == '-':
                item, o = owner_of(old, o, heading), o + 1
            else:
                item, n = owner_of(new, n, heading), n + 1
            if not MARKER.match(text):
                out.append(f'{path}: changes requirement text; only a spec task may: {line[:100]}')
            elif item not in cited:
                out.append(f'{path}: changes a marker of {item or "no item"}, which the task does not cite: {line[:100]}')
    return out


def exists(checkout, ref, path):
    return subprocess.run(['git', '-C', checkout, 'cat-file', '-e', f'{ref}:{path}'],
                          capture_output=True).returncode == 0


def main(argv):
    if len(argv) == 3 and argv[0] == '--names':
        places = sn.PLACES['domains'][vocab_of(argv[1], argv[2])]
        print(' '.join(places[k] for k in KINDS))
        return 0
    if len(argv) != 6:
        sys.exit(__doc__)
    checkout, rig, commit, spec, decisions, spec_task = argv
    base = git(checkout, 'merge-base', rig, commit).strip()
    names = [tuple(line.split('\t', 1)) for line in
             git(checkout, 'diff', '--name-status', '--no-renames', base, commit).splitlines() if '\t' in line]
    problems = record_problems(names, decisions) if decisions in ('none', 'frozen') else []
    if spec == 'domains' and spec_task != '1':
        vocab = vocab_of(checkout, commit)
        problems += domain_problems(checkout, base, commit, names, cited(sys.stdin.read(), vocab), vocab)
    print('\n'.join(problems))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
