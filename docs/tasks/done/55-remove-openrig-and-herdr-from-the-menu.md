# Remove OpenRig and herdr from the menu

Status: ready
Labels: spec
Scope: plugins/sessions/bin/ai, plugins/sessions/tests/test_menu.py, plugins/sessions/docs/spec/, plugins/sessions/skills/development-workspace/, plugins/implement/skills/setup-rig/, plugins/implement/README.md, plugins/method/skills/raspy/SKILL.md, plugins/rules/docs/roles.md, plugins/rules/templates/agents/, plugins/rules/tests/test_home_skills.py, README.md
Depends on: none

The owner decided on 2026-12-28 to drop OpenRig and herdr: he does not use them. The menu `ai` holds
the team entries, the health gates of a team, the team space in herdr and the worker seats. The skill
`setup-rig` shapes an OpenRig team. This task is step 1 of the design of the simpler system
(2026-12-28). It removes only the parts of the menu and the skill. No function that the owner uses
changes.

Build:

- Remove from `plugins/sessions/bin/ai` the team entries, the health gates, the herdr space, the worker
  seats and the dispatch as seats. The home screen has the set `Roles` and no entry `Teams`. The project
  menu shows the role entry directly. The loop menu keeps the dispatch in the background, the land, the
  tidy and the worker entries for the diff, the report, the resume, the fold and the drop.
- Remove the tests of the removed functions, and correct the tests of the home screen and of the loop menu.
- Remove the requirements RL-41 to RL-46 and RL-48 and the design sections SDD-14.15 and SDD-14.16.
  Correct RL-30, RL-31, RL-36, RL-47, RL-50, SDD-14.12 and SDD-14.17.
- Remove the skill `setup-rig` and each line that names it. The example role table gives the role
  `engineer` the skills `raspy` and `implement`.

Not in this task:

- The area TM (teams) of the specification, the item SC-96, the seat readings of the usage view (AC-61,
  `usage.py`) and the seat runtime of `raspy-implement` and `raspy-forge`. They are later steps.
- The machine layer. Its role table names `setup-rig`; the owner of that repository removes the entry
  before the install of this change.

Acceptance:

- `bin/check` passes.
- With `AI_MENU_DRY_RUN=1`, the home screen lists the journal, the projects, the recent sessions, the
  roles, the machine and the accounts, and no team entry.
- `git grep -i herdr -- plugins/sessions/bin` finds no line, and `git grep setup-rig` finds only this file.

Specification items: SRS-RL-30, SRS-RL-31, SRS-RL-36, SRS-RL-47, SRS-RL-50, SDD-14.12, SDD-14.17.
