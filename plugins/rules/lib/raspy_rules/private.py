"""The private check: stop a private text before a public repository holds it.

  raspy-private check [--root DIR] [--words FILE] [--allow FILE] [--range REV..REV]

The check examines each file that Git tracks or would track in DIR, each path name, and each commit of the range
(the default: the commits that the base on the remote does not hold: origin/main, else the default branch of
origin, else origin/master). It has two parts.

The pattern part needs no list and always runs:
  home     /home/NAME and /Users/NAME, where NAME is no placeholder (PLACEHOLDERS)
  network  an address of a private network (10/8, 172.16/12, 192.168/16, 100.64/10) and a name that ends with .ts.net
  account  a mail address whose domain is no example domain

The word part runs when the word list of the owner exists. The list is a file outside each repository: the file that
RASPY_PRIVATE_WORDS names, else ~/.config/raspy-public/denylist.txt. One word or phrase on each line; a line that
starts with # is a comment. A word matches as a full word, in each letter case. The repository holds no word and no
hash of a word: a hash of a short name is found with a word list, and then the hash list shows which names are private.

The allow file of the examined repository (DIR/.private-allow) gives the exceptions, one on each line:
  word WORD   a word of the list that this repository can hold
  text TEXT   an exact text that is removed from each line before the check reads the line

The output names only the place of a hit (FILE:LINE, a path, or a commit), never the text that matched.
Exit: 0 with no hit, 1 with a hit, 2 for a fault of the call. With RASPY_PRIVATE_WORDS_REQUIRED=1, a missing word
list gives the exit 1.
"""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys

WORDS_ENV = 'RASPY_PRIVATE_WORDS'
REQUIRED_ENV = 'RASPY_PRIVATE_WORDS_REQUIRED'
DEFAULT_WORDS = '.config/raspy-public/denylist.txt'
ALLOW_FILE = '.private-allow'
DEFAULT_RANGE = 'origin/main..HEAD'
BASES = ('origin/main', 'origin/HEAD', 'origin/master')
# A name that stands for a person in a document, a test or a third-party text.
PLACEHOLDERS = frozenset(('owner', 'assistant', 'engineer', 'ops', 'user', 'you', 'me', 'name', 'agent', 'username'))
EXAMPLE_DOMAINS = ('example.com', 'example.org', 'example.net')
EXAMPLE_ENDINGS = ('.invalid', '.example', '.test', '.localhost')

EDGE = r'(?<![A-Za-z0-9_])', r'(?![A-Za-z0-9_])'
HOME = re.compile(r'(?<![A-Za-z0-9_.~$}])/(?:home|Users)/([A-Za-z_][A-Za-z0-9_.-]*)')
OCTET = r'(?:25[0-5]|2[0-4]\d|1?\d?\d)'
NETWORK = re.compile(
    r'(?<![A-Za-z0-9_.-])(?:10\.' + OCTET + r'|172\.(?:1[6-9]|2\d|3[01])|192\.168|100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7]))'
    r'\.' + OCTET + r'\.' + OCTET + r'(?![0-9])(?!\.[0-9])'
    r'|(?<![A-Za-z0-9_-])[A-Za-z0-9-]+\.ts\.net(?![A-Za-z0-9])')
ACCOUNT = re.compile(r'[A-Za-z0-9._%+-]+@((?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,})(?![A-Za-z0-9])')


class Fault(Exception):
    pass


def words_file(home=None):
    """The word list of the owner: the file that the environment names, else the default file in the home."""
    named = os.environ.get(WORDS_ENV)
    return Path(named).expanduser() if named else Path(home or Path.home()) / DEFAULT_WORDS


def read_lines(path):
    return [line.strip() for line in Path(path).read_text(encoding='utf-8', errors='replace').splitlines()
            if line.strip() and not line.lstrip().startswith('#')]


def read_allow(path):
    """(words, texts) of an allow file; a missing file gives two empty sets."""
    words, texts = set(), []
    if not Path(path).is_file():
        return words, texts
    for line in read_lines(path):
        kind, _, value = line.partition(' ')
        value = value.strip()
        if kind == 'word' and value:
            words.add(value.lower())
        elif kind == 'text' and value:
            texts.append(value)
        else:
            raise Fault(f'{path}: a line is `word WORD` or `text TEXT`')
    return words, sorted(texts, key=len, reverse=True)


def word_pattern(words):
    """One pattern for each word of the list as a full word, or None for an empty list."""
    if not words:
        return None
    longest_first = sorted(set(words), key=len, reverse=True)
    return re.compile(EDGE[0] + '(?:' + '|'.join(re.escape(word) for word in longest_first) + ')' + EDGE[1], re.IGNORECASE)


def kinds_of(line, pattern, texts=()):
    """The kinds of private text in one line: 'home path', 'network address', 'account address', 'private word'."""
    for text in texts:
        line = line.replace(text, ' ')
    found = []
    if any(match.group(1).lower() not in PLACEHOLDERS for match in HOME.finditer(line)):
        found.append('home path')
    if NETWORK.search(line):
        found.append('network address')
    for match in ACCOUNT.finditer(line):
        domain = match.group(1).lower()
        if domain not in EXAMPLE_DOMAINS and not domain.endswith(EXAMPLE_ENDINGS) \
                and not any(domain.endswith('.' + name) for name in EXAMPLE_DOMAINS):
            found.append('account address')
            break
    if pattern is not None and pattern.search(line):
        found.append('private word')
    return found


def git(root, *argv):
    return subprocess.run(['git', '-C', str(root), *argv], capture_output=True, text=True)


def tracked(root):
    """Each file that Git tracks or would track in the folder, as a path from the folder."""
    done = git(root, 'ls-files', '--cached', '--others', '--exclude-standard', '-z')
    if done.returncode != 0:
        raise Fault(f'{root} is no Git checkout')
    return sorted(set(name for name in done.stdout.split('\0') if name))


def scan_files(root, pattern, texts):
    """One line for each hit in a file or in a path name."""
    hits = []
    root = Path(root)
    for rel in tracked(root):
        path = root / rel
        if rel != ALLOW_FILE:
            for kind in kinds_of(rel, pattern, texts):
                hits.append(f'{rel}: {kind} in the path')
        if path.is_symlink():
            for kind in kinds_of(os.readlink(path), pattern, texts):
                hits.append(f'{rel}: {kind} in the link target')
            continue
        if not path.is_file() or rel == ALLOW_FILE:
            continue
        raw = path.read_bytes()
        if b'\0' in raw:
            continue          # a binary file: only its path is examined
        for number, line in enumerate(raw.decode('utf-8', 'replace').splitlines(), 1):
            for kind in kinds_of(line, pattern, texts):
                hits.append(f'{rel}:{number}: {kind}')
    return hits


def default_range(root):
    """The commits that the base on the remote does not hold. With no such base, DEFAULT_RANGE, which the report names."""
    for base in BASES:
        if git(root, 'rev-parse', '--verify', '--quiet', base + '^{commit}').returncode == 0:
            return f'{base}..HEAD'
    return DEFAULT_RANGE


def scan_commits(root, revisions, pattern, texts):
    """One line for each commit of the range whose author or message holds a private text; None when the range
    names a revision that the checkout does not have."""
    done = git(root, 'log', '--format=%H%x00%an%x00%ae%x00%B%x01', revisions)
    if done.returncode != 0:
        return None
    hits = []
    for record in done.stdout.split('\x01'):
        if not record.strip():
            continue
        commit, _, text = record.strip('\n').partition('\0')
        kinds = []
        for line in text.replace('\0', '\n').splitlines():
            kinds += [kind for kind in kinds_of(line, pattern, texts) if kind not in kinds]
        hits += [f'commit {commit[:12]}: {kind}' for kind in kinds]
    return hits


def check(root, words=None, allow=None, revisions=None, out=sys.stdout, err=sys.stderr):
    root = Path(root)
    revisions = revisions or default_range(root)
    allowed, texts = read_allow(allow or root / ALLOW_FILE)
    listed = Path(words) if words else words_file()
    pattern, count = None, None
    if listed.is_file():
        terms = [word for word in read_lines(listed) if word.lower() not in allowed]
        pattern, count = word_pattern(terms), len(terms)
    hits = scan_files(root, pattern, texts)
    commits = scan_commits(root, revisions, pattern, texts)
    for line in hits + (commits or []):
        print(line, file=out)
    if commits is None:
        print(f'raspy-private: no commit is examined: the checkout does not have {revisions}; name one with --range', file=err)
    total = len(hits) + len(commits or [])
    if count is None:
        print('raspy-private: the word part did not run: there is no word list', file=err)
        print(f'raspy-private: patterns only, {total} hit(s)', file=out)
        return 1 if total or os.environ.get(REQUIRED_ENV) == '1' else 0
    print(f'raspy-private: patterns and {count} word(s) of the list, {total} hit(s)', file=out)
    return 1 if total else 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog='raspy-private', description='Stop a private text before a public repository holds it.')
    parser.add_argument('command', choices=('check',))
    parser.add_argument('--root', default='.', help='the checkout to examine (default: this folder)')
    parser.add_argument('--words', help=f'the word list (default: ${WORDS_ENV}, else ~/{DEFAULT_WORDS})')
    parser.add_argument('--allow', help=f'the allow file (default: {ALLOW_FILE} of the checkout)')
    parser.add_argument('--range', dest='revisions',
                        help='the commits whose author and message are examined (default: from the base on the remote, '
                             f'{", ".join(BASES)}, to HEAD)')
    args = parser.parse_args(argv)
    try:
        return check(args.root, args.words, args.allow, args.revisions)
    except Fault as fault:
        print(f'raspy-private: {fault}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
