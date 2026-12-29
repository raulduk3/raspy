# Keep a refused approval record out of a client that runs no guard

Status: ready
Labels: spec
Scope: plugins/implement/skills/implement/scripts/implement.sh, plugins/implement/tests/test_goal_without_fold.py, plugins/implement/docs/spec/, plugins/rules/lib/raspy_rules/approval.py, plugins/rules/docs/spec/SRS.md
Depends on: none

The client tests of task 56 (2026-12-29, scratch project) found one weakness. The command guard writes the
approval record before the owner answers. After the answer no, the record stays valid for its lifetime. In
Claude Code a second land causes a new question. Codex ran no guard before the command in the test, so a
Codex agent can start the same land in that time, and the loop script accepts the refused record.

Change:

- `owner_approved` of the loop script takes a record only when the variable `CLAUDECODE` is 1.
- The lifetime of a record goes from 10 minutes to 2 minutes.

Not in this task: the missing guard before a command in `codex exec`. It needs its own task.

Limits: a client that Claude Code starts gets the variable from it. The rule stops a mistake, not an agent
that sets the variable itself.

Acceptance: `bin/check` passes; the land test proves the refusal with a record and with no variable.

Specification items: SRS-SC-67, SDD-4.14 (plugin implement); SRS-GD-44 (plugin rules).
