# Print the examination of a folder

Status: draft
Labels: enhancement
Scope: plugins/rules/
Depends on: none

`raspy-project connect` proposes ten values for a folder and gives no reason for a value. It proposes nothing for
the slots, the large flag, the kept branches, the incoming place, the parts, the control, the page and the
settings of the specification tree. It finds a check command only in three files of the platform form, so a
Python repository with a test folder gets no check. It does not show the worktrees, the branches, the live
sessions or a key in a tracked file. An agent then finds each of these by hand.

Add the verb `raspy-project examine PATH [--json]` as SDD-3.14 states. It only reads.

Acceptance:

- For a fixture repository, the output has one row for each key of `GIT`, `WORK` and `PARTS`, and for each field
  of `REPO_FIELDS` and `TOP_FIELDS` of the tree compiler. A test fails when a key of these tables has no row.
- Each row has a value, a source (`repository`, `record`, `default` or `open`) and a reason of one sentence.
- The facts are in the output: the languages, each candidate for the check command with its file and line, each
  remote, each branch with its distance to its remote branch, each worktree, and each worktree with a live
  agent process.
- A tracked file with a secret name, and a tracked line with the form of a key, give the path and the line
  number. A test shows that the output does not hold the text of the key.
- A repository with tests and no check file gives the check command as `open`, with the candidates.
- `connect` takes its values from the same rows. `connect --yes` stops with the list of the open settings.
- `git status` of the fixture is equal before and after the command.
- The items SRS-PJ-11 and SRS-PJ-12 and the item SDD-3.14 lose `gap: #41`, and SDD-3.14 names its symbols
  and its tests. No other line of the specification changes.
- `bin/check` passes.

Specification: SRS-PJ-11, SRS-PJ-12 and SDD-3.14 of the plugin rules. SRS-PJ-05 and SDD-3.11 stay true.
