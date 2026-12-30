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
- A trace comment follows it: `<!-- id: SDD-x.y | implements: XX-nn | code: path#Symbol | tests: path or none -->`.
- A cited item is never renumbered; new items are appended. A number that is absent is an item of the machine that installs the tool.
- This document adds no behavior. A behavior that no SRS item requires goes to the SRS first.

## 1. Specification tree

One module, `lib/raspy_spec/spectree.py`, holds the compiler. `bin/raspy-spec` only starts it. The module reads the config, makes one record for each repository (its SRS items, its SDD items, the paths that they name, the kept test results), joins the optional top document to the SRS items, and writes the page and the JSON tree from that one data structure. The start of the module is the script of the Acme company specification of 2026-11-17; on that day the two programs gave the same status, links and paths for each of 1,011 SRS items and 668 SDD items.

#### SDD-1.1 The config and the project name

<!-- id: SDD-1.1 | implements: ST-15 | code: lib/raspy_spec/spectree.py#load_config, lib/raspy_spec/spectree.py#find_config | tests: tests/test_spec_tree.py -->

- `load_config` reads one JSON file with the schema `raspy.spec-tree@1`.
- It collects each problem (an unknown field, a missing field, a wrong type, a folder that does not exist) and raises one `ConfigError` with one line for each; `main` prints them and exits with 2.
- The fields of a repository: `name`, `path` (relative to the folder of the config; `~` is the home folder), `layout`, and the optional `title`, `source`, `sdd`, `tdd`, `test`, `prepare`, `code_endings`, `not_counted`, `flag_words`, `interface_names`, `result_prefixes`.
- `top` is `null`, a path, or an object with `path`, `prefix` and `repository`.
- `find_config` takes the project record `<name>.json` from the projects folder of the platform (SDD-3.5); with no such record it raises a `ConfigError`, and no registry line names a config.

#### SDD-1.2 The three layouts

<!-- id: SDD-1.2 | implements: ST-02 | code: lib/raspy_spec/spectree.py#parse_single, lib/raspy_spec/spectree.py#parse_domains, lib/raspy_spec/spectree.py#parse_sections | tests: tests/test_spec_tree.py -->

- Each layout has one parser that returns the SRS items, the SDD items, the groups (the sections or the domains) and the table rows that have an identifier.
- `single` and `sections` share two row readers: an SRS item is a `**XX-nn.**` line with a trace comment in the next three lines, and a SDD item is a heading of four or five `#` with `SDD-<numbers>` and a trace comment.
- A heading with no identifier above a SDD trace comment is still read as that item, and it is a fault.
- `sections` reads each `.md` file of the two folders in number order (`2.1` before `10.1`).
- `domains` reads `srs.md` and `sdd.md` of each domain folder: an item is a `### <id> <title>` heading with `key: value` lines.
- Lines inside a code fence are not read.
- The file names of each layout and the prefixes of the identifiers come from `specnames` for the vocabulary of the tree (SDD-1.12); each parser reads both sets.

#### SDD-1.3 The links and the form measures

<!-- id: SDD-1.3 | implements: ST-03, ST-13, SRS-ST-25 | code: lib/raspy_spec/spectree.py#load_repo, lib/raspy_spec/spectree.py#keep, lib/raspy_spec/spectree.py#parse_sdd_rows | tests: tests/test_spec_tree.py -->

- `load_repo` joins the two sides of the trace.
- A link to an identifier that is no item is a fault, except when a table row has that identifier: then the item keeps it in `rows` and the page shows it as text.
- A link that only one side states goes to the list `one_sided`, which is a measure.
- `keep` refuses the second item with one identifier, and the row readers compare the identifier of the trace comment with the identifier of its line.
- The measures of an SRS item: `has_must` (the word in any case of letters, in the requirement sentence where the layout has one, else in the item's text), `code_names`, `words` and `flag_words`.

#### SDD-1.4 The paths, the status and the files with no owner

<!-- id: SDD-1.4 | implements: ST-05, ST-07, ST-14 | code: lib/raspy_spec/spectree.py#resolve_paths, lib/raspy_spec/spectree.py#differs, lib/raspy_spec/spectree.py#declared_kinds, lib/raspy_spec/spectree.py#TEST_NAME | tests: tests/test_spec_tree.py -->

- `resolve_paths` looks at each path that a SDD item names: does it exist, does the file hold the symbol after `#`, and what is the kept result of a test path.
- A symbol with a dot, for example `Class.method`, is found when the file holds each of its names as a word: code does not hold the text with the dot.
- A test path is a support path (`support`) when a valid result holds no case of it and no file name matches `TEST_NAME`: the name of the file itself, or for a folder (`folder`) the name of each tracked file below it.
- A support path is not one of the tests of the item, so an item with support paths alone has the status `no test`.
- A support path owns its files as each other named path, and the page lists it as a measure and not as a gap.
- From these facts it sets one status for the SDD item, in the order of `ORDER`, and each SRS item takes the worst status of its SDD items.
- It then lists each tracked file with a code ending that no named path owns; a named folder owns each file in it.
- `differs` compares the declared status with the computed one: a marker with a gap kind (`pending`, `deviation`, `unverified`) disagrees with `proved`, and a marker that says only `implemented` disagrees with each other status.

#### SDD-1.5 The top document

<!-- id: SDD-1.5 | implements: ST-04 | code: lib/raspy_spec/spectree.py#parse_top, lib/raspy_spec/spectree.py#join, lib/raspy_spec/spectree.py#resolve_selector | tests: tests/test_spec_tree.py -->

- `parse_top` reads the numbered sections of the top document: a requirement is a `**XX-nn.**` line, and its trace comment gives the identifier with the prefix of the config and the field that names its requirements: `srs:`, or `sdd:` in a tree with the old names.
- An item with both fields gets the links of both.
- `resolve_selector` turns each name into SRS items: `repo:ID`, a pattern (`repo:LN-*`), a group (`repo:section/1`, `repo:domain/estimate`) or an area of a capability catalogue where the repository has one.
- The capability catalogue is the file `capability-catalog.json` beside the specification of the repository; `load_repo` reads it and keeps the SRS items of each area.
- `join` records the owner of each group and returns the faults (a name that matches nothing, a second owner) and the gaps (a group with no owner, a requirement that names `none`).

#### SDD-1.6 The levels of the tree

<!-- id: SDD-1.6 | implements: ST-01 | code: lib/raspy_spec/spectree.py#build, lib/raspy_spec/spectree.py#render | tests: tests/test_spec_tree.py -->

- `build` makes the one data structure.
- With a top document, the tree part of the page goes from each top requirement to its groups and items; a group that no top requirement owns is shown below its repository.
- With no top document, the tree part starts at the groups of each repository.

#### SDD-1.7 The page and the JSON tree

<!-- id: SDD-1.7 | implements: ST-06, ST-11, SRS-PJ-06 | code: lib/raspy_spec/spectree.py#render, lib/raspy_spec/spectree.py#lists, lib/raspy_spec/spectree.py#as_json, lib/raspy_spec/spectree.py#md_html, lib/raspy_spec/spectree.py#set_spans, lib/raspy_spec/spectree.py#output_paths, lib/raspy_spec/spectree.py#in_checkout, lib/raspy_spec/spectree.py#home_git_dir, lib/raspy_spec/spectree.py#own_ignore | tests: tests/test_spec_tree.py -->

- `render` returns the page as text and `as_json` the same data with sorted keys; `main` writes them as `tree.html` and `tree.data.json` into the folder that `output_paths` gives.
- That folder is the field `page` of the record, else the folder `raspy` inside the Git folder that `home_git_dir` finds: the common Git folder of the repository of the top document, else of the first repository with a specification.
- Git, a formatter and a linter do not read a file there, and each worktree shares it.
- `in_checkout` asks Git if a folder is in a working tree; for such a page folder `own_ignore` writes a `.gitignore` file with one `*` line, and `main` prints one line of caution.
- Each parser keeps the first and the last line of each section and each item (`set_spans`), and `md_html` turns those source lines into HTML: paragraphs, lists with levels, tables and code blocks.
- `inline` writes the line break tag `<br>` of the source as a line break, because a table cell has no other form for it; each other tag is text.
- The page prints each section with its text, each SRS item in full, and below it each SDD item in full inside a `details` element.
- One `style` element holds the style sheet (`STYLE`); the page has no script and no external file.
- No part of the output reads a clock.
- The compiler opens a specification file only to read it.

#### SDD-1.8 The kept test results

<!-- id: SDD-1.8 | implements: ST-08, ST-09 | code: lib/raspy_spec/spectree.py#run_tests, lib/raspy_spec/spectree.py#load_results, lib/raspy_spec/spectree.py#results_valid, lib/raspy_spec/spectree.py#keep_results | tests: tests/test_spec_tree.py -->

- `run_tests` holds a lock file for each repository, runs the optional `prepare` command and then the `test` command with `{out}` replaced by a new file, and moves that file over the kept JUnit report only when the command wrote it.
- It writes the revision and the count of uncommitted paths beside the report.
- `keep_results` is the path of a pipeline: it takes a JUnit file that exists, refuses a file that is no XML and a config with more than one repository, and writes the file and the present revision in the same two places; it starts no command.
- `load_results` counts the passed, failed and skipped cases for each test file.
- `results_valid` accepts a report of the compiled revision, and a report of an earlier revision when `git diff` shows no change outside the two specification paths.

#### SDD-1.9 The source of a repository

<!-- id: SDD-1.9 | implements: ST-10, SRS-ST-23 | code: lib/raspy_spec/spectree.py#source_root | tests: tests/test_spec_tree.py -->

- With the source `checkout`, the compiler reads the primary checkout.
- With a ref, `source_root` fetches the branch when the ref starts with the name of a remote, and keeps a detached worktree at `.claude/worktrees/spec-tree` of the repository at the commit of the ref.
- It runs `git worktree add --detach` one time and `git checkout --detach` in that worktree after that.
- It runs no other command that changes a repository.

#### SDD-1.10 The command

<!-- id: SDD-1.10 | implements: ST-12, ST-16, SRS-ST-17, SRS-ST-24 | code: bin/raspy-spec, lib/raspy_spec/spectree.py#main, lib/raspy_spec/spectree.py#not_proved | tests: tests/test_spec_tree.py -->

- `raspy-spec` has four commands of the tree.
- `compile` writes the page and the JSON tree.
- `check` prints each fault as `file:line: problem` and exits with 1 when the list of faults is not empty; a gap and a measure are not in that list.
- With `--proved` it also prints the rows of `not_proved` (each SRS item whose status is not `proved` and whose trace comment has no gap) and exits with 1 when one exists.
- `test` runs `run_tests`, or `keep_results` with `--junit`.
- `form` prints each break of the item form (SDD-2.1).
- `main` gives `export` to `specexport.py`.
- The module imports only the standard library.
- `bin/raspy-spec` gives the verb `migrate` to `specmigrate` (SDD-1.13) before `main` runs.

#### SDD-1.11 The copy of the tool
<!-- id: SDD-1.11 | implements: ST-18, PJ-02 | code: lib/raspy_spec/specexport.py#neutral, lib/raspy_spec/specexport.py#main, lib/raspy_spec/spectree.py#native_config, lib/raspy_spec/specexport.py#SOURCES | tests: tests/test_spec_tree.py -->

- `specexport.main` writes a folder: the command file with the given name (default `spec-tree`), a module folder with `spectree.py` and `specnames.py` (`SOURCES`), and `MANIFEST.json` with the commit of the source and the SHA-256 of each file.
- `neutral` takes the part between the two export marks out of the source (the `export` command itself) and replaces the name of the schema, the prefix of the environment variables, the name of the platform in each folder and the name of the command and of the package.
- `FORBIDDEN` lists the names of the platform; the export looks for them in each file of the copy and in the given name, and writes nothing when one is left.
- `spectree.SCHEMAS` accepts the neutral schema name beside the name of the platform, so that the platform reads the config that a copy reads.
- `native_config` is the other side: for a record with the field `config` it reads that file from the first repository, from the checkout or with `git show` from the source ref, and copies the keys of `NATIVE_KEYS` and `top` into the record before the usual checks.

#### SDD-1.12 The two sets of names
<!-- id: SDD-1.12 | implements: SRS-ST-19, SRS-ST-20 | code: lib/raspy_spec/specnames.py#vocabulary, lib/raspy_spec/specnames.py#kind, lib/raspy_spec/specnames.py#to_new, lib/raspy_spec/specnames.py#rewrite_ids, lib/raspy_spec/specnames.py#PLACES, lib/raspy_spec/specnames.py#RECORD_FIELDS, lib/raspy_spec/spectree.py#revision_paths, lib/raspy_spec/spectree.py#tree_vocabulary, lib/raspy_spec/spectree.py#record_fields, lib/raspy_spec/spectree.py#repo_fields | tests: tests/test_spec_names.py, tests/test_spec_tree.py -->

- `specnames` is the one module that spells the names of the two documents.
- `PREFIX`, `DESIGN_LINK`, `TOP_LINK`, `PLACES` and `RECORD_FIELDS` hold each name for the constants `OLD` and `NEW`.
- `vocabulary` takes the paths of a tree and gives `NEW` when a path is an SRS file or lies in an SRS folder outside `NOT_THE_TREE` (templates, vendored code, installed packages).
- `kind` gives the level of an identifier: with a vocabulary, its prefix decides; with none, the shape rule decides, so a cite in an old commit has one meaning.
- `to_new` and `rewrite_ids` change identifiers to the new names in one pass.
- `tree_vocabulary` in the compiler reads the paths of the compiled revision with `revision_paths` (`git ls-tree` for a ref, `git ls-files` for a checkout) and sets the default places of the layout.
- `record_fields` and `repo_fields` give the fields of a record from its schema; `load_config` always gives the settings in one internal form, so that each reader has one set of keys.
- `projectrecord` writes schema `@2` for a tree with the new names and keeps the schema of a record that exists.

## 2. Specification standard

The checks of area SP are functions of the same module, `lib/raspy_spec/spectree.py`. They use the items and the line spans that the compiler already has. The items of this chapter have no status field: the compiler gives the status, and a known gap cites its task.

#### SDD-2.1 The form rules of an item

<!-- id: SDD-2.1 | implements: SP-07, SP-08, SP-09, SP-10, SP-11, SP-12, SP-13, SP-14 | code: lib/raspy_spec/spectree.py#form_faults, lib/raspy_spec/spectree.py#RULES, lib/raspy_spec/spectree.py#differs | tests: tests/test_spec_tree.py -->

- `form_faults` returns a list of pairs for one SRS item: the rule and the reason.
- It examines the requirement sentence with the code spans removed: the count of the word in capitals, a second sentence, a first word that is no EARS pattern, the count of words.
- It then reads the lines of the item: each top-level bullet is a part, a part with an unknown name is a break, text that is no part is a break, and the word in capitals in a part is a break.
- It counts code names that the config does not list in `interface_names`, checks the form of the identifier, and looks for a `status` field and for a `gap` that is not `#N`.
- `load_repo` stores the list in the item; the page has one list for each rule, and the JSON tree has the field `form`.
- A `gap:` field is a declared gap: `differs` reports it when each named test passes.

#### SDD-2.2 The check of the items that a change touches

<!-- id: SDD-2.2 | implements: SP-17 | code: lib/raspy_spec/spectree.py#form_command, lib/raspy_spec/spectree.py#touched_lines | tests: tests/test_spec_tree.py -->

- `raspy-spec form` prints one line for each break: the file, the line, the identifier, the rule and the reason, and exits with 1 when it prints a line.
- With `--base`, `touched_lines` reads `git diff -U0` against that revision, and the command examines only an item whose lines overlap a changed range.
- The commit hook does not call this command yet; task 33 adds that.

#### SDD-2.3 The system requirements and the owner of a section

<!-- id: SDD-2.3 | implements: SP-02, SP-03, SP-04 | code: lib/raspy_spec/spectree.py#parse_sdd_rows, lib/raspy_spec/spectree.py#join, lib/raspy_spec/spectree.py#is_upward, lib/raspy_spec/spectree.py#build | tests: tests/test_spec_tree.py -->

- A requirement line of an SRS whose trace comment has an identifier that starts with `SYS-` is a system requirement, not an SRS item; `build` makes the top of the tree from these when the config names no top document.
- A comment in the three lines below a section heading gives the owner of the section in the field `sys:`, and the trace comment of an SRS item can name more owners.
- When a project has an owner in a section or a system requirement in an SRS, `join` works upward: a section with no owner, with two owners or with an unknown owner is a fault, and a requirement of a separate system document needs no `sdd:` field.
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

## 3. The project record and the settings

The compiler reads the settings of a project from a record, from a config file or from arguments. The tool changes no specification file: a person or an agent edits the files, and `check` finds the faults.

#### SDD-3.5 The project record
<!-- id: SDD-3.5 | implements: PJ-01, PJ-02 | code: lib/raspy_spec/spectree.py#projects_dir, lib/raspy_spec/spectree.py#output_paths | tests: tests/test_spec_tree.py -->

- `spectree.projects_dir` is the projects folder of the platform.
- `find_config` takes `<name>.json` from it and reads no registry line.
- A record has the fields of the tree config and two more: `control`, and `page`, a folder for the compiled page.
- With no `page` field the page is in the Git folder of the repository (SDD-1.7).
- A repository of a record can also hold `remote`, `git` and `work`: the Git settings, the work settings and the check command.
- The compiler accepts these fields and does not read them, and the record can also hold the list `parts`.
- A record and a repository of a record can also hold the object `reasons`; `TOP_FIELDS` and `REPO_FIELDS` accept it, and no function reads it.

#### SDD-3.10 The side folder of a ghost project
<!-- id: SDD-3.10 | implements: PJ-10 | code: lib/raspy_spec/spectree.py#load_repo | tests: tests/test_spec_tree.py -->

- A repository of a record can hold `spec_root`.
- `load_config` makes it an absolute path and refuses a path that is no folder or that is not the top folder of its Git repository.
- `load_repo` keeps two folders: `root`, the checkout or the worktree of the compiler, where `resolve_paths` looks for the code paths and the test paths, and `spec_root`, which is the side folder or else `root`; each parser, the capability catalogue, the top document and `touched_lines` read `spec_root`.

#### SDD-3.13 The settings as arguments
<!-- id: SDD-3.13 | implements: SRS-PJ-09 | code: lib/raspy_spec/spectree.py#arguments_config, lib/raspy_spec/spectree.py#settings_arguments, lib/raspy_spec/spectree.py#load_config | tests: none -->

- `spectree.settings_arguments` adds the options `--layout`, `--srs`, `--sdd`, `--tdd` and `--spec-root` to `compile`, `check`, `form` and `test`.
- `arguments_config` makes one repository config from the arguments, with the folder of the command (or `--root`) as the checkout.
- It validates the config with `load_config` and its argument `data`, so that no file is read.
- A project name or `--config` together with `--layout` is refused.
- With `--tdd`, the arguments have the old meaning: `--sdd` is the requirements.
- Without it, `--srs` is the requirements and `--sdd` is the design; `--srs` together with `--tdd` is refused.

