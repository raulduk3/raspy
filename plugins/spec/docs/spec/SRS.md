# Software Requirements Specification

What the specification tool must do, stated as requirements a reader can verify.

## Document control

| Field               | Value |
| ------------------- | ----- |
| Product             | spec, a plugin of raspy |
| Scope               | The specification tool: the tree, the standard of the documents, the config of a project and the write commands. The chapter SY holds the system requirements. Each other section holds the requirements of one area and names one system requirement as its owner. |
| Authority           | This document decides what the tool does in its areas. Where code and this document disagree, one is wrong; say which. |
| Companion documents | [SDD.md](SDD.md) states how each requirement is met; `sdd: none` marks an item with no SDD item. |
| Change control      | A change edits the exact lines. Git records the change. |

## Normative language

- "must" states a requirement.
- "must not" states a prohibition.

## Conventions

- Each requirement is one sentence on a `**XX-nn.**` line.
- A trace comment follows it: `<!-- id: SRS-XX-nn | sdd: SDD-x.y or none -->`.
- The items keep the identifiers that they had before the tool became a plugin. A number that is absent is an item of the machine that installs the tool.
- In an item, "the platform" is the tool together with the machine that installs it.

## SY. System requirements

The tool keeps the specification of a project in one chain, from its system requirements to its tests. Each requirement of this chapter says one thing that the tool is for. Each section below names one of them as its owner.

**TL-01.** The tool MUST show the design, the code and the tests that prove each requirement of a project.
<!-- id: SYS-TL-01 -->

**TL-02.** The tool MUST read each setting of a project from one config that the project names.
<!-- id: SYS-TL-02 -->

## ST. Specification tree
<!-- section: SRS-ST | sys: SYS-TL-01 -->

A specification tree joins the levels of a project's specification, from the top to the unit tests. The words: a *project* is one tree, of one repository or of a group of repositories with one top document. The *config* is the one file of a project that tells the compiler where each level is and how the tests run. A *layout* is how a repository keeps its SDD and TDD. A *computed status* comes from the files that exist and the kept test results; a *declared status* is written by hand in a trace comment. A *fault* is a break of the structure; a *measure* is a count that fails nothing.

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
- On failure: these are faults: a name that matches no item; a domain or a section with two owners. A domain or a section with no owner, and a requirement that names `none`, are listed as gaps.
- Verified by: a fixture with each case.

**ST-05.** The compiler MUST give each SDD item exactly one computed status, and each SRS item the worst status of its SDD items.
<!-- id: SRS-ST-05 | sdd: SDD-1.4 -->

- Behavior: the values, worst first: `failing` (a named test fails), `no TDD` (no SDD item names the SRS item), `no code` (the SDD item names no path that exists), `no test` (code exists; no test path with a test case is named), `test not run` (a test is named; no valid result is kept for it), `proved` (each named test has a result and passes).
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

- Behavior: `raspy-spec test` runs the test command of each repository and keeps the result with the revision that it ran on. The result is a JUnit report in the state folder of the platform, with the revision and the count of uncommitted paths. One test run at a time for each repository.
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

**ST-11.** When an operator compiles a project, the compiler MUST write one page and one data file into the Git folder of the project's repository.
<!-- id: SRS-ST-11 | sdd: SDD-1.7 -->

- Behavior: the page is `tree.html` and the data file is `tree.data.json`. Their folder is the folder of the platform inside the Git folder of the repository, where no commit and no tool of the repository reads. Each worktree of the repository shares that folder. For a project with more than one repository, the repository is the one that holds the system requirements.
- Behavior: the record can name a different folder in the field `page`, for example for a job of a pipeline. A folder in a working tree gets its own ignore file from the compiler, so that no commit holds the page and no file of the repository names the platform.
- Observable: the command prints the path of the page. For a folder in a working tree it prints one line of caution: a formatter or a check of the repository can read that folder.
- Behavior: the page is one file with one embedded style sheet, no script and no external file. The parts of the page, in this order: the contents; the summary (for each repository its source, its revision, its uncommitted paths and its test result, then the counts); the faults; the gaps; the status differences; the top document, where the project has one; the specification of each repository; the measures; the files that no SDD item names.
- Behavior: the specification part holds the full text: each section with its own text, each SRS item with its full text, and below it each SDD item that implements it, with its full text, its code paths and its test results. A section with no item shows its text. Each item shows its identifier, its status, its file and its line.
- Behavior: the same revisions, config and kept results give the same page, byte for byte. The page holds no clock time.
- Verified by: a test that compiles one fixture two times and compares the files, and a test of each place of the page.

**ST-12.** When a tree has a fault, the check command MUST exit with a failure.
<!-- id: SRS-ST-12 | sdd: SDD-1.10 -->

- Behavior: the check command is `raspy-spec check <project>`.
- Observable: each fault is one line: `file:line: problem`.
- Verified by: a fixture with a fault.

**ST-13.** The compiler MUST measure the form of each SRS item.
<!-- id: SRS-ST-13 | sdd: SDD-1.3 -->

- Behavior: the measures of an item: its requirement sentence has "must" or "must not" (in any case of letters); the count of code names; the count of words; the count of each word that the record of the project lists for the repository.
- Observable: the page lists the items of each measure, worst first, and the totals for each repository.
- Verified by: a fixture with items that break each measure.

**ST-14.** The page MUST list each tracked code file and each tracked test file that no SDD item names.
<!-- id: SRS-ST-14 | sdd: SDD-1.4 -->

- Behavior: the config gives the file endings that are code and the folders that are not counted. A folder that a SDD item names owns each file in it.
- Verified by: a fixture with one owned file, one owned folder and one file with no owner.

**ST-15.** The compiler MUST read each setting of a project from the one project record of that project.
<!-- id: SRS-ST-15 | sdd: SDD-1.1 -->

- Behavior: the record is one file with the name of the project, in the projects folder of the platform, outside each repository (PJ-01). `raspy-spec` accepts the project name, or the path of a record with `--config`. A command with no name uses the record whose repository holds the folder of the command.
- On failure: a record with an unknown field, a missing field or a path that does not exist stops the compile with one line for each problem.
- Verified by: tests for each kind of record problem.

**ST-16.** The platform MUST hold the only copy of the compiler.
<!-- id: SRS-ST-16 | sdd: SDD-1.10 -->

- Behavior: `raspy-spec` is a command of the platform release. It uses the Python standard library only. A repository of a project holds its specification and its top document; it holds no file of the compiler and no config (PJ-02).
- Verified by: the release check lists `raspy-spec`; a test runs it with an isolated Python environment.

**ST-17.** Where an operator asks for the proof gate, the check MUST fail when an SRS item is not proved and names no gap.
<!-- id: SRS-ST-17 | sdd: SDD-1.10 -->

- Behavior: the plain check fails only on a fault of the tree (ST-12). The proof gate is the option of a pipeline that must show a tree with each item proved. An item with a gap that names its task does not stop the gate.
- Observable: one line for each item that stops the gate, with its file, its line and its status, and the count.
- Verified by: a fixture with an item that fails, and a fixture with one proved item and one gap.

**ST-18.** When an operator exports the tool, the copy MUST NOT hold a name of the platform.
<!-- id: SRS-ST-18 | sdd: SDD-1.11 -->

- Behavior: the copy is for a repository that owns its tool, so that its pipeline needs no platform. It is one command file, the module files and a manifest with the hash of each file. The command, the module, the schema, the variables and the folders get one neutral name. The copy has no export command.
- On failure: the export writes nothing when a file of the copy would hold a name of the platform.
- Verified by: a test that exports a copy, looks for each name, and compiles a fixture with the copy.

**ST-19.** The compiler MUST read a tree with the old names and a tree with the new names, and give the same tree for both.
<!-- id: SRS-ST-19 | sdd: SDD-1.12 -->

- Behavior: with the new names, the SRS holds the requirements. With the old names, the requirements and the design have the names that they had before 2026-11-24.
- Behavior: a tree with an SRS file or an SRS folder uses the new names. Each other tree uses the old names. An SRS file in a template, in vendored code or in an installed package does not count.
- Behavior: the names of the tree give the files of each layout, the prefix of each identifier, and the field of the link to the design.
- Observable: the page and the messages use the new names for each tree. An identifier shows as its file writes it.
- Verified by: for each layout and for a top document, a tree with the new names and the same tree with the old names give the same tree.

**ST-20.** A project record MUST name the place of the requirements and the place of the design with the fields of its schema.
<!-- id: SRS-ST-20 | sdd: SDD-1.12 -->

- Behavior: schema `raspy.spec-tree@2` has the fields `srs` (the requirements) and `sdd` (the design). Schema `raspy.spec-tree@1` keeps the meaning that it had.
- Behavior: a record of each schema gives the same settings. A command that connects a tree with the new names writes schema `@2`. Only `raspy-spec migrate --record` changes the schema of a record that exists.
- Verified by: a test of the two schemas, and a connect test for a tree with each set of names.

**ST-23.** The compiler MUST NOT change the checkout or the worktree of a session.
<!-- id: SRS-ST-23 | sdd: SDD-1.9 -->

- Behavior: the compiler makes no commit, no branch and no push in any repository.
- Verified by: a test with a fixture repository that has a second branch and a dirty checkout.

**ST-24.** The check command MUST NOT fail because of a measure or a gap.
<!-- id: SRS-ST-24 | sdd: SDD-1.10 -->

- Verified by: fixtures with a gap only, and with a measure only.

**ST-25.** The compiler MUST NOT refuse a tree because of the form of an item.
<!-- id: SRS-ST-25 | sdd: SDD-1.3 -->

- Verified by: a fixture with items that break each measure.

## SP. Specification standard
<!-- section: SRS-SP | sys: SYS-TL-01 -->

One form for the specification of each project. This area is written in the form that it defines; the older areas of this document change to it in their own step. The owner approved the sentences on 2026-11-17 in the words of this area, with one requirement in each sentence.

**SP-01.** Each project MUST keep its specification in three levels: the system requirements, the SDD and the TDD.
<!-- id: SRS-SP-01 | sdd: none | gap: #33 -->

- Behavior: the system requirements say what the whole system is and does. The SDD says what the software of one repository does. The TDD says how that software is built. The code and its unit tests are the proof.
- Verified by: a tree with the three levels compiles with no fault.

**SP-02.** Where a project has more than one repository, the project MUST keep its system requirements in one document, `SYSTEM.md`.
<!-- id: SRS-SP-02 | sdd: SDD-2.3 -->

- Behavior: the document can also define the domains, the features and the rules that more than one repository carries.
- Verified by: a fixture with two repositories and one `SYSTEM.md`.

**SP-03.** Where a project has one repository, the first chapter of its SDD MUST hold its system requirements.
<!-- id: SRS-SP-03 | sdd: SDD-2.3 -->

- Behavior: the chapter holds only `SYS-` items. It has no domains, no features and no catalogue.
- Verified by: a fixture with one repository and a first chapter of `SYS-` items.

**SP-04.** Each section of an SDD MUST name exactly one system requirement as its owner.
<!-- id: SRS-SP-04 | sdd: SDD-2.3 -->

- Behavior: the comment below the section heading has the field `sys:`. One SRS item can name more system requirements in its own trace comment.
- On failure: a section with no owner, and a name of no system requirement, are faults of the tree.
- Verified by: fixtures with an owner, with no owner and with an unknown owner.

**SP-05.** An SDD MUST hold requirements only.
<!-- id: SRS-SP-05 | sdd: none | gap: #33 -->

- Behavior: an SDD holds no design, no decision, no status, no history and no list of what the system does not do. Design goes to the TDD. The reason of a change goes to the commit message.
- Behavior: the first line of each SDD file is fixed: "This is a requirements specification. It holds no design and no decision."
- Verified by: the check of the first line, and the rules SP-09 to SP-13.

**SP-06.** A SDD item MUST NOT state a behavior that no SRS item requires.
<!-- id: SRS-SP-06 | sdd: none | gap: #33 -->

- Behavior: when the design needs a new behavior, the SDD changes first.
- Verified by: a SDD item that implements no SRS item is listed on the page.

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

- Behavior: a file, a function, a table, a migration and a page are parts of the implementation. A name that a user or a second system uses is allowed; the tree config lists these names in `interface_names`.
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

- Behavior: the field is `gap: #N`. The compiler reports a gap whose named tests all pass.
- Verified by: a fixture with a gap over a failing test and over a passing test.

**SP-15.** Each specification file MUST use ASD-STE100 with the glossary of its project.
<!-- id: SRS-SP-15 | sdd: none | gap: #33 -->

- Observable: the check counts the words that are not approved and not in the glossary. This count is a measure.
- Verified by: a fixture with a word that is not approved.

**SP-16.** Each project MUST have one project record in the platform.
<!-- id: SRS-SP-16 | sdd: none | gap: #33 -->

- Behavior: the record names each repository of the project and the settings of its specification. The registry fields `tree=` and `spec=` go away.
- Verified by: a test that finds a project by its record.

**SP-17.** When a commit adds or changes an item, the commit hook MUST refuse an item that breaks SP-07 to SP-14.
<!-- id: SRS-SP-17 | sdd: SDD-2.2 | gap: #33 -->

- Behavior: an item that the commit does not touch is measured and not refused.
- Observable: each refusal is one line with the file, the line, the identifier, the rule and the reason.
- Verified by: a fixture where a commit changes one of two items that break a rule.

<!-- retired: SRS-SP-18 -->

**SP-19.** A project MUST NOT hold a decision record or an amendment ledger for its specification.
<!-- id: SRS-SP-19 | sdd: none | gap: #33 -->

- Behavior: only the owner's word changes a requirement. The change edits the exact sentence, and Git records it.
- Verified by: the hook test of a decision record.

**SP-20.** Where a project turns the lock on, each section MUST carry a lock comment with the hash of its text.
<!-- id: SRS-SP-20 | sdd: none | gap: #33 -->

- Behavior: `raspy-spec lock` stamps the hashes, and `raspy-spec check` fails when a locked section differs from its hash.
- Verified by: a fixture with a locked section that changed.

**SP-21.** An identifier MUST NOT change after an item cites it.
<!-- id: SRS-SP-21 | sdd: none | gap: #33 -->

- Behavior: a new item gets a new number. A removed item's number is not used again.
- Verified by: a fixture where a cited identifier is gone at the new revision.

**SP-22.** Each guard of the platform MUST read the layout of a project from its tree config.
<!-- id: SRS-SP-22 | sdd: none | gap: #33 -->

- Behavior: the layouts are `single`, `sections` and `domains`, and each uses the item form of this area.
- Verified by: the guard tests with a config of each layout.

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

**SP-26.** Each SDD item MUST state one technical contract.
<!-- id: SRS-SP-26 | sdd: none | gap: #33 -->

- Behavior: a contract is one interface, one data structure, one sequence or one rule of the build.
- Behavior: the sections of an SDD follow the parts of the software and do not copy the sections of the SRS. One SRS item can name more than one SDD item.
- Verified by: a reader of the item. The tool has no check for this rule.

## PJ. Project record
<!-- section: SRS-PJ | sys: SYS-TL-02 -->

A repository does not depend on the platform, and the platform needs no file inside a repository. Each part of the platform is optional for a project. The owner approved this area on 2026-11-17.

**PJ-01.** The platform MUST keep each setting of a project in one project record outside each repository.
<!-- id: SRS-PJ-01 | sdd: SDD-3.5 -->

- Behavior: the record holds the Git settings (tier, mode, base, forge, kept branches, slots), the work settings (tracker, task form, decisions, incoming), the check command with its environment, the specification settings and the place of the page. A project is one repository or a group of repositories.
- Behavior: the registry file and the check environment files stay, because the hooks, the loop and the menu read them. A command makes them from the records. A person changes the record and not the file. The layout of the specification in the record gives the layout field of the registry.
- Observable: the command shows each file that differs from the records, and it can exit with a failure for that.
- Verified by: a test that makes the registry from the records and reads the same settings as before; a test that runs the check command of a record.

**PJ-02.** Where a project is not native, the platform MUST NOT read a setting of the project from a tracked file of a repository.
<!-- id: SRS-PJ-02 | sdd: SDD-3.5, SDD-1.11 -->

- Behavior: a native project owns its tool and its config. Its record names one config file of the repository in the field `config`. That file is then the one source of the specification settings; the platform reads it at the revision that the compiler reads, and its values take the place of the values of the record.
- Verified by: a test that puts a config file into a repository and shows that no command reads it; a test with a record that names the config of the repository.

**PJ-06.** The platform MUST hide each file that it writes in a checkout with no change of a tracked file.
<!-- id: SRS-PJ-06 | sdd: SDD-1.7 -->

- Behavior: the means are the local exclude file of the repository, for each worktree of the platform, and an own ignore file inside a folder of the platform, for a page folder in a working tree (ST-11). The default page folder is inside the Git folder and needs neither.
- Verified by: a test that shows a clean status after a compile.

**PJ-09.** Where a folder has no project record, each read command MUST accept the settings as arguments.
<!-- id: SRS-PJ-09 | sdd: SDD-3.13 -->

- Behavior: a command works on any repository. On a connected project it needs only the project name.
- Verified by: a test that compiles a tree with arguments only.

**PJ-10.** Where a record names a side folder, the platform MUST read and write the specification of the project in that folder only.
<!-- id: SRS-PJ-10 | sdd: SDD-3.10 -->

- Behavior: this is for a repository that is not ours, a ghost project. The SDD and the TDD are in the side folder, which is the rig folder of the project. The code paths and the test paths of the SDD items are in the checkout. The repository gets no file of the specification.
- Behavior: a command works on the side folder when it runs in the checkout or in the side folder. The control of the specification holds in the side folder. The side folder is the top folder of its own Git repository.
- Behavior: with the tracker `side`, the task files of the project are in the side folder also. The loop and the forge read them there, a fold marks a task done there with one commit of that folder, and the repository gets no task file. The landing of such a project is local: this version opens no pull request for it.
- On failure: a side folder that does not exist, or that is a folder below the top of a repository, stops the command with one line.
- Verified by: a test that compiles a tree from a side folder and a checkout, a test that writes through a command in the checkout, a test of the control in the side folder, and a test that folds a task of the side folder.

## SW. Specification writes
<!-- section: SRS-SW | sys: SYS-TL-01 -->

No agent edits a file of the system requirements, the SDD or the TDD. A command makes each change: it shows the related items, takes one answer for each, examines the form and verifies the whole tree. The owner approved this area on 2026-11-17.

**SW-01.** Where the control is on, an agent MUST NOT write to a file of the system requirements, the SDD or the TDD.
<!-- id: SRS-SW-01 | sdd: SDD-3.4 -->

- Behavior: each other document of the project is free. The record gives the paths of the three levels.
- Verified by: the guard test and the hook test of SW-11 and SW-12.

**SW-02.** `raspy-spec` MUST make each change of a specification file for an agent, one change in each command.
<!-- id: SRS-SW-02 | sdd: SDD-3.2 -->

- Behavior: the write commands are `add`, `set`, `remove`, `link`, `unlink`, `bind`, `unbind`, `own`, `move`, `renumber` and `text`. `remove` also takes out an old text block that only a trace comment names. `own` sets the one owner of a section, or one more owner of one item. `text` changes the text of a section that is outside its items.
- Behavior: `remove` takes out a system requirement of the first chapter of the SDD only when no section and no SRS item names it. `remove` takes out a section only when the section holds no item, no section and no old text block. In the sections layout the file of the section leaves with its last line.
- Behavior: `renumber` gives a SDD item a different free number of its section, only while the base branch of the repository does not hold the item. It changes each place of the specification that names the item. It lists each other file that names the item and does not change it.
- Behavior: a command removes the status of each item that it changes. A status that cites a task stays as the gap.
- Behavior: a command writes each identifier, heading and link field in the names of the tree that it changes. `add` takes the level `requirement` or `design`; the old level names keep their old meaning and print a note.
- Limits: no command changes a top document that is a file of its own, except `raspy-spec migrate` (ST-21). The commands of SW-16 and SW-17 make a document, a system requirement and a section.
- Verified by: a test of each command on a fixture.

**SW-03.** When an agent proposes a change of an item, the command MUST show each related item with its text.
<!-- id: SRS-SW-03 | sdd: SDD-3.3 -->

- Behavior: the related items are: the items that a link connects to it; the SRS items that share one of its SDD items; the items before and after it in its section; the items with the most shared terms, of its own level and of the other level; the system requirement that owns its section.
- Limits: 2 items before and 2 after in the section; by shared terms, 5 items of its own level and 3 of the other level.
- Verified by: a fixture with one item of each kind of relation.

**SW-04.** A write command MUST refuse to write until the agent gives one answer for each related item.
<!-- id: SRS-SW-04 | sdd: SDD-3.3 -->

- Behavior: the answers are `same`, `change` and `conflict`. With a `conflict`, the command writes nothing and prints the two items for a question to the owner.
- Verified by: a test with a missing answer and with a conflict.

**SW-05.** While an item has the answer `change` and no later change, the commit hook MUST refuse a commit of the specification.
<!-- id: SRS-SW-05 | sdd: SDD-3.3, SDD-3.4 -->

- Behavior: `raspy-spec open` lists these items. A `set` of the item, or the answer `same` for it in a later proposal, closes it. Each checkout has its own list, so that an open item of one session does not stop a session in a second worktree.
- Verified by: a test with one open item, and a test with a second worktree.

**SW-06.** If a change breaks the item form, then the command MUST refuse it and write nothing.
<!-- id: SRS-SW-06 | sdd: SDD-3.2 -->

- Behavior: the rules are SP-07 to SP-14.
- Verified by: a test with a sentence of 26 words.

**SW-07.** When a command writes a change, the command MUST compile the whole tree and undo a change that adds a fault.
<!-- id: SRS-SW-07 | sdd: SDD-3.2 -->

- Behavior: the command compares the faults before and after. A fault that existed before does not stop a change.
- Verified by: a test where a removal leaves a link to no item.

**SW-08.** When a command writes a link, the command MUST write the two sides of that link.
<!-- id: SRS-SW-08 | sdd: SDD-3.2 -->

- Verified by: a test of `link` and `unlink`.

**SW-09.** A command MUST give a new item the next number of its area that no item used before.
<!-- id: SRS-SW-09 | sdd: SDD-3.2 -->

- Behavior: `remove` records the identifier in a comment of the section, `<!-- retired: SRS-CX-07 -->`. This comment is a part of the document form.
- Behavior: when a section leaves, its comments leave with it. The command then records each identifier of these comments in the state of the platform, and a new item does not get such a number.
- Limits: the record of a removed section is in the state of one machine.
- Verified by: a test that removes the last item and adds a new one, and a test that removes a section and adds an item of its area.

**SW-10.** Each write command MUST record its change and the hash of each changed file in the state of the platform.
<!-- id: SRS-SW-10 | sdd: SDD-3.2 -->

- Behavior: the write commands of one project run one at a time, so that each proposal gets its own number.
- Verified by: a test that reads the record after a change.

**SW-11.** When a commit changes a specification file, the commit hook MUST refuse a content that no command recorded.
<!-- id: SRS-SW-11 | sdd: SDD-3.4 -->

- Behavior: the hook compares the hash of each staged specification file with the records.
- Verified by: a test with a direct edit and with a command edit.

**SW-12.** The harness guard MUST refuse a direct write of an agent to a specification file, and name the command to use.
<!-- id: SRS-SW-12 | sdd: SDD-3.4 -->

- Behavior: the guard examines the edit tools and the shell commands that write a file.
- Behavior: the guard refuses a shell write only to a specification file of the checkout. A file with the same name in a different folder, for example a template, is free.
- Verified by: the guard tests of each harness.

**SW-13.** Where the owner confirms a hand edit in a terminal, the commit hook MUST accept it when the form and the tree hold.
<!-- id: SRS-SW-13 | sdd: SDD-3.4 -->

- Behavior: `raspy-spec accept` runs only in a terminal. It records the present content as the edit of the owner, after the checks of SW-06 and SW-07 for each changed item.
- Verified by: a test with a terminal and with none.

**SW-14.** `raspy-spec why` MUST print the chain of an identifier or a path, from the system requirement to the tests.
<!-- id: SRS-SW-14 | sdd: SDD-3.1 -->

- Behavior: for a code file or a test file, the chain starts at the SDD items that name it. A file that no SDD item names gets that answer.
- Verified by: a test with an SRS item, a SDD item, a code path and a file with no owner.

**SW-15.** `raspy-spec find` MUST list the items that match a text, in the order of the sections.
<!-- id: SRS-SW-15 | sdd: SDD-3.1 -->

- Behavior: the match uses the words of the text, with no model. Each line shows the identifier, the sentence, the file and the line.
- Verified by: a test with two items that share a term.

**SW-16.** Where a project has no specification file, `raspy-spec` MUST make the two documents with the conventions of the specification standard.
<!-- id: SRS-SW-16 | sdd: SDD-3.16 -->

- Behavior: `raspy-spec start` makes the SRS and the SDD at the places that the settings of the project give: in the checkout, or in the side folder of a ghost project (PJ-10). Each document gets its document control, its normative language and its conventions. The SRS gets the empty chapter of the system requirements.
- Behavior: the documents have the new names. The command records its change as each write command does (SW-10), so that the commit hook accepts the two files.
- On failure: a document that exists stops the command, and no file changes.
- Limits: the command makes the layout `single` only.
- Verified by: a test that starts a specification in an empty repository and compiles it with no fault; a test with a document that exists.

**SW-17.** `raspy-spec` MUST add a system requirement and a section for an agent, one in each command.
<!-- id: SRS-SW-17 | sdd: SDD-3.16 -->

- Behavior: `add` with the level `system` puts one system requirement at the end of the first chapter of the SRS, with the next number of its area that no item used before (SW-09).
- Behavior: the first system requirement takes the line of the empty chapter out of the first chapter. That line says that the chapter has no system requirement.
- Behavior: `add` with a new section name puts one section at the end of the SRS or of the SDD. A section of the SRS gets its area code and its one owner, which is a system requirement that exists. A section of the SDD gets the next chapter number.
- Behavior: the rules of SW-03, SW-04, SW-06 and SW-07 apply to these commands.
- On failure: a section name or an area code that the document holds stops the command.
- Verified by: a test that adds a system requirement, a section with that owner and one item of the section, and then compiles the tree with no fault.
