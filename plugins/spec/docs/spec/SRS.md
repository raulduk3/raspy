# Software Requirements Specification

This is a requirements specification. It holds no design and no decision.

## Document control

| Field               | Value |
| ------------------- | ----- |
| Product             | spec, a plugin of raspy |
| Scope               | The specification tool `raspy-spec`: the tree, the standard of the documents, and the settings of a project. The chapter SY holds the system requirements. Each other section holds the requirements of one area and names one system requirement as its owner. |
| Authority           | This document decides what the tool does in its areas. Where code and this document disagree, one is wrong; say which. |
| Companion documents | [SDD.md](SDD.md) states how each requirement is met. |
| Change control      | A change edits the exact lines. Git records the change. |

## Normative language

- `MUST` states a requirement.
- `MUST NOT` states a prohibition.
- Only the capitals make a requirement.

## Conventions

- Each requirement is one sentence on a `**XX-nn.**` line.
- A trace comment follows it: `<!-- id: SRS-XX-nn | sdd: SDD-x.y -->`.
- An identifier does not change after an item cites it. A number that is absent belonged to a removed item, and no new item uses it.

## SY. System requirements

The tool keeps the specification of a project in one chain, from its system requirements to its tests. Each requirement of this chapter says one thing that the tool is for. Each section below names one of them as its owner.

**TL-01.** The tool MUST show the design, the code and the tests that prove each requirement of a project.
<!-- id: SYS-TL-01 -->

**TL-02.** The tool MUST work on a repository with no setup outside that repository.
<!-- id: SYS-TL-02 -->

## ST. Specification tree
<!-- section: SRS-ST | sys: SYS-TL-01 -->

A specification tree joins the levels of a project's specification, from the top to the unit tests. The words: a *project* is one tree, of one repository or of a group of repositories with one top document. The *config* tells the compiler where each level is and how the tests run. A *layout* is how a repository keeps its SRS and SDD. A *computed status* comes from the files that exist and the kept test results; a *declared status* is written by hand in a trace comment. A *fault* is a break of the structure; a *measure* is a count that fails nothing.

**ST-01.** A specification tree MUST have these levels in order: an optional top document, the SRS, the SDD, and the paths that SDD items name.
<!-- id: SRS-ST-01 | sdd: SDD-1.6 -->

- Behavior: a tree with no top document starts at the sections of the SRS. A tree with a top document starts at its requirements.
- Behavior: the paths are the code paths and the test paths.
- Observable: the page and the JSON output show each level below the level that names it.
- Verified by: a test that compiles one fixture with a top document and one with none.

**ST-02.** The compiler MUST read each of these layouts of the SRS and the SDD of a repository: `single`, `domains` and `sections`.
<!-- id: SRS-ST-02 | sdd: SDD-1.2 -->

- Behavior: the config names the layout and the folder of each repository. An item is found by its identifier line and its trace comment, in the form that the layout defines. `single` is one file for the SRS and one file for the SDD; `domains` is one folder for each domain; `sections` is one file for each section.
- On failure: a file of the specification folder that holds no item and no section heading is listed as a fault.
- Verified by: one fixture for each layout.

**ST-03.** The compiler MUST connect each SRS item to each SDD item that names it, and each SDD item to its code and test paths.
<!-- id: SRS-ST-03 | sdd: SDD-1.3 -->

- Behavior: a link is read from the two sides (`sdd:` of the SRS item, `implements:` of the SDD item). A path can carry a symbol (`path#Symbol`); the compiler looks for the symbol in the file.
- On failure: these are faults: a link to an identifier that does not exist; an identifier that occurs two times; a trace comment whose identifier is not the identifier of its line.
- Observable: a named path that does not exist, and a symbol that is not in its file, are shown at the item.
- Observable: a link that only one side states is listed as a measure. A link to a table row of the specification that has an identifier, for example an acceptance row, is shown at the item as text; a table row is no level of the tree.
- Verified by: fixtures with one fault of each kind, one link of one side and one table row.

**ST-04.** Where a config names a top document, the compiler MUST connect each requirement of that document to the SRS items that the requirement names.
<!-- id: SRS-ST-04 | sdd: SDD-1.5 -->

- Behavior: the trace comment of a requirement names one item, a pattern of identifiers, one domain, one section, or one area of a capability catalogue. Each domain folder and each section of each repository has exactly one owner requirement.
- Behavior: a capability catalogue is one JSON file beside the specification of a repository. It puts SRS items into areas. A requirement that defines a domain can own areas with the field `areas:`; each area has one owner at most.
- On failure: these are faults: a name that matches no item; a domain or a section with two owners. A domain or a section with no owner, and a requirement that names no item, are listed as gaps. A requirement that names `outside` has no item by design and is no gap.
- Verified by: a fixture with each case.

**ST-05.** The compiler MUST give each SDD item exactly one computed status, and each SRS item the worst status of its SDD items.
<!-- id: SRS-ST-05 | sdd: SDD-1.4 -->

- Behavior: the values, worst first: `failing` (a named test fails), `no SDD` (no SDD item names the SRS item), `no code` (the SDD item names no path that exists), `no test` (code exists; no test path with a test case is named), `test not run` (a test is named; no valid result is kept for it), `proved` (each named test has a result and passes).
- Behavior: a named test path is a support file when a valid result holds no case of it and its file name is no test name. A named folder is a support folder when a valid result holds no case below it and no file in it has a test name. A support path is no test: it does not hold an item at `test not run`.
- Behavior: an item owns each support path that it names. A named support path is no gap. An item that names only support paths as its tests has the status `no test`.
- Observable: the page shows the status at each item and the count of each status for each repository. The page lists each named support path as a measure.
- Verified by: a fixture with one item of each status, a fixture with a support file, and a fixture with a support folder.

**ST-06.** The compiler MUST NOT write to a file that a repository tracks.
<!-- id: SRS-ST-06 | sdd: SDD-1.7 -->

- Behavior: the compiler writes only the page and the JSON tree in the folder of ST-11, and the files of its own state folder and its own worktree. It writes no status into a document.
- Verified by: a test that compares each tracked file of the fixture before and after a compile.

**ST-07.** Where a trace comment holds a declared status, the page MUST show it beside the computed status and list each item where the two disagree.
<!-- id: SRS-ST-07 | sdd: SDD-1.4 -->

- Behavior: the two disagree when the declared status is `implemented` and the computed status is not `proved`, or when the declared status names a gap (`pending`, `deviation`, `unverified`) and the computed status is `proved`.
- Observable: one list, "Declared and computed status differ", with the item, the two values, and the task or issue that the marker cites.
- Verified by: a fixture with each case.

**ST-08.** When an operator compiles a tree, the compiler MUST use only kept test results and run no test.
<!-- id: SRS-ST-08 | sdd: SDD-1.8 -->

- Behavior: `raspy-spec test` runs the test command of each repository and keeps the result with the revision that it ran on. The result is a JUnit report in the state folder of the tool, with the revision and the count of uncommitted paths. One test run at a time for each repository.
- Behavior: each test case of the report, or a suite above it, names its test file. A case with no file counts for no item.
- Behavior: where a pipeline ran the tests already, the test command takes the JUnit file of that run, keeps it as the result of the present revision and runs no test.
- Limits: a compile from kept results takes less than 30 seconds for a tree of 1,000 SRS items.
- Verified by: a test with a fixture repository and a small test command, and a test with a JUnit file.

**ST-09.** The compiler MUST use a kept test result only when it is valid for the compiled revision.
<!-- id: SRS-ST-09 | sdd: SDD-1.8 -->

- Behavior: a result is valid when its revision is the compiled revision, or when no file outside the specification folders differs between the two revisions. If not, each named test has the status `test not run`.
- Observable: the head of the page shows the compiled revision, the revision of the test result, and if the result is valid.
- Verified by: a fixture with a result for the same revision, for a revision that differs only in the specification, and for a revision that differs in code.

**ST-10.** The compiler MUST compile one exact revision of each repository.
<!-- id: SRS-ST-10 | sdd: SDD-1.9 -->

- Behavior: the config gives the source of each repository. For the source `checkout`, the compiler reads the primary checkout as it is, and the head of the page shows the count of its uncommitted paths. For a ref of a remote, the compiler keeps one detached worktree of its own inside the repository, fetches the ref and moves only that worktree.
- Verified by: a test with a fixture repository that has a second branch and a dirty checkout.

**ST-11.** When an operator compiles a project, the compiler MUST write one page and one data file into the Git folder of the repository.
<!-- id: SRS-ST-11 | sdd: SDD-1.7 -->

- Behavior: the page is HTML and the data file is JSON. Their folder is the folder of the tool inside the Git folder of the repository, where no commit and no tool of the repository reads. Each worktree of the repository shares that folder. For a project with more than one repository, the repository is the one that holds the system requirements.
- Behavior: the config can name a different folder, for example for a job of a pipeline. A folder in a working tree gets its own ignore file from the compiler, so that no commit holds the page.
- Observable: the command prints the path of the page. For a folder in a working tree it prints one line of caution: a formatter or a check of the repository can read that folder.
- Behavior: the page is one file with one embedded style sheet, no script and no external file. The parts of the page, in this order: the contents; the summary (for each repository its source, its revision, its uncommitted paths and its test result, then the counts); the faults; the gaps; the status differences; the top document, where the project has one; the specification of each repository; the measures; the files that no SDD item names.
- Behavior: the specification part holds the full text: each section with its own text, each SRS item with its full text, and below it each SDD item that implements it, with its full text, its code paths and its test results. A section with no item shows its text. Each item shows its identifier, its status, its file and its line.
- Behavior: the same revisions, config and kept results give the same page, byte for byte. The page holds no clock time.
- Verified by: a test that compiles one fixture two times and compares the files, and a test of each place of the page.

**ST-12.** When a tree has a fault, the check command MUST exit with a failure.
<!-- id: SRS-ST-12 | sdd: SDD-1.10 -->

- Behavior: the check command is `raspy-spec check`.
- Observable: each fault is one line: `file:line: problem`.
- Verified by: a fixture with a fault.

**ST-13.** The compiler MUST measure the form of each SRS item.
<!-- id: SRS-ST-13 | sdd: SDD-1.3 -->

- Behavior: the measures of an item: its requirement sentence has "must" or "must not" (in any case of letters); the count of code names; the count of words; the count of each word that the config lists for the repository.
- Observable: the page lists the items of each measure, worst first, and the totals for each repository.
- Verified by: a fixture with items that break each measure.

**ST-14.** The page MUST list each tracked code file and each tracked test file that no SDD item names.
<!-- id: SRS-ST-14 | sdd: SDD-1.4 -->

- Behavior: the config gives the file endings that are code and the folders that are not counted. A folder that an SDD item names owns each file in it.
- Verified by: a fixture with one owned file, one owned folder and one file with no owner.

**ST-15.** The tool MUST refuse a command that gives more than one source of the settings.
<!-- id: SRS-ST-15 | sdd: SDD-1.1 -->

- Behavior: the sources are the arguments, a config file and a project name. With none of them, the command finds the specification (ST-26).
- On failure: a config with an unknown field, a missing field or a path that does not exist stops the command with one line for each problem.
- Verified by: a test with two sources, and tests for each kind of config problem.

**ST-16.** The tool MUST use only the Python standard library and Git.
<!-- id: SRS-ST-16 | sdd: SDD-1.10 -->

- Verified by: a test that runs the command with an isolated Python environment and reads its imports.

**ST-17.** Where an operator asks for the proof gate, the check MUST fail when an SRS item is not proved and names no gap.
<!-- id: SRS-ST-17 | sdd: SDD-1.10 -->

- Behavior: the plain check fails only on a fault of the tree (ST-12). The proof gate is the option of a pipeline that must show a tree with each item proved. An item with a gap that names its task does not stop the gate.
- Observable: one line for each item that stops the gate, with its file, its line and its status, and the count.
- Verified by: a fixture with an item that fails, and a fixture with one proved item and one gap.

**ST-18.** When an operator exports the tool, the copy MUST NOT hold the name raspy.
<!-- id: SRS-ST-18 | sdd: SDD-1.11 -->

- Behavior: the copy is for a repository that owns its tool, so that its pipeline needs no plugin. It is one command file, the module files and a manifest with the hash of each file. The command, the module, the schema, the variables and the folders get one neutral name. The copy has no export command.
- On failure: the export writes nothing when a file of the copy would hold that name.
- Verified by: a test that exports a copy, looks for the name, and compiles a fixture with the copy.

**ST-19.** The compiler MUST read a tree with the old names and a tree with the new names, and give the same tree for both.
<!-- id: SRS-ST-19 | sdd: SDD-1.12 -->

- Behavior: with the new names, the SRS holds the requirements. With the old names, the requirements and the design have the names that they had before 2026-11-24.
- Behavior: a tree with an SRS file or an SRS folder uses the new names. Each other tree uses the old names. An SRS file in a template, in vendored code or in an installed package does not count.
- Behavior: the names of the tree give the files of each layout, the prefix of each identifier, and the field of the link to the design.
- Observable: the page and the messages use the new names for each tree. An identifier shows as its file writes it.
- Verified by: for each layout and for a top document, a tree with the new names and the same tree with the old names give the same tree.

**ST-20.** A config MUST name the place of the requirements and the place of the design with the fields of its schema.
<!-- id: SRS-ST-20 | sdd: SDD-1.12 -->

- Behavior: schema `spec-tree@2` has the fields `srs` (the requirements) and `sdd` (the design). Schema `spec-tree@1` has the fields `sdd` (the requirements) and `tdd` (the design). Each schema can have the prefix `raspy.` with the same meaning.
- Behavior: a config of each schema gives the same settings.
- Verified by: a test of the two schemas.

**ST-23.** The compiler MUST NOT change the checkout or a worktree of the user.
<!-- id: SRS-ST-23 | sdd: SDD-1.9 -->

- Behavior: the compiler makes no commit, no branch and no push in any repository.
- Verified by: a test with a fixture repository that has a second branch and a dirty checkout.

**ST-24.** The check command MUST NOT fail because of a measure or a gap.
<!-- id: SRS-ST-24 | sdd: SDD-1.10 -->

- Verified by: fixtures with a gap only, and with a measure only.

**ST-25.** The compiler MUST NOT refuse a tree because of the form of an item.
<!-- id: SRS-ST-25 | sdd: SDD-1.3 -->

- Verified by: a fixture with items that break each measure.

**ST-26.** When a command has no settings, the tool MUST find the specification of the folder where the command runs.
<!-- id: SRS-ST-26 | sdd: SDD-1.14 -->

- Behavior: the tool looks in the folder of the command, then in each folder above it, up to the top of the repository. The first folder with a specification is the one that it uses.
- Behavior: in each folder, the config file of the repository comes first. With no config file, the two documents at the default places of the layout `single` are the specification, with the new or the old names.
- Behavior: this holds for the commands `check`, `form`, `compile` and `test`.
- Verified by: tests with a config file, with the two documents, with the old names, and from a folder below the top.

**ST-27.** If a folder has no specification, then the tool MUST print one line and exit with the code 4.
<!-- id: SRS-ST-27 | sdd: SDD-1.14 -->

- Observable: the line says that the folder has no specification, and gives the command that makes one from the templates.
- Behavior: no other result has the code 4, so that an agent can know this case from a fault.
- Verified by: a test of each command in an empty repository, and a test that runs the command of the line and then the check.

**ST-28.** If the settings name no test command, then the test command MUST say so and exit with a failure.
<!-- id: SRS-ST-28 | sdd: SDD-1.8 -->

- Observable: one line that says that no test ran, and where to give the test command.
- Verified by: a test with the two documents only, and a test with arguments only.

## SP. Specification standard
<!-- section: SRS-SP | sys: SYS-TL-01 -->

One form for the specification of each project. The form check measures it, the templates start with it, and the review skill reads for the rules that no command can check.

**SP-01.** The templates MUST give a project the levels of its specification: the system requirements, the SRS and the SDD.
<!-- id: SRS-SP-01 | sdd: SDD-2.5 -->

- Behavior: the system requirements say what the whole system is and does. The SRS says what the software of one repository does. The SDD says how that software is built. The code and its tests are the proof.
- Verified by: a test that makes a specification from the templates and finds no fault and no break of the item form.

**SP-02.** Where a project has more than one repository, the tool MUST read its system requirements from one document.
<!-- id: SRS-SP-02 | sdd: SDD-2.3 -->

- Behavior: the document can also define the domains, the features and the rules that more than one repository carries.
- Verified by: a fixture with two repositories and one system document.

**SP-03.** Where a config names no top document, the tool MUST read the system requirements from the first chapter of the SRS.
<!-- id: SRS-SP-03 | sdd: SDD-2.3 -->

- Behavior: the chapter holds only `SYS-` items. It has no domains, no features and no catalogue.
- Verified by: a fixture with one repository and a first chapter of `SYS-` items.

**SP-04.** Each section of an SRS MUST name exactly one system requirement as its owner.
<!-- id: SRS-SP-04 | sdd: SDD-2.3 -->

- Behavior: the comment below the section heading has the field `sys:`. One SRS item can name more system requirements in its own trace comment.
- On failure: a section with no owner, and a name of no system requirement, are faults of the tree.
- Verified by: fixtures with an owner, with no owner and with an unknown owner.

**SP-05.** The template of the SRS MUST say that the document holds no design and no decision.
<!-- id: SRS-SP-05 | sdd: SDD-2.5 -->

- Behavior: an SRS holds no design, no decision, no status and no history. Design goes to the SDD. The reason of a change goes to the commit message.
- Verified by: a test that reads the sentence in a new specification.

**SP-06.** The page MUST list each SDD item that implements no SRS item.
<!-- id: SRS-SP-06 | sdd: SDD-1.7 -->

- Behavior: a design adds no behavior. When the design needs a new behavior, the SRS changes first.
- Verified by: a fixture with one SDD item that implements nothing.

**SP-07.** Each requirement MUST be one sentence in one EARS pattern, with `MUST` or `MUST NOT` one time.
<!-- id: SRS-SP-07 | sdd: SDD-2.1 -->

- Behavior: the patterns are: always (the system `MUST`); event (When); state (While); unwanted condition (If, then); option (Where).
- Verified by: a fixture with a sentence of each pattern and with each fault.

**SP-08.** A requirement sentence MUST have 25 words or less.
<!-- id: SRS-SP-08 | sdd: SDD-2.1 -->

- Behavior: a longer rule is cut into more requirements, or its conditions move to the parts of the item.
- Verified by: a fixture with a sentence of 25 words and one of 26 words.

**SP-09.** A specification file MUST NOT hold `MUST` or `MUST NOT` outside a requirement sentence.
<!-- id: SRS-SP-09 | sdd: SDD-2.1, SDD-2.4 -->

- Behavior: only the capitals make a requirement. Text in lower case is description. A word inside code marks is a name and is not counted.
- Verified by: a fixture with the word in a part of an item.

**SP-10.** An SRS item MUST use only these parts below its sentence: Actor, Behavior, Observable, On failure, Verified by, Limits.
<!-- id: SRS-SP-10 | sdd: SDD-2.1 -->

- Behavior: each part is optional, except Verified by.
- Verified by: a fixture with an unknown part, with text outside a part and with no Verified by.

**SP-11.** An SRS item MUST NOT name a part of the implementation.
<!-- id: SRS-SP-11 | sdd: SDD-2.1 -->

- Behavior: a file, a function, a table, a migration and a page are parts of the implementation. A name that a user or a second system uses is allowed; the config can list these names.
- Verified by: a fixture with a code name and with a listed interface name.

**SP-12.** An identifier MUST name its level, its area and a number.
<!-- id: SRS-SP-12 | sdd: SDD-2.1 -->

- Behavior: `SYS-ID-01`, `SRS-CX-02`, `SDD-2.3.2`. An identifier holds no number of a decision, a prompt or a task.
- Verified by: a fixture with an identifier of each form.

**SP-13.** A specification file MUST NOT hold a status.
<!-- id: SRS-SP-13 | sdd: SDD-2.1, SDD-2.4 -->

- Behavior: the compiler gives the status. A trace comment holds the identifier and the links only.
- Verified by: a fixture with a status in a trace comment.

**SP-14.** Where an item has a known gap, its trace comment MUST cite the task or the issue that carries the work.
<!-- id: SRS-SP-14 | sdd: SDD-2.1, SDD-2.4 -->

- Behavior: the field is `gap: #N`. The page lists a gap whose named tests all pass.
- Verified by: a fixture with a gap over a failing test and over a passing test.

**SP-17.** Where an operator gives a base revision, the form check MUST examine only the items that differ from that revision.
<!-- id: SRS-SP-17 | sdd: SDD-2.2 -->

- Observable: each break is one line with the file, the line, the identifier, the rule and the reason. With a break, the command exits with a failure.
- Verified by: a fixture where a change touches one of two items that break a rule.

**SP-19.** The review skill MUST report a decision record or an amendment ledger that a branch adds.
<!-- id: SRS-SP-19 | sdd: SDD-2.6 -->

- Behavior: a change of a requirement edits the exact sentence, and Git records the change and its reason.
- Behavior: the skill reports also a change of code with no change of its item, a gap whose issue is closed, and a text that names a person or a session.
- Verified by: a test that reads the text of the skill.

**SP-23.** Each link between an SRS item and an SDD item MUST be in the trace comments of the two items.
<!-- id: SRS-SP-23 | sdd: SDD-2.4 -->

- Behavior: the SDD item names each SRS item that it implements, and that SRS item names the SDD item.
- On failure: a link that only one item states is a break of the two items in the form check.
- Verified by: a fixture with a link that only the SDD item states and a link that only the SRS item states.

**SP-24.** Each SDD item MUST name the code that implements it and the tests that prove it.
<!-- id: SRS-SP-24 | sdd: SDD-2.4 -->

- Behavior: the trace comment of the item has the two fields. An item with no code or no test cites the task that carries the work, as SP-14 says.
- On failure: an item with an empty field and no gap is a break in the form check.
- Verified by: fixtures with the two fields, with no test and no gap, and with a gap.

**SP-25.** A line of an SDD item MUST have 60 words or less.
<!-- id: SRS-SP-25 | sdd: SDD-2.4 -->

- Behavior: the rule applies to each line of text below the trace comment. A table row and a line of a code block have no limit.
- Behavior: the item gives its facts as lists and tables, with one sentence on one line.
- Verified by: a fixture with a line of 61 words, a long table row and a long line in a code block.

## PJ. Settings of a project
<!-- section: SRS-PJ | sys: SYS-TL-02 -->

A repository with the two documents at their default places needs no settings. The items of this area are for each other case.

**PJ-02.** Where a record names a config file of the repository, the tool MUST take the specification settings from that file.
<!-- id: SRS-PJ-02 | sdd: SDD-3.5 -->

- Behavior: the tool reads the file at the revision that the compiler reads. Its values take the place of the values of the record.
- Verified by: a test with a record that names the config of the repository.

**PJ-06.** The tool MUST hide each file that it writes in a checkout with no change of a tracked file.
<!-- id: SRS-PJ-06 | sdd: SDD-1.7, SDD-1.9 -->

- Behavior: the local exclude file of the repository hides the worktree of the compiler. An own ignore file hides a page folder in a working tree (ST-11). The default page folder is inside the Git folder and needs neither.
- Verified by: a test that shows a clean status after a compile of a ref, and one after a compile into a folder of the checkout.

**PJ-09.** The commands MUST accept the settings of a repository as arguments.
<!-- id: SRS-PJ-09 | sdd: SDD-3.13 -->

- Behavior: with a layout in the arguments, the tool reads no config file and no record.
- On failure: a layout together with a project name or a config file, and a place with no layout, stop the command with one line.
- Verified by: tests that run the command with arguments only.

**PJ-10.** Where a config names a side folder, the tool MUST read the specification in that folder only.
<!-- id: SRS-PJ-10 | sdd: SDD-3.10 -->

- Behavior: this is for a repository that cannot hold a specification. The SRS and the SDD are in the side folder. The code paths and the test paths of the SDD items are in the checkout.
- On failure: a side folder that does not exist, or that is a folder below the top of a Git repository, stops the command with one line.
- Verified by: a test that compiles a tree from a side folder and a checkout.

**PJ-22.** Where an operator gives a project name, the tool MUST read the record of that name in the projects folder.
<!-- id: SRS-PJ-22 | sdd: SDD-3.5 -->

- Behavior: a record is a config file outside the repository. A person or a second tool writes it; this tool writes no record and needs none.
- Behavior: a record can hold settings of other tools. The compiler accepts the known ones and does not read them.
- On failure: a name with no record stops the command with one line.
- Verified by: a test with a record, a test with a name that has no record, and a test with settings of other tools.
