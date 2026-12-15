# spec

A specification tree for a project. The tree joins four levels in one chain: the system requirements, the requirements (the SRS), the design (the SDD), and the code and tests that the design names. The command `raspy-spec` compiles the tree, finds its faults and changes it through controlled write commands.

The tool needs Python 3 and Git. It uses no package outside the standard library.

## What the plugin adds

| Part | What it does |
| --- | --- |
| `bin/raspy-spec` | The command. A session that has the plugin finds it on its path. |
| `hooks/spec_guard.py` | A hook before each edit and each shell command. Where the control is on for a project, it refuses a direct edit of a specification file and names the command to use. |
| `hooks/git/pre-commit` | A Git hook that refuses specification content that no command recorded. Use it with `core.hooksPath`, or call `raspy-spec staged` from the hook that the repository has. |
| `skills/intake` | Turn a goal, notes or a transcript into specification changes and tasks. |
| `skills/distill` | Turn a raw record into ranked candidate requirements for a person to read. |
| `skills/spec-lint` | Check a specification against its conventions before a change merges. |

## Commands

Read and check:

```
raspy-spec check   --layout single
raspy-spec compile --layout single
raspy-spec form    --layout single --base main
raspy-spec test    PROJECT
raspy-spec find "text"
raspy-spec why ID
```

With `--layout single` and no other argument, the two documents are `docs/spec/SRS.md` and `docs/spec/SDD.md`.

Change:

```
raspy-spec start --layout single
raspy-spec add --level system --area XX --text FILE
raspy-spec add --level requirement --section XX --new TITLE --owner SYS-ID
raspy-spec add --level requirement --section S --text FILE
raspy-spec set ID --text FILE
raspy-spec link DESIGN-ID REQUIREMENT-ID
raspy-spec confirm N ID=same
```

`raspy-spec find --help` lists each write command. A write command first shows the items that the change touches. `raspy-spec confirm` then writes the change.

`raspy-spec export DIR` writes a copy of the tool with a neutral name, for a repository that keeps the tool in its own tree.

## Settings

The settings of a project come from one of three places:

1. Arguments: `--layout`, `--srs`, `--sdd`, `--root`. No file is read.
2. A config file: `--config FILE`.
3. A project record: `raspy-spec check PROJECT` reads the record of that name from the projects folder.

The file [docs/spec-names.md](docs/spec-names.md) gives the names of the two documents and of their items.

## The specification of the tool

The tool has its own specification in the form that it defines: [docs/spec/SRS.md](docs/spec/SRS.md) holds 68 requirements, and [docs/spec/SDD.md](docs/spec/SDD.md) holds 23 design items with their code and tests. Check it with `bin/raspy-spec check --layout single` in this folder.

## Names that will change

The state folder (`~/.local/state/raspy`), the projects folder (`~/.config/raspy/projects`), the variables `RASPY_STATE` and `RASPY_PROJECTS`, and the schema `raspy.spec-tree@1` and `@2` of a project record had the name `dev-platform` before. For one release a tool reads the older name where the machine does not have the new one, and it writes the new name. An identifier in stored data is the exception: the older identifier is read with no time limit. The commands `raspy-spec`, `raspy-loop`, `raspy-forge`, `raspy-project` and `raspy-private` had the prefix `dev-` before. For one release each older name is a link to the command.

## Tests

```
python3 -m unittest discover -s tests -p 'test_*.py'
```
