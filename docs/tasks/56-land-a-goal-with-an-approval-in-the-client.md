# Land a goal with an approval in the client

Status: ready
Labels: spec
Scope: plugins/rules/hooks/, plugins/rules/lib/raspy_rules/approval.py, plugins/rules/tests/test_guard_owner.py, plugins/rules/docs/, plugins/implement/skills/implement/, plugins/implement/skills/land/, plugins/implement/tests/test_goal_without_fold.py, plugins/implement/docs/spec/, plugins/implement/README.md, README.md
Depends on: none

The owner acts of the loop (`land` at tiers 2 to 4, `finish`, `close` with `--merge` or `--ready`) need
a terminal of the owner (SC-67). The owner said on 2026-12-28 that he runs no command in a terminal, and
he approved this design on 2026-12-28: an agent runs the act, and the client asks the owner first. The
terminal test itself is weak: a pseudo terminal passes it, and the command guard had no rule for these
verbs. This task is step 4 of the design of the simpler system (2026-12-28).

Build:

- A helper of the command guard (`hooks/guard_owner.py`). In a Claude Code session that can ask, it
  prints the permission decision `ask` with the facts of the act and writes one approval record. In
  each other case it refuses the act. It refuses an act that is not one plain command.
- The approval record (`lib/raspy_rules/approval.py`): the verb, the repository, the tip commit of the
  goal and an end time 10 minutes later, good for one use.
- `owner_terminal` of the loop script accepts a real terminal as before, or one record that matches.
- The guards refuse an agent that names the folder of the records or sets `RASPY_LOOP_APPROVED`.
- The skill `land`.
- The requirements GD-44 to GD-46 and the design section SDD-5.24 of the plugin `rules`, and the changed
  requirement SC-67 and design section SDD-4.14 of the plugin `implement`.

Not in this task:

- `tidy --apply`, and the deploy and restart commands. Their rules stay.
- Codex, Pi and Antigravity. Their guards can only refuse, so the owner act is refused there.
- The install of a new version on a machine.

Acceptance:

- `bin/check` passes.
- The tests prove: the question and the record in the modes `default`, `acceptEdits` and `auto`; a
  refusal in six cases that cannot ask and for eleven commands that are not plain; one use, the match
  and the end time of a record; a finish and a land at tier 2 with a record and with no terminal.
- Not proved by a test, and to prove by hand on a scratch repository after the install: Claude Code
  shows the question in each of the three modes; the question still shows with an allow rule for the
  loop command; a subagent; a yes from a phone through Remote Control; a refusal in Codex.

Specification items: SRS-GD-44, SRS-GD-45, SRS-GD-46, SDD-5.24 (plugin rules); SRS-SC-67, SDD-4.14
(plugin implement).
