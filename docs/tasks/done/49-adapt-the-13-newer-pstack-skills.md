# Adapt the 13 newer pstack skills

Status: ready
Labels: enhancement
Scope: plugins/method/, README.md, .claude-plugin/marketplace.json
Depends on: 48

The map `plugins/method/docs/skill-map.tsv` has 13 skills of the newer pstack (Lauren Tan, MIT, commit
3f7f415a493a0d5d42c8a178469f0146e8e7f6a1) with the status `later`. The owner decided on 2026-12-27: adapt
each one for this platform.

Build:

- Ten new skills: `sharpen`, `reframe`, `in-your-own-words`, `benchmark-checklist`, `correct`, `no-prose`,
  `ketchup`, `formal-verification-skill`, `statechart` and `method-help`.
- `ketchup-video` is the reference file `video` of the skill `ketchup`. The two formal verification skills
  are the two parts of one skill. `principle-explain-the-number` is one section of the skill `principles`.
- The skill `statechart` holds a copy of the upstream scripts with no change of behavior and without their
  tests. The script installs no tool: the skill tells the agent to set `TLA2TOOLS` and `JAVA`.
- The playbooks `perf-issue` and `hillclimb` name the skill `benchmark-checklist`.
- The map gives each of the 13 rows the status `adapted`. `NOTICE`, the README files and the method page
  name the new skills.
- Raise the word limits in the test in the same change (SRS SK-52): the method page to 900 and all skills
  to 50,000.

Done when:

- `tests/test_method_skills.py` and `tests/test_skill_map.py` pass with 33 skill names and 24 principles.
- No row of the map has the status `later`.
- The copied script gives the report and the chart of a small TLA+ model on a machine with Java and the jar.

Not in this task: the tests of the statechart scripts, a run of Lean 4 mode, and stacks of pull requests.
