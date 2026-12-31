# Software Design Description

How the specification tool is built to meet each requirement of [SRS.md](SRS.md), item by item, with the code and tests that carry it.

## Document control

| Field               | Value |
| ------------------- | ----- |
| Product             | spec, a plugin of raspy |
| Scope               | The design of each area of the SRS, with one chapter for each section or group of sections. |
| Authority           | This document decides how the tool is built in its scope. Where code and this document disagree, one is wrong; say which. |
| Companion documents | [SRS.md](SRS.md) states what the tool must do. |
| Change control      | A change of the design edits the exact lines in the same commit as the code. Git records the change. |

## Conventions

- Each item is a `#### SDD-<section>.<n> Title` heading.
- A trace comment follows it: `<!-- id: SDD-x.y | implements: SRS-XX-nn | code: path#Symbol | tests: path -->`.
- A cited item is never renumbered; new items are appended. A number that is absent belonged to a removed item, and no new item uses it.
- This document adds no behavior. A behavior that no SRS item requires goes to the SRS first.

## 1. Specification tree

One module, `lib/raspy_spec/spectree.py`, holds the compiler. `bin/raspy-spec` only starts it. The module reads the config, makes one record for each repository (its SRS items, its SDD items, the paths that they name, the kept test results), joins the optional top document to the SRS items, and writes the page and the JSON tree from that one data structure.

#### SDD-1.1 The config

<!-- id: SDD-1.1 | implements: SRS-ST-15 | code: lib/raspy_spec/spectree.py#load_config, lib/raspy_spec/spectree.py#ConfigError, lib/raspy_spec/spectree.py#main | tests: tests/test_spec_tree.py -->

- `main` refuses a command with two of these: a project name, `--config`, `--layout`.
- `load_config` reads one JSON object. The necessary fields are `schema`, `name` and `repositories`.
- `SCHEMAS` lists the four accepted schema names (SDD-1.12).
- It collects each problem: an unknown field, a missing field, a wrong type, a folder that does not exist.
- It raises one `ConfigError` with one line for each problem; `main` prints the lines and exits with the code of the error, 2.
- `top` is `null`, a path, or an object with `path`, `prefix` and `repository`.
- `page` is a folder for the compiled page (SDD-1.7).

| Field of a repository | Meaning |
| --- | --- |
| `name`, `path`, `layout` | Necessary. `path` is relative to the folder of the config; `~` is the home folder. `layout` is `single`, `domains`, `sections` or `none`. |
| `srs`, `sdd` | The places of the two documents, in schema `@2`. Schema `@1` has `sdd` and `tdd`. Necessary for `sections`. |
| `source` | `checkout` (the default) or a Git ref (SDD-1.9). |
| `test`, `prepare` | The test command, and a command that runs before it (SDD-1.8). |
| `result_prefixes` | Folders to put before a file name of the test report. |
| `code_endings`, `not_counted` | The file endings that are code, and the folders that the list of files with no owner leaves out. |
| `interface_names`, `flag_words` | Code names that a requirement can hold, and words that the page counts. |
| `spec_root` | A side folder (SDD-3.10). |
| `title` | The name on the page. |
| `remote`, `git`, `work`, `reasons` | Settings of other tools. The compiler accepts them and does not read them. |

#### SDD-1.2 The three layouts

<!-- id: SDD-1.2 | implements: SRS-ST-02 | code: lib/raspy_spec/spectree.py#parse_single, lib/raspy_spec/spectree.py#parse_domains, lib/raspy_spec/spectree.py#parse_sections | tests: tests/test_spec_tree.py -->

- Each layout has one parser that returns the SRS items, the SDD items, the groups (the sections or the domains) and the table rows that have an identifier.
- `single` and `sections` share two row readers: an SRS item is a `**XX-nn.**` line with a trace comment in the next three lines, and an SDD item is a heading of four or five `#` with `SDD-<numbers>` and a trace comment.
- A heading with no identifier above an SDD trace comment is still read as that item, and it is a fault.
- `sections` reads each `.md` file of the two folders in number order (`2.1` before `10.1`).
- `domains` reads `srs.md` and `sdd.md` of each domain folder: an item is a `### <id> <title>` heading with `key: value` lines.
- Lines inside a code fence are not read.
- The file names of each layout and the prefixes of the identifiers come from `specnames` for the vocabulary of the tree (SDD-1.12); each parser reads both sets.

#### SDD-1.3 The links and the form measures

<!-- id: SDD-1.3 | implements: SRS-ST-03, SRS-ST-13, SRS-ST-25 | code: lib/raspy_spec/spectree.py#load_repo, lib/raspy_spec/spectree.py#keep, lib/raspy_spec/spectree.py#parse_sdd_rows | tests: tests/test_spec_tree.py -->

- `load_repo` joins the two sides of the trace.
- A link to an identifier that is no item is a fault, except when a table row has that identifier: then the item keeps it in `rows` and the page shows it as text.
- A link that only one side states goes to the list `one_sided`, which is a measure.
- `keep` refuses the second item with one identifier, and the row readers compare the identifier of the trace comment with the identifier of its line.
- The measures of an SRS item: `has_must` (the word in any case of letters, in the requirement sentence where the layout has one, else in the item's text), `code_names`, `words` and `flag_words`.

#### SDD-1.4 The paths, the status and the files with no owner

<!-- id: SDD-1.4 | implements: SRS-ST-05, SRS-ST-07, SRS-ST-14 | code: lib/raspy_spec/spectree.py#resolve_paths, lib/raspy_spec/spectree.py#differs, lib/raspy_spec/spectree.py#declared_kinds, lib/raspy_spec/spectree.py#TEST_NAME | tests: tests/test_spec_tree.py -->

- `resolve_paths` looks at each path that an SDD item names: does it exist, does the file hold the symbol after `#`, and what is the kept result of a test path.
- A symbol with a dot, for example `Class.method`, is found when the file holds each of its names as a word: code does not hold the text with the dot.
- A test path is a support path (`support`) when a valid result holds no case of it and no file name matches `TEST_NAME`: the name of the file itself, or for a folder (`folder`) the name of each tracked file below it.
- A support path is not one of the tests of the item, so an item with support paths alone has the status `no test`.
- A support path owns its files as each other named path, and the page lists it as a measure and not as a gap.
- From these facts it sets one status for the SDD item, in the order of `ORDER`, and each SRS item takes the worst status of its SDD items.
- It then lists each tracked file with a code ending that no named path owns; a named folder owns each file in it.
- `differs` compares the declared status with the computed one: a marker with a gap kind (`pending`, `deviation`, `unverified`) disagrees with `proved`, and a marker that says only `implemented` disagrees with each other status.

#### SDD-1.5 The top document

<!-- id: SDD-1.5 | implements: SRS-ST-04 | code: lib/raspy_spec/spectree.py#parse_top, lib/raspy_spec/spectree.py#join, lib/raspy_spec/spectree.py#resolve_selector | tests: tests/test_spec_tree.py -->

- `parse_top` reads the numbered sections of the top document: a requirement is a `**XX-nn.**` line, and its trace comment gives the identifier with the prefix of the config and the field that names its requirements: `srs:`, or `sdd:` in a tree with the old names.
- An item with both fields gets the links of both.
- `resolve_selector` turns each name into SRS items: `repo:ID`, a pattern (`repo:LN-*`), a group (`repo:section/1`, `repo:domain/estimate`) or an area of a capability catalogue where the repository has one.
- The capability catalogue is the file `capability-catalog.json` beside the specification of the repository; `load_repo` reads it and keeps the SRS items of each area.
- `join` records the owner of each group and returns the faults (a name that matches nothing, a second owner) and the gaps (a group with no owner, a requirement that names `none`).

#### SDD-1.6 The levels of the tree

<!-- id: SDD-1.6 | implements: SRS-ST-01 | code: lib/raspy_spec/spectree.py#build, lib/raspy_spec/spectree.py#render | tests: tests/test_spec_tree.py -->

- `build` makes the one data structure.
- With a top document, the tree part of the page goes from each top requirement to its groups and items; a group that no top requirement owns is shown below its repository.
- With no top document, the tree part starts at the groups of each repository.

#### SDD-1.7 The page and the JSON tree

<!-- id: SDD-1.7 | implements: SRS-ST-06, SRS-ST-11, SRS-PJ-06, SRS-SP-06 | code: lib/raspy_spec/spectree.py#render, lib/raspy_spec/spectree.py#lists, lib/raspy_spec/spectree.py#as_json, lib/raspy_spec/spectree.py#md_html, lib/raspy_spec/spectree.py#set_spans, lib/raspy_spec/spectree.py#output_paths, lib/raspy_spec/spectree.py#in_checkout, lib/raspy_spec/spectree.py#home_git_dir, lib/raspy_spec/spectree.py#own_ignore | tests: tests/test_spec_tree.py -->

- `render` returns the page as text and `as_json` the same data with sorted keys; `main` writes them as `tree.html` and `tree.data.json` into the folder that `output_paths` gives.
- An SDD item that implements no SRS item is in its own part of the page, below the sections of its repository.
- That folder is the field `page` of the config, else the folder `raspy` inside the Git folder that `home_git_dir` finds: the common Git folder of the repository of the top document, else of the first repository with a specification.
- Git, a formatter and a linter do not read a file there, and each worktree shares it.
- `in_checkout` asks Git if a folder is in a working tree; for such a page folder `own_ignore` writes a `.gitignore` file with one `*` line, and `main` prints one line of caution.
- Each parser keeps the first and the last line of each section and each item (`set_spans`), and `md_html` turns those source lines into HTML: paragraphs, lists with levels, tables and code blocks.
- `inline` writes the line break tag `<br>` of the source as a line break, because a table cell has no other form for it; each other tag is text.
- The page prints each section with its text, each SRS item in full, and below it each SDD item in full inside a `details` element.
- One `style` element holds the style sheet (`STYLE`); the page has no script and no external file.
- No part of the output reads a clock.
- The compiler opens a specification file only to read it.

#### SDD-1.8 The kept test results

<!-- id: SDD-1.8 | implements: SRS-ST-08, SRS-ST-09, SRS-ST-28 | code: lib/raspy_spec/spectree.py#run_tests, lib/raspy_spec/spectree.py#load_results, lib/raspy_spec/spectree.py#results_valid, lib/raspy_spec/spectree.py#keep_results, templates/unittest_junit.py#main | tests: tests/test_spec_tree.py -->

- `run_tests` holds a lock file for each repository, runs the optional `prepare` command and then the `test` command with `{out}` replaced by a new file, and moves that file over the kept JUnit report only when the command wrote it.
- It writes the revision and the count of uncommitted paths beside the report.
- `keep_results` is the path of a pipeline: it takes a JUnit file that exists, refuses a file that is no XML and a config with more than one repository, and writes the file and the present revision in the same two places; it starts no command.
- With no `test` field in a repository of the config, `run_tests` raises a `ConfigError` before it makes a file, and `main` exits with 2.
- `load_results` counts the passed, failed and skipped cases for each test file: the attribute `file` of the `testcase`, else of a `testsuite` above it, else the name of a `testsuite` that is a path.
- pytest writes that attribute with the option `junit_family=xunit1`. The template `unittest_junit.py` writes it for unittest.
- `results_valid` accepts a report of the compiled revision, and a report of an earlier revision when `git diff` shows no change outside the two specification paths.

#### SDD-1.9 The source of a repository

<!-- id: SDD-1.9 | implements: SRS-ST-10, SRS-ST-23, SRS-PJ-06 | code: lib/raspy_spec/spectree.py#source_root, lib/raspy_spec/spectree.py#hide_worktree | tests: tests/test_spec_tree.py -->

- With the source `checkout`, the compiler reads the primary checkout.
- With a ref, `source_root` fetches the branch when the ref starts with the name of a remote, and keeps a detached worktree at `.claude/worktrees/spec-tree` of the repository at the commit of the ref.
- It runs `git worktree add --detach` one time and `git checkout --detach` in that worktree after that.
- `hide_worktree` adds the line of that worktree to `info/exclude` of the repository when no ignore rule holds already.
- It runs no other command that changes a repository.

#### SDD-1.10 The command

<!-- id: SDD-1.10 | implements: SRS-ST-12, SRS-ST-16, SRS-ST-17, SRS-ST-24 | code: bin/raspy-spec, lib/raspy_spec/spectree.py#main, lib/raspy_spec/spectree.py#not_proved | tests: tests/test_spec_tree.py -->

- `raspy-spec` has four commands of the tree, and `export` (SDD-1.11).
- `compile` writes the page and the JSON tree.
- `check` prints each fault as `file:line: problem` and exits with 1 when the list of faults is not empty; a gap and a measure are not in that list.
- With `--proved` it also prints the rows of `not_proved` (each SRS item whose status is not `proved` and whose trace comment has no gap) and exits with 1 when one exists.
- `test` runs `run_tests`, or `keep_results` with `--junit`.
- `form` prints each break of the item form (SDD-2.1).
- The module imports only the standard library.

| Exit code | Meaning |
| --- | --- |
| 0 | No finding. |
| 1 | A fault, an item that is not proved with `--proved`, or a break of the item form. |
| 2 | A problem of the arguments, of the config or of the test command. |
| 3 | A test run of the repository is in progress. |
| 4 | The folder has no specification (SDD-1.14). |

#### SDD-1.11 The copy of the tool
<!-- id: SDD-1.11 | implements: SRS-ST-18 | code: lib/raspy_spec/specexport.py#neutral, lib/raspy_spec/specexport.py#main, lib/raspy_spec/specexport.py#SOURCES | tests: tests/test_spec_tree.py -->

- `specexport.main` writes a folder: the command file with the given name (default `spec-tree`), a module folder with `spectree.py` and `specnames.py` (`SOURCES`), and `MANIFEST.json` with the commit of the source and the SHA-256 of each file.
- `neutral` takes the part between the two export marks out of the source (the `export` command itself) and replaces the name of the schema, the prefix of the environment variables, the name raspy in each folder, and the name of the command and of the package.
- `FORBIDDEN` lists the words that a copy cannot hold; the export looks for them in each file of the copy and in the given name, and writes nothing when one is left.
- `spectree.SCHEMAS` accepts the neutral schema name beside the name with raspy, so that the plugin and a copy read the same config.

#### SDD-1.12 The two sets of names
<!-- id: SDD-1.12 | implements: SRS-ST-19, SRS-ST-20 | code: lib/raspy_spec/specnames.py#vocabulary, lib/raspy_spec/specnames.py#kind, lib/raspy_spec/specnames.py#to_new, lib/raspy_spec/specnames.py#rewrite_ids, lib/raspy_spec/specnames.py#PLACES, lib/raspy_spec/specnames.py#RECORD_FIELDS, lib/raspy_spec/spectree.py#revision_paths, lib/raspy_spec/spectree.py#tree_vocabulary, lib/raspy_spec/spectree.py#record_fields, lib/raspy_spec/spectree.py#repo_fields | tests: tests/test_spec_names.py, tests/test_spec_tree.py -->

- `specnames` is the one module that spells the names of the two documents.
- `PREFIX`, `DESIGN_LINK`, `TOP_LINK`, `PLACES` and `RECORD_FIELDS` hold each name for the constants `OLD` and `NEW`.
- `vocabulary` takes the paths of a tree and gives `NEW` when a path is an SRS file or lies in an SRS folder outside `NOT_THE_TREE` (templates, vendored code, installed packages).
- `kind` gives the level of an identifier: with a vocabulary, its prefix decides; with none, the shape rule decides, so a cite in an old commit has one meaning.
- `to_new` and `rewrite_ids` change identifiers to the new names in one pass.
- `tree_vocabulary` in the compiler reads the paths of the compiled revision with `revision_paths` (`git ls-tree` for a ref, `git ls-files` for a checkout) and sets the default places of the layout.
- `record_fields` and `repo_fields` give the fields of a config from its schema; `load_config` always gives the settings in one internal form, so that each reader has one set of keys.

#### SDD-1.14 The specification that a command finds
<!-- id: SDD-1.14 | implements: SRS-ST-26, SRS-ST-27 | code: lib/raspy_spec/spectree.py#found_config, lib/raspy_spec/spectree.py#search_folders, lib/raspy_spec/spectree.py#no_specification, lib/raspy_spec/spectree.py#CONFIG_NAME, lib/raspy_spec/spectree.py#NO_SPECIFICATION | tests: tests/test_spec_tree.py -->

- `main` calls `found_config` when the command has no project name, no `--config` and no `--layout`. `--root` gives a different start folder.
- `search_folders` gives the start folder and each folder above it up to the top of its Git repository. Outside Git it gives the start folder only.
- In each folder, `found_config` takes `spec-tree.json` first.
- With no such file, it takes the layout `single` when the two documents of one vocabulary exist: `SRS.md` and `SDD.md`, or `SDD.md` and `TDD.md`, in `docs/spec`.
- With no result, `no_specification` gives a `ConfigError` with the code `NO_SPECIFICATION` (4) and one line.
- The line holds a shell command that copies each absent document from the templates. An exported copy has no templates, so its line names the files to write.

## 2. Specification standard

The checks of area SP are functions of the same module, `lib/raspy_spec/spectree.py`. They use the items and the line spans that the compiler already has. The templates and the review skill hold the rules that a person or an agent reads.

#### SDD-2.1 The form rules of an item

<!-- id: SDD-2.1 | implements: SRS-SP-07, SRS-SP-08, SRS-SP-09, SRS-SP-10, SRS-SP-11, SRS-SP-12, SRS-SP-13, SRS-SP-14 | code: lib/raspy_spec/spectree.py#form_faults, lib/raspy_spec/spectree.py#RULES, lib/raspy_spec/spectree.py#differs | tests: tests/test_spec_tree.py -->

- `form_faults` returns a list of pairs for one SRS item: the rule and the reason.
- It examines the requirement sentence with the code spans removed: the count of the word in capitals, a second sentence, a first word that is no EARS pattern, the count of words.
- It then reads the lines of the item: each top-level bullet is a part, a part with an unknown name is a break, text that is no part is a break, and the word in capitals in a part is a break.
- It counts code names that the config does not list in `interface_names`, checks the form of the identifier, and looks for a `status` field and for a `gap` that is not `#N`.
- `load_repo` stores the list in the item; the page has one list for each rule, and the JSON tree has the field `form`.
- A `gap:` field is a declared gap: `differs` reports it when each named test passes.

#### SDD-2.2 The check of the items that a change touches

<!-- id: SDD-2.2 | implements: SRS-SP-17 | code: lib/raspy_spec/spectree.py#form_command, lib/raspy_spec/spectree.py#touched_lines | tests: tests/test_spec_tree.py -->

- `raspy-spec form` prints one line for each break: the file, the line, the identifier, the rule and the reason, and exits with 1 when it prints a line.
- With `--base`, `touched_lines` reads `git diff -U0` against that revision, and the command examines only an item whose lines overlap a changed range.

#### SDD-2.3 The system requirements and the owner of a section

<!-- id: SDD-2.3 | implements: SRS-SP-02, SRS-SP-03, SRS-SP-04 | code: lib/raspy_spec/spectree.py#parse_sdd_rows, lib/raspy_spec/spectree.py#join, lib/raspy_spec/spectree.py#is_upward, lib/raspy_spec/spectree.py#build | tests: tests/test_spec_tree.py -->

- A requirement line of an SRS whose trace comment has an identifier that starts with `SYS-` is a system requirement, not an SRS item; `build` makes the top of the tree from these when the config names no top document.
- A comment in the three lines below a section heading gives the owner of the section in the field `sys:`, and the trace comment of an SRS item can name more owners.
- When a project has an owner in a section or a system requirement in an SRS, `join` works upward: a section with no owner, with two owners or with an unknown owner is a fault, and a requirement of a separate system document needs no `srs:` field.
- A project with no owner in a section keeps the downward names of its top document.

#### SDD-2.4 The form rules of an SDD item
<!-- id: SDD-2.4 | implements: SRS-SP-09, SRS-SP-13, SRS-SP-14, SRS-SP-23, SRS-SP-24, SRS-SP-25 | code: lib/raspy_spec/spectree.py#design_form_faults, lib/raspy_spec/spectree.py#form_command | tests: tests/test_spec_tree.py -->

- `design_form_faults` returns a list of pairs for one SDD item: the rule and the reason.
- It reads each line of the item below its heading.
- It does not read a table row, a line of a code block or a comment.
- In the layout `domains` it does not read the key lines below the heading.
- `load_repo` stores the list in the item, and it records a link that only one item states in the two items.
- `form_faults` gives the break of that link for the SRS item (SDD-2.1).
- `form_command` prints the breaks of the SRS items and of the SDD items.
- The page has one list for each rule, and the JSON tree has the field `form` in each item.

| Rule | Break of an SDD item |
| --- | --- |
| SP-09 | A line has the word in capitals outside a code span. |
| SP-13 | The trace comment has a status. |
| SP-14 | The gap is not `#N`. |
| SP-23 | One of the two items does not state a link. |
| SP-24 | The item names no code or no test, and it has no gap. |
| SP-25 | A line has more than `LINE_WORDS` (60) words. |

#### SDD-2.5 The templates
<!-- id: SDD-2.5 | implements: SRS-SP-01, SRS-SP-05 | code: templates/SRS.md, templates/SDD.md | tests: tests/test_spec_tree.py -->

- Each template has its document control, its conventions and one example in a code block. The compiler does not read a code block.
- The first chapter of the SRS template is the place of the system requirements.
- The second line of text of the SRS template says that the document holds no design and no decision.

#### SDD-2.6 The review skill
<!-- id: SDD-2.6 | implements: SRS-SP-19 | code: skills/spec-lint/SKILL.md | tests: tests/test_spec_tree.py -->

- The skill `spec-lint` is a list of steps for an agent that reviews a branch. It edits nothing.
- The first step runs `check` and `form` with no project name.
- The other steps are the rules that need a reader: a change of code with no change of its item, a closed gap, a decision record, a name of a person or a session.

## 3. The settings of a project

The compiler reads the settings from the specification that it finds (SDD-1.14), from arguments, from a config file or from a record. The tool changes no specification file: a person or an agent edits the files, and `check` finds the faults.

#### SDD-3.5 The project record
<!-- id: SDD-3.5 | implements: SRS-PJ-02, SRS-PJ-22 | code: lib/raspy_spec/spectree.py#projects_dir, lib/raspy_spec/spectree.py#find_config, lib/raspy_spec/spectree.py#native_config, lib/raspy_spec/spectree.py#NATIVE_KEYS, lib/raspy_spec/spectree.py#RECORD_PARTS | tests: tests/test_spec_tree.py -->

- `projects_dir` is the folder of the variable `RASPY_PROJECTS`, else `~/.config/raspy/projects`.
- `find_config` takes `<name>.json` from it. The file has the form of a config (SDD-1.1). No command of the tool writes it.
- For a record with the field `config`, `native_config` reads that file from the first repository: from the checkout, or with `git show` from the source ref.
- It copies the keys of `NATIVE_KEYS` and `top` into the record before the usual checks.
- A record can hold `note`, `control`, `reasons` and the list `parts`. A list `parts` with no `tree` stops each command; the compiler does not read the other fields.

#### SDD-3.10 The side folder
<!-- id: SDD-3.10 | implements: SRS-PJ-10 | code: lib/raspy_spec/spectree.py#load_repo, lib/raspy_spec/spectree.py#load_config | tests: tests/test_spec_tree.py -->

- A repository of a config can hold `spec_root`; the argument is `--spec-root`.
- `load_config` makes it an absolute path and refuses a path that is no folder, or that is below the top folder of a Git repository.
- `load_repo` keeps two folders: `root` and `spec_root`.
- `root` is the checkout or the worktree of the compiler. `resolve_paths` looks there for the code paths and the test paths.
- `spec_root` is the side folder, or else `root`. Each parser, the capability catalogue, the top document and `touched_lines` read it.

#### SDD-3.13 The settings as arguments
<!-- id: SDD-3.13 | implements: SRS-PJ-09 | code: lib/raspy_spec/spectree.py#arguments_config, lib/raspy_spec/spectree.py#settings_arguments, lib/raspy_spec/spectree.py#PlaceArgument, lib/raspy_spec/spectree.py#load_config | tests: tests/test_spec_tree.py -->

- `settings_arguments` adds the options `--layout`, `--srs`, `--sdd`, `--tdd` and `--spec-root` to `compile`, `check`, `form` and `test`.
- `arguments_config` makes one repository config from the arguments, with the folder of the command (or `--root`) as the checkout.
- It validates the config with `load_config` and its argument `data`, so that no file is read.
- A place with no `--layout` is refused.
- With `--tdd`, the arguments have the old meaning: `--sdd` is the requirements.
- Without it, `--srs` is the requirements and `--sdd` is the design; `--srs` together with `--tdd` is refused.
