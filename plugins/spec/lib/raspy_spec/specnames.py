# <!-- spec-names: keep-file -->
"""The names of the two specification documents, in the old and the new vocabulary (docs/spec-names.md).

Old: the SDD holds the requirements and the TDD holds the design. New (2026-11-24): the SRS holds the
requirements and the SDD holds the design. Each tree of files is in one vocabulary: a tree with an SRS file
or folder is new, and each other tree is old. Inside one tree no name is ambiguous.

A loose cite outside a tree (an old commit, a branch, an issue, a task file) uses the shape rule: a
requirement ID has an uppercase letter after its prefix (SDD-SC-01, SDD-P10.579, SRS-SC-01) and a design ID
has a digit or a lowercase placeholder (TDD-4.1, SDD-4.1, TDD-x.y.z). So `SDD-<uppercase>` is always an old
requirement ID. Lock and section names (`spec-lock: SDD-2.1`, `section: SDD-SC`) are not item IDs: only
the vocabulary of their tree gives their meaning.

Every reader and writer of the names imports them from here; no other module spells them.
"""
import re

OLD, NEW = 'old', 'new'
REQ, DESIGN = 'requirements', 'design'

# The ID prefix of each document.
PREFIX = {OLD: {REQ: 'SDD', DESIGN: 'TDD'}, NEW: {REQ: 'SRS', DESIGN: 'SDD'}}

# The trace field of a requirement that names its design items, and the field of a top document item that
# names its requirements.
DESIGN_LINK = {OLD: 'tdd', NEW: 'sdd'}
TOP_LINK = {OLD: 'sdd', NEW: 'srs'}

# The default places of the two documents for each layout. single: paths in the checkout. domains: the file
# names inside each domain folder. sections: the folder names below the specification root.
PLACES = {
    'single': {OLD: {REQ: 'docs/spec/SDD.md', DESIGN: 'docs/spec/TDD.md'},
               NEW: {REQ: 'docs/spec/SRS.md', DESIGN: 'docs/spec/SDD.md'}},
    'domains': {OLD: {REQ: 'sdd.md', DESIGN: 'tdd.md'}, NEW: {REQ: 'srs.md', DESIGN: 'sdd.md'}},
    'sections': {OLD: {REQ: 'SDD', DESIGN: 'TDD'}, NEW: {REQ: 'SRS', DESIGN: 'SDD'}},
}

# The fields of a repository in a project record. Schema @1 has the old meaning; schema @2 the new one.
SCHEMA_V1 = 'raspy.spec-tree@1'
SCHEMA_V2 = 'raspy.spec-tree@2'
# The identifiers before the name raspy. A record that has one is read and keeps it, with no time limit.
OLDER_V1 = 'dev-platform.spec-tree@1'
OLDER_V2 = 'dev-platform.spec-tree@2'
RECORD_FIELDS = {SCHEMA_V1: {REQ: 'sdd', DESIGN: 'tdd'}, 'spec-tree@1': {REQ: 'sdd', DESIGN: 'tdd'},
                 SCHEMA_V2: {REQ: 'srs', DESIGN: 'sdd'}, 'spec-tree@2': {REQ: 'srs', DESIGN: 'sdd'},
                 OLDER_V1: {REQ: 'sdd', DESIGN: 'tdd'}, OLDER_V2: {REQ: 'srs', DESIGN: 'sdd'}}

# An ID in any text: the prefix and the rest. The rest starts with a letter, a digit, or a placeholder in angle
# brackets (`TDD-<section>.<n>` in the conventions of a document).
ID = re.compile(r'(?<![A-Za-z0-9_-])(SRS|SDD|TDD)-((?:<[A-Za-z0-9 ._-]*>|[A-Za-z0-9])(?:[A-Za-z0-9._-]|<[A-Za-z0-9 ._-]*>)*)')

# A tracked path that marks a tree as new: an SRS file or folder in any layout.
NEW_MARK = re.compile(r'(^|/)(SRS\.md$|srs\.md$|SRS/)')


# Folders whose files are not the spec of the tree: the templates of new repositories, vendored code and
# installed packages. An SRS file there does not make the tree new.
NOT_THE_TREE = re.compile(r'(^|/)(templates|vendor|node_modules)/')


def vocabulary(paths):
    """OLD or NEW for a tree, from its tracked paths (an iterable of relative paths, for example from
    `git ls-tree -r --name-only <ref>`). NEW when a path is an SRS file or lies in an SRS folder, outside
    the folders of NOT_THE_TREE."""
    return NEW if any(NEW_MARK.search(p) and not NOT_THE_TREE.search(p) for p in paths) else OLD


def kind(item_id, vocab=None):
    """REQ or DESIGN for a prefixed ID, or None when it has no known prefix. With VOCAB, the prefix decides.
    Without it, the shape rule decides an `SDD-` ID: an uppercase letter after the prefix is a requirement."""
    m = ID.fullmatch(item_id)
    if not m:
        return None
    prefix, rest = m.groups()
    if vocab is not None:
        names = PREFIX[vocab]
        return REQ if prefix == names[REQ] else DESIGN if prefix == names[DESIGN] else None
    if prefix == 'SRS':
        return REQ
    if prefix == 'TDD':
        return DESIGN
    return REQ if rest[0].isupper() else DESIGN


def to_new(item_id, vocab=None):
    """The ID in the new vocabulary: SDD-SC-01 -> SRS-SC-01, TDD-4.1 -> SDD-4.1. An ID that is already new,
    or that has no known prefix, comes back unchanged. VOCAB as for kind()."""
    k = kind(item_id, vocab)
    m = ID.fullmatch(item_id)
    if k is None or m is None:
        return item_id
    return f'{PREFIX[NEW][k]}-{m.group(2)}'


def rewrite_ids(text):
    """Every ID of an OLD tree's text in the new vocabulary, in one pass: SDD- becomes SRS- and TDD- becomes
    SDD-. Only for text that is known to be old; one pass, so no ID is rewritten twice."""
    step = {'SDD': 'SRS', 'TDD': 'SDD', 'SRS': 'SRS'}
    return ID.sub(lambda m: f'{step[m.group(1)]}-{m.group(2)}', text)


def bare(item_id, vocab=None):
    """The ID of a requirement without its document prefix: SDD-SC-01 and SRS-SC-01 -> SC-01. Each other ID
    comes back unchanged. VOCAB as for kind()."""
    m = ID.fullmatch(item_id)
    return m.group(2) if m and kind(item_id, vocab) == REQ else item_id
