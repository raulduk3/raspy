# Spec document names

<!-- spec-names: keep-file -->

On 2026-11-24 the owner gave the two spec documents the names of their standards. During a transition period, a repository uses the old names or the new names. This page gives the two vocabularies and the rules to read them.

## The two documents

- The requirements document is the SRS (Software Requirements Specification, ISO/IEC/IEEE 29148). It states what the system must do.
- The design document is the SDD (Software Design Description, IEEE 1016). It states how the system meets each requirement.

In the old vocabulary, the requirements document had the name "SDD" and the design document had the name "TDD" (Technical Design Description). Thus the name SDD has a different meaning in each vocabulary. Read it in the vocabulary of its tree.

The levels (ISO/IEC/IEEE 29148), from the top:

1. StRS: the top document. Only Acme has one: `spec/COMPANY.md`, prefix `CO`.
2. SyRS: the chapter "SY. System requirements" of the SRS. Its IDs (`SYS-PL-01`) do not change.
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
| Project record schema | `raspy.spec-tree@1`, fields `sdd` and `tdd` | `raspy.spec-tree@2`, fields `srs` and `sdd` |
| Amendment ledger | `SPEC-AMENDMENTS.md` | `SPEC-AMENDMENTS.md` (no change) |

## The vocabulary of a tree

Each spec tree uses one vocabulary. The files of the tree show which one:

- A tree with an SRS file or an SRS folder (`SRS.md`, `srs.md` or `SRS/`) uses the new names.
- All other trees use the old names. A tree with only an `SDD.md` is old: a new tree always has an SRS.

In one tree there is no ambiguity. `raspy-loop tier <path>` gives the layout (`spec=single|domains|sections|none`). The files give the vocabulary.

Write new items in the vocabulary of the tree. Do not mix the two vocabularies in one tree. Do not rename files or IDs by hand: use `raspy-spec migrate`.

## Cites across time

Old commits, branches, issues and task files can cite IDs in the two vocabularies. Use the shape of the ID:

- `SDD-` and then an uppercase letter (`SDD-SC-01`, `SDD-P10.579`, `SDD-D75`) is always an old requirement ID. Read it as `SRS-…` (`SRS-SC-01`).
- A prefix and then a digit is a design ID: `TDD-4.1` (old) or `SDD-4.1` (new).
- `SRS-…` is a new requirement ID.

Only the vocabulary of the tree resolves these exceptions:

- Lock names and section names. For example, voice-agent-server uses `spec-lock: SDD-2.1` for requirement section 2.1, and `TDD-FRONT`.
- Placeholders, for example `TDD-x.y.z`.

## Transition

1. Phase 0: a dual-read release of the platform. The `raspy-spec` tool, the global Git hooks and the guards read the two vocabularies. A project record with the schema `@2` has the fields `srs` and `sdd`. A record with the schema `@1` keeps the old meaning: `sdd` is the requirements and `tdd` is the design.
2. Phase 1: raspy and the personal repositories.
3. Phase 2: the Acme repositories. Each gets one draft PR, and the owner merges it.
4. Phase 3: voice-agent-server, only on the word of the owner.

`raspy-spec migrate` converts one checkout in one commit. It is deterministic and idempotent. With `--dry-run` it shows the change and writes nothing. It refuses a tree with uncommitted changes. It calculates the lock hashes again. It can convert an open branch before its merge.

After all phases, the tool continues to read the old names, because the history uses them. It gives a warning about old names in new commits.

## Not renamed

`skills/tdd` and `vendor/pstack` keep their names. There, "TDD" means test-driven development, not a spec document.
