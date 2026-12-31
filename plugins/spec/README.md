# spec

A specification tree for a project. The tree joins four levels in one chain: the system requirements, the requirements (the SRS), the design (the SDD), and the code and tests that the design names. The command `raspy-spec` compiles the tree and finds its faults. It changes no specification file and no tracked file: a person or an agent edits the specification with the code and the tests, and the check finds where they differ.

The tool needs Python 3 and Git. It uses no package outside the standard library.

## What the plugin adds

| Part | What it does |
| --- | --- |
| `bin/raspy-spec` | The command. A Claude Code session that has the plugin finds it on its path. In a terminal, write its full path: `python3 <this folder>/bin/raspy-spec`. |
| `skills/spec-lint` | Check a specification against its conventions before a change merges. |
| `templates/SRS.md`, `templates/SDD.md` | The first two documents of a specification. |
| `templates/unittest_junit.py` | A test command for a repository that uses unittest. |

## Start

1. In your repository, run `raspy-spec check`. With no specification, it prints one line with the command that makes one from the templates, and exits with 4.
2. Run the command of that line. It copies the two templates to `docs/spec/`.
3. Write one requirement in `docs/spec/SRS.md` and one design item in `docs/spec/SDD.md`. The section "Conventions" of each file gives the form.
4. Run `raspy-spec check` again. It prints the status of the items, and each fault as `file:line: problem`.

## Commands

```
raspy-spec check                 the faults of the tree
raspy-spec check --proved        also each requirement that is not proved and names no gap
raspy-spec form --base main      the items of this change that break a rule of the item form
raspy-spec compile               one page with the full tree, in the Git folder of the repository
raspy-spec test                  run the test command of the config file and keep the results
raspy-spec test --junit FILE     keep the report of a test run that a pipeline did; run no test
raspy-spec export DIR            a copy of the tool with a neutral name, for a repository that keeps the tool in its own tree
```

The plain check fails on a fault of the structure only: a link to an item that does not exist, an identifier that occurs two times, a section with no owner. An absent test, a failing test and a symbol that the code does not hold are not faults. The page shows them, and `check --proved` fails on an item with no passing test.

| Exit code | Meaning |
| --- | --- |
| 0 | No finding. |
| 1 | `check` found a fault or an item that is not proved, or `form` found a break. |
| 2 | A problem of the arguments, of the config file or of the test command. |
| 3 | A test run of this repository is in progress. |
| 4 | The folder has no specification. |

## Settings

No setting is necessary for the two documents `docs/spec/SRS.md` and `docs/spec/SDD.md`. A command looks in its folder, then in each folder above it up to the top of the repository. In each folder it takes the config file `spec-tree.json`, else the two documents.

You can give the settings in three other ways:

1. Arguments: `--layout`, with `--srs`, `--sdd` and `--spec-root` (or `--sdd` and `--tdd` for the [old names](docs/spec-names.md)). The tool reads no config file. `--root` gives the folder.
2. A config file at a different place: `--config FILE`.
3. A project name: `raspy-spec check NAME` reads `~/.config/raspy/projects/NAME.json`, a config file that you or a second tool keeps outside the repository. The variable `RASPY_PROJECTS` gives a different folder.

### The config file

The file is necessary for a test command, for a different place or layout of the documents, and for a project with more than one repository. Write `spec-tree.json` at the top of the repository and commit it:

```json
{
  "schema": "spec-tree@2",
  "name": "my-project",
  "repositories": [
    {
      "name": "my-project",
      "path": ".",
      "layout": "single",
      "srs": "docs/spec/SRS.md",
      "sdd": "docs/spec/SDD.md",
      "test": "python3 -m pytest -q -o junit_family=xunit1 --junitxml={out} tests"
    }
  ]
}
```

`srs` and `sdd` are optional for the layout `single`. The other optional fields are in the item SDD-1.1 of [docs/spec/SDD.md](docs/spec/SDD.md).

### The test command

`raspy-spec test` runs the command of the field `test` in the folder of the repository, with `{out}` replaced by the path of a new file. The command writes a JUnit report to that path. Each `testcase`, or a `testsuite` above it, has the attribute `file` with the path of the test file. Without this attribute, the tool cannot connect a result to a test, and the item stays at `test not run`.

- pytest: `python3 -m pytest -q -o junit_family=xunit1 --junitxml={out} tests`. The option `junit_family=xunit1` is necessary: the default report has no attribute `file`.
- unittest: copy `templates/unittest_junit.py` to your repository, for example to `tools/`. Then the command is `python3 tools/unittest_junit.py tests {out}`.

A result counts for the commit that the tests ran on. It also counts for a later commit that changes the specification only. Commit the code before you run `raspy-spec test`. The results are in `~/.local/state/raspy/spec`; the variable `RASPY_STATE` gives a different folder.

## The specification of the tool

The tool has its own specification in the form that it defines: [docs/spec/SRS.md](docs/spec/SRS.md) and [docs/spec/SDD.md](docs/spec/SDD.md). In this folder, `bin/raspy-spec check` examines it. The file [docs/spec-names.md](docs/spec-names.md) gives the names of the two documents and of their items.

## Tests

```
python3 -m unittest discover -s tests -p 'test_*.py'
```
