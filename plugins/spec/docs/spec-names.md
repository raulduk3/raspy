# Spec document names

<!-- spec-names: keep-file -->

The two documents of a specification have the names of their standards. An older repository can use an earlier set of names. The tool reads the two sets. This page gives the two vocabularies and the rules to read an identifier.

## The two documents

- The requirements document is the SRS (Software Requirements Specification, ISO/IEC/IEEE 29148). It states what the system must do.
- The design document is the SDD (Software Design Description, IEEE 1016). It states how the system meets each requirement.

In the old vocabulary, the requirements document had the name "SDD" and the design document had the name "TDD" (Technical Design Description). Thus the name SDD has a different meaning in each vocabulary. Read it in the vocabulary of its tree.

The levels (ISO/IEC/IEEE 29148), from the top:

1. StRS: the top document. It is optional, for a project with more than one repository. The config gives its path and its prefix, for example `CO`.
2. SyRS: the first chapter of the SRS, the system requirements. Its IDs (`SYS-PL-01`) are the same in the two vocabularies.
3. SRS.
4. SDD.
5. The code and the tests.

## Old name to new name

| Item | Old name | New name |
| --- | --- | --- |
| Requirements file, single layout | `docs/spec/SDD.md` | `docs/spec/SRS.md` |
| Design file, single layout | `docs/spec/TDD.md` | `docs/spec/SDD.md` |
| Files, domain layout | `docs/spec/<domain>/sdd.md` and `tdd.md` | `docs/spec/<domain>/srs.md` and `sdd.md` |
| Folders, section layout | `<root>/SDD/<n>.md` and `<root>/TDD/<n>.md` | `<root>/SRS/<n>.md` and `<root>/SDD/<n>.md` |
| Requirement trace ID (item `**SC-01.**`) | `SDD-SC-01` | `SRS-SC-01` |
| Design item heading | `#### TDD-4.1 Title` | `#### SDD-4.1 Title` |
| Link from a requirement to its design | `tdd:` | `sdd:` |
| Link from a design item to its requirement | `implements: SDD-SC-01` | `implements: SRS-SC-01` |
| Section comment | `section: SDD-SC \| sys: SYS-PL-01` | `section: SRS-SC \| sys: SYS-PL-01` |
| Link from a top document item (`CO`) down | `sdd:` | `srs:` |
| Config schema | `spec-tree@1`, fields `sdd` and `tdd` | `spec-tree@2`, fields `srs` and `sdd` |

The tool also accepts the schema names `raspy.spec-tree@1` and `raspy.spec-tree@2`, with the same meaning.

## The vocabulary of a tree

Each spec tree uses one vocabulary. The files of the tree show which one:

- A tree with an SRS file or an SRS folder (`SRS.md`, `srs.md` or `SRS/`) uses the new names.
- All other trees use the old names. A tree with only an `SDD.md` is old: a new tree always has an SRS.

In one tree there is no ambiguity. The settings give the layout (`single`, `domains`, `sections` or `none`). The files give the vocabulary. An SRS file in a folder `templates`, `vendor` or `node_modules` does not count.

Write new items in the vocabulary of the tree. Do not mix the two vocabularies in one tree. To change a tree to the new names, change all its files and IDs in one commit, then run `raspy-spec check`.

## Cites across time

Old commits, branches, issues and task files can cite IDs in the two vocabularies. Use the shape of the ID:

- `SDD-` and then an uppercase letter (`SDD-SC-01`, `SDD-P10.579`, `SDD-D75`) is always an old requirement ID. Read it as `SRS-…` (`SRS-SC-01`).
- A prefix and then a digit is a design ID: `TDD-4.1` (old) or `SDD-4.1` (new).
- `SRS-…` is a new requirement ID.

Only the vocabulary of the tree resolves these exceptions:

- Section names, for example `section: SDD-2.1` for section 2.1 of the requirements of an old tree.
- Placeholders, for example `TDD-x.y.z`.

## Not renamed

The skill `tdd` of the plugin `method` keeps its name. There, "TDD" means test-driven development, not a specification document.
