# Correct the old names in the skills of five plugins

Status: ready
Labels: documentation
Scope: plugins/spec/skills/, plugins/implement/skills/, plugins/sessions/skills/, plugins/rules/skills/, plugins/calc/skills/, plugins/rules/tests/
Depends on: #53

The test of SK-53 (task #53) lists the names in the skills that do not exist, in its list `KNOWN`. The
skills of the plugins `spec`, `implement`, `sessions`, `rules` and `calc` also hold steps that the platform
changed. The owner asked on 2026-12-28 for a comparison of each of these skills with the current platform.

Build:

- Correct each fault of the list `KNOWN` in the skill text, and make the list empty.
- Read each of the 11 skills against the current commands and documents: the help of each command that the
  skill names, `plugins/rules/docs/source-control.md`, and the session entry `plugins/rules/skills/develop/SKILL.md`.
  Correct each step that the platform does not do that way now.
- The faults that are known in `intake`:
  - It names `<loop skill>/scripts/ghx`. `ghx` is a command of the plugin `implement`.
  - It tells the agent to propose a `repos.conf` line for the owner to add. `raspy-project sync` makes that
    file from the project records, and `raspy-project set` changes a setting.
  - It names a role by the old name `Engineer`. Use the general term of the session entry (SK-45).
  - It cites "decision 0002 of the platform". The platform keeps no decision record.
  - It shows `raspy-implement tasks <repo>` with no form for `<repo>`. The command accepts `owner/repo`.
- The skill `distill` exists and stays. Do not remove a reference to it.
- Do not change what a skill does. Change only a name, a path, a command form or a step that is not correct.
- Where the correct step is not clear from the commands and the documents, do not guess: write the place and
  the question in the report of the task.

Acceptance:

- `bin/check` passes with an empty list `KNOWN` in `plugins/rules/tests/test_skill_names.py`.
- No skill of the five plugins holds a term of the retired list of the test.
- The report of the task lists each corrected place as: file, old text, new text.

Specification: SRS-SK-53, SRS-SK-45 and SRS-SK-11 of the plugin `rules`. This task changes no specification text.
