# Fail the check when a skill names a thing that does not exist

Status: ready
Labels: enhancement
Scope: plugins/rules/tests/, plugins/rules/docs/spec/
Depends on: none

The 33 method skills have a rule and a test for the names that they use (SK-13 of the plugin `method`). The
11 skills of the plugins `spec`, `rules`, `sessions`, `implement` and `calc` have no such rule. Their text
became old with no failure: the skill `intake` names a script folder of a plugin `loop` that has the name
`implement` now, and it names a role by an old name. The owner accepted the rule SK-53 on 2026-12-28.

Build:

- Add the test file `plugins/rules/tests/test_skill_names.py` as SDD-13.22 gives it. The test reads each
  `SKILL.md` and each other Markdown file in the `skills` folders of all plugins, the plugin `method` also.
- The test fails for a skill name that is no skill folder of a plugin, for a platform command that is in no
  `bin` folder of a plugin, for a relative link to a file that does not exist, and for a retired term.
- Each failure message gives the file, the line and the name.
- Put each fault that the test finds on the day of this task into the list `KNOWN` of the test file, as the
  file and the name. A fault in `KNOWN` does not fail. A row of `KNOWN` that the test does not find fails.
- Do not correct a skill text in this task. Task #54 corrects the texts and makes the list empty.
- Write the `code:` and `tests:` fields of SDD-13.22 and remove `gap: #53` from SRS-SK-53 and SDD-13.22.

Acceptance:

- `bin/check` passes.
- The test fails when a copy of a skill gets a link to a file that does not exist, and when it gets the
  name of a command that no plugin has. The test file holds a test for each of the four kinds of fault.
- `KNOWN` holds the fault of `intake` with the plugin `loop`.

Specification: SRS-SK-53 and SDD-13.22 of the plugin `rules`.
