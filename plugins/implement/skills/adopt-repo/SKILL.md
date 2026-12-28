---
name: adopt-repo
description: >-
  Bring an existing repository into the platform: examine it with `raspy-project examine`, then
  write its project record, its first specification and its instruction file, each after the
  owner accepts the proposal. A value that the examination does not find is a question for the
  owner, not a guess.
disable-model-invocation: true
---

# adopt-repo

This skill is for a repository that exists and that the platform does not know, or knows with a
wrong record: an old project, or a project that a person made with no template. `new-repo` is for
a project from zero. The skill is a procedure. It adds no command: `raspy-project` (plugin `rules`)
and `raspy-spec` (plugin `spec`) do each write.

## Rules of an adoption

- **One source of the settings.** `raspy-project examine` prints each setting of a project with one
  value, one source and one reason. Its output is the list of the settings; this text holds none.
  Do not find by hand a setting that the examination gives.
- **No guess.** A setting that the examination prints as open is a question for the owner. Write
  no value into the record, the specification or the instruction file before the owner answers.
- **No secret value.** The examination gives the file and the line of a possible secret. Give only
  the file and the line, in the conversation and on the page. Do not print the line.
- **Three write steps.** The record, the specification and the instruction file are three steps.
  Each one starts only after the owner accepts its proposal. The owner can stop after each step.
- **Tracked files.** The record step changes no tracked file of the repository. The specification
  step and the instruction file step change tracked files. They run on the goal branch that the
  tier of the record gives, and the owner lands that branch.
- **A repository that is not ours.** A repository is not ours where its tier is 4 or where the
  owner says so. It gets the side folder for its specification, no instruction file and no other
  file.

## Procedure

Do the steps in this sequence. A later run starts with step 1 again and continues with the first
write step that is not done.

### 1. Examine

Run `raspy-project examine PATH --json`. It writes no file. Read the three parts of its output:

- `settings`: each setting with its level, key, value, source and reason;
- `open`: each setting that has no fact and no default;
- `facts`: the languages, the build files, the candidates for the check command, the remotes, the
  branches, the worktrees, the records that hold a clone of the same repository, and the possible
  secrets.

For each open setting, add each candidate that a document of the repository states, with the file
and the line. The examination gives the candidates for the check command. Read the documents for
the other open settings.

Run each candidate for the check command one time, when it calls no service. Give its result with
the candidate, so that the owner sees a command that passes.

Compare the branch of each worktree with the base. Where the checkout is not on the base, or a
branch that is not merged holds work, the base does not hold all the code. Put this on the page:
step 5 needs the answer of the owner.

### 2. Stop on a live session

The examination names each worktree where a live agent process works. It leaves out the session
that runs it. Where it names one, a different session works in the project:

1. Run `ai-session list --search PATH` to name that session for the owner.
2. Write the page of step 3 with the proposal.
3. Stop. Change no tracked file and no record.

The record waits also: a new record changes the tier and the parts that the hooks and the guard
apply to the live session. The owner can still write the record with `raspy-project connect` in a
terminal.

### 3. Page

Write `~/inbox/<yyyy-mm-dd>-<project>-adopt.html`: one HTML file with no styles, outside the
repository. It holds:

- one table with a row for each setting of the examination: the value, the source, the reason and
  the answer of the owner (empty at first);
- one list with each open question, with the best candidate first;
- the facts of the repository that the owner must know: each remote, each branch that is not
  merged, each worktree, each record of a clone, and each possible secret as a file and a line;
- the state of each of the three write steps: not started, accepted, written, or not for this
  repository.

Give the path of the page in the reply, with the main result in one or two sentences. Then ask
the open questions in the conversation, one question for each open setting.

A default of the examination is a proposal, not a fact. Ask also about each default that changes
what an agent can do in the repository, for example the tier and the place of the tasks.

### 4. Record

This step writes or corrects the record. The proposal is the table of the page with the answers of
the owner. Start only when no setting is open and the owner accepts the table.

- **No record holds the folder.** Run `raspy-project connect PATH --name NAME --yes`. Add the option
  of each value that the owner gave (`raspy-project connect --help` lists the options) and one
  `--reason KEY=TEXT` for each of them, with the reason of the owner in one sentence. A value of
  the examination keeps the reason of the examination. For a project with no check command, give
  `--check ""`.
- **A record holds a clone of the same repository.** Ask the owner: move that record to this
  folder, or write a second record. Then add `--same move` or `--same second`.
  A move changes only the folder and the remote name of that record, and the command refuses an
  option for a different setting with it.
  After a move, change the name and each other value with `raspy-project set`. Give each setting
  that stays a reason in the same way: the same value with its `--reason`.
- **A record holds the folder with a wrong value.** Run
  `raspy-project set NAME KEY=VALUE --reason KEY=TEXT --yes` with each value that changes.
- **The repository is not ours.** Run `raspy-project connect PATH --ghost --yes`, with `--side DIR`
  where the owner names the side folder.

`--yes` writes with no question. Use it only after the owner accepted each value in the
conversation. Then:

1. Run `raspy-project sync --write`. It makes the registry line and the check environment file.
2. Prove the record: `raspy-project sync --check` exits with 0, `raspy-implement tier PATH` prints the
   tier, and `raspy-project examine PATH` prints no open setting.
3. Put the reasons of the record on the page.

Where the owner asks for a team on the project, run `raspy-forge init OWNER/NAME` now. It prints the
proposal of the rig profile. Add `--write` after the owner accepts it.

### 5. Specification

This step changes tracked files. Work on the goal branch of the tier: on the base at tier 1; at
tiers 2 and 3, start it with `raspy-implement start OWNER/NAME docs/first-specification` and work in its
worktree. For a repository that is not ours, the documents go to the side folder, and you commit
there.

**Which code.** The specification describes the code of the base branch. Where the base does not
hold all the code (step 1), ask the owner which code the specification describes: land the work
first, or start the goal branch at that work, or describe the base as it is. Write no document
before the answer.

**What is a requirement.** A requirement of the first specification is a behavior that the code
shows. The tests and the documents help you to find it.

- A behavior that only a document states is a question for the owner, not a requirement.
- Where the code and a document disagree, ask the owner which one is correct. Write no requirement
  before the answer.
- A plan or a wish in a document is a source for `intake`, not for this specification. List it on
  the page.
- A rule that a test disproves is no requirement, also when a document states it. A test that is
  marked as an expected failure is such a rule. List it on the page as an open question.
- A behavior with no test keeps the status that the compiler gives it. Write no gap and no task
  for it.

**The sequence.** No agent edits a specification file. Each write command of `raspy-spec` prints a
proposal first; `raspy-spec confirm N ID=same` writes it.

1. Where the record has the layout `none`, propose `raspy-project set NAME layout=single` with its
   reason. Then run `raspy-spec start`. It makes the two documents with the conventions of the
   specification standard. Read the conventions at the top of each document before you write an
   item.
2. Propose the outline: each system requirement and each section with its area code. Read the
   tests of a system requirement before you propose it: its sentence states only what the code
   shows. The owner accepts the outline. Add each system requirement with
   `raspy-spec add --level system --area XX --text FILE`.
3. Propose one section at a time. For each item show the sentence of the requirement, the design
   item, and the code paths and the test paths that show the behavior. Each path exists.
4. The owner accepts, changes or removes each item of the section. Only then write the section:
   - `raspy-spec add --level requirement --section CODE --new TITLE --owner SYS-ID`;
   - `raspy-spec add --level design --new TITLE`;
   - for each item, `raspy-spec add --level requirement --section CODE --area CODE --text FILE` and
     `raspy-spec add --level design --section N --text FILE --implements IDS`;
   - `raspy-spec bind DESIGN-ID --code PATH` and `raspy-spec bind DESIGN-ID --test PATH`.
5. Run `raspy-spec check NAME`. It must report no fault. Commit the section with a message of the
   form `docs(spec): <summary>`.
6. Continue with the next section. The owner can stop after each section.

After the last section, propose the product, the version and the scope for the document control
of the two documents: `raspy-spec start` leaves example values there. Write the accepted values with
`raspy-spec text --level requirement --text FILE` and `raspy-spec text --level design --text FILE`.
With no section, the command changes the text before the first section; give that text again with
only the three values changed.

Then run `raspy-spec compile NAME`. The page of the tree lists each code file that no design item
names. Give that list to the owner; do not hide it.

### 6. Instruction file

Leave this step out for a repository that is not ours. This step changes tracked files, on the
same goal branch as the specification.

The file is `AGENTS.md`, which each client reads. `CLAUDE.md` holds only the line `@AGENTS.md`.
Start from `AGENTS.template.md` beside this file. The file holds what no other file of the
repository states:

- **Commands:** the install, the run, the tests and the full check, as text of the repository.
- **Boundaries:** the folders that an agent does not change, the commands that cost money or call
  a service, and the data that Git ignores and the code needs.
- **Facts:** the answers of the owner in this adoption that no file of the repository states.

Copy no other value of the record into the file. The file names `raspy-project brief`, which prints
the settings of the project from the record. A line with no known value is a question for the
owner; write `None` only when the owner says that there is none.

Where the repository has an instruction file, keep its text. Propose each change as a difference,
and write only the differences that the owner accepts. After the owner accepts the file, write it
and commit it with a message of the form `docs: <summary>`.

### 7. Page

Write the page again each time the adoption stops, at the end or before it:

- the answer of the owner for each setting, and the reasons of the record after step 4 (run
  `raspy-project examine PATH` again);
- the state of each of the three write steps;
- each open question that stays, with each rule that a test disproves;
- what the owner does next: land the goal branch, give each plan and wish to `intake`, and change
  each key that the examination found in a tracked file.

Give the path of the page in the reply, with the main result in one or two sentences.
