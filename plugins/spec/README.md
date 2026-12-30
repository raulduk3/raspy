# spec

A specification tree for a project. The tree joins four levels in one chain: the system requirements, the requirements (the SRS), the design (the SDD), and the code and tests that the design names. The command `raspy-spec` compiles the tree and finds its faults. It changes no file: a person or an agent edits the specification with the code and the tests, and the check finds where they differ.

The tool needs Python 3 and Git. It uses no package outside the standard library.

## What the plugin adds

| Part | What it does |
| --- | --- |
| `bin/raspy-spec` | The command. A session that has the plugin finds it on its path. |
| `skills/spec-lint` | Check a specification against its conventions before a change merges. |

## Commands

Read and check:

```
raspy-spec check   --layout single
raspy-spec compile --layout single
raspy-spec form    --layout single --base main
raspy-spec test    PROJECT
```

With `--layout single` and no other argument, the two documents are `docs/spec/SRS.md` and `docs/spec/SDD.md`.

The first documents: copy `templates/SRS.md` and `templates/SDD.md` to `docs/spec/`.

`raspy-spec export DIR` writes a copy of the tool with a neutral name, for a repository that keeps the tool in its own tree.

## Settings

The settings of a project come from one of three places:

1. Arguments: `--layout`, `--srs`, `--sdd`, `--root`. No file is read.
2. A config file: `--config FILE`.
3. A project record: `raspy-spec check PROJECT` reads the record of that name from the projects folder.

The file [docs/spec-names.md](docs/spec-names.md) gives the names of the two documents and of their items.

## The specification of the tool

The tool has its own specification in the form that it defines: [docs/spec/SRS.md](docs/spec/SRS.md) holds 53 requirements, and [docs/spec/SDD.md](docs/spec/SDD.md) holds 19 design items with their code and tests. Check it with `bin/raspy-spec check --layout single` in this folder.

## Tests

```
python3 -m unittest discover -s tests -p 'test_*.py'
```
