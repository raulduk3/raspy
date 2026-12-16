# Write the skill adopt-repo

Status: draft
Labels: enhancement
Scope: plugins/loop/skills/adopt-repo/, plugins/loop/tests/, plugins/loop/docs/spec/, plugins/loop/README.md, README.md
Depends on: #41, #42, #43, #45

`new-repo` starts a project from zero. No skill brings an existing repository into the platform: an old
project, or a project that a person made with no template. An agent that works in such a repository finds the
tier by default (tier 3), no base, no check, no specification and no instruction file, and it finds each
setting by hand.

Write `plugins/loop/skills/adopt-repo/SKILL.md` and its instruction file template as SDD-3.17 states. The
skill is a procedure for an agent. It adds no command: tasks 41, 42, 43 and 45 give the commands.

Acceptance:

- The skill has a front matter that each client reads, and the flag that stops a start by the model with the
  Codex setting for the same stop (SRS-SK-11 and SRS-SK-49 of the plugin rules).
- The steps are in this order: examine, stop on a live session, page, record, specification, instruction
  file, page. Each of the three write steps starts only after the owner accepts its proposal.
- The text holds no list of the settings. It names `raspy-project examine` as the one source.
- The text says which steps change tracked files and that they run on the goal branch of the tier. A
  repository is not ours at tier 4 or on the word of the owner; it gets the side folder, no instruction file
  and no other file.
- The record step gives a reason for each value.
- The specification step proposes one section at a time, with the code and the tests of each item, and writes
  a section only after the owner accepts, changes or removes each of its items.
- The text says what is no requirement: a behavior that only a document states, a plan and a wish. Where the
  code and a document disagree, the skill asks the owner and writes no requirement before the answer.
- The instruction file template has the parts for the commands, the boundaries and the facts, and the line
  that names `raspy-project brief`. It holds no setting of a record.
- `tests/test_adopt_skill.py` proves the front matter, the order of the steps, and that each command that
  the text names is a command of a plugin.
- The two README files name the skill next to `new-repo`.
- The item SDD-3.17 names the test file. The gap `#44` of the items SRS-PJ-15 to SRS-PJ-20 and of SDD-3.17
  becomes `#46`: the proof on a real repository is their last evidence.
- `bin/check` passes.

Specification: SRS-PJ-15 to SRS-PJ-20 and SDD-3.17 of the plugin loop.
