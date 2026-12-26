# Software Design Description

How the method plugin is built to meet each requirement of [SRS.md](SRS.md), item by item, with the code and tests that carry it.

## Document control

| Field               | Value |
| ------------------- | ----- |
| Product             | method, a plugin of raspy |
| Scope               | The design of the section SK of the SRS: the port, the overlays, the model resolver and the scripts of the ported skills. |
| Authority           | This document decides how the plugin is built in its scope. Where code and this document disagree, one is wrong; say which. |
| Companion documents | [SRS.md](SRS.md) states what the plugin must do. |
| Change control      | A change of the design edits the exact lines in the same commit as the code. Git records the change. |

## Conventions

- Each item is a `#### SDD-<section>.<n> Title` heading.
- A trace comment follows it: `<!-- id: SDD-x.y | implements: XX-nn | code: path#Symbol | tests: path or none -->`.
- A cited item is never renumbered; new items are appended. A number that is absent is an item of a different part.
- The code and the test paths are paths of this plugin. A text can name a part that is not in this plugin; the item names the paths of this plugin only.
- This document adds no behavior. A behavior that no SRS item requires goes to the SRS first.

## 13. Skills and method

#### SDD-13.6 The method skills and their check
<!-- id: SDD-13.6 | implements: SRS-SK-12, SRS-SK-13, SRS-SK-15, SRS-SK-16, SRS-SK-17, SRS-SK-47, SRS-SK-48, SRS-SK-52 | code: skills/raspy/SKILL.md, skills/principles/SKILL.md, docs/method.md, docs/skill-map.tsv, NOTICE | tests: tests/test_method_skills.py, tests/test_skill_map.py -->

- `skills/<name>/SKILL.md` is the text of one method skill; a person edits it, and no tool builds it.
- `skills/raspy` is the front door: its `playbooks/` folder holds one file for each kind of task, and its `SKILL.md` names the other skills and the principles.
- `skills/principles/SKILL.md` holds each principle as one section with a `##` heading; a skill names a principle by that title.
- `docs/method.md` says how an agent reaches a skill, a playbook and a principle, what a tier slug is, and which steps stay with the owner.
- `NOTICE` names the two sources with their commits and holds the license text of each.
- `tests/test_method_skills.py` holds the list of the skill names, the two names with no flag, the terms of a different platform, the product names and the word limits.
- The test reads each Markdown file below `skills/`: it looks for the terms, resolves each skill name, each playbook name, each principle title and each relative link, and counts the words.
- The test reads the front matter of each `SKILL.md` for the name and the flag, looks for `agents/openai.yaml` beside a skill with the flag, and compares the names with the skill folders of the other plugins of the tree.

#### SDD-13.8 The model file and its lines
<!-- id: SDD-13.8 | implements: SRS-SK-21, SRS-SK-22, SRS-SK-24, SRS-SK-25 | code: bin/pstack-model#DEFAULTS, bin/pstack-model#SYSTEM, bin/pstack-model#files, bin/pstack-model#parse, bin/pstack-model#load, bin/pstack-model#main | tests: tests/test_pstack_model.py, tests/test_method_skills.py -->

- `DEFAULTS` is the default model file as text: four `tier` lines and one line for each role. The start lines name the three general roles (`assistant start`, `ops start`, `engineer start`); a machine that gives a role its own name states the line of that name in its file.
- `files` gives the two files in force, lowest first: the machine file `/etc/raspy/pstack-models.md` (`SYSTEM`) and the user file `~/.config/raspy/pstack-models.md`; the variables `RASPY_PSTACK_SYSTEM` and `RASPY_PSTACK_MODELS` replace the two paths for a test.
- `parse` reads `key: value` lines into tiers and roles, skips empty lines and comments, and prints each other line with its file and number on the error stream.
- `load` starts from the defaults, updates the tiers and the roles from each file, and keeps the origin of each line.
- `main` prints the defaults for `defaults`, each line with its origin for `show`, and one origin for `source`.

#### SDD-13.9 The resolution of a role to a model
<!-- id: SDD-13.9 | implements: SRS-SK-18, SRS-SK-19, SRS-SK-20, SRS-SK-23, SRS-SK-26 | code: bin/pstack-model#resolve, bin/pstack-model#expand, bin/pstack-model#split_effort, bin/pstack-model#runnable, bin/pstack-model#pick, bin/pstack-model#EFFORTS, bin/pstack-model#ALIASES, bin/pstack-model#RUNTIMES | tests: tests/test_pstack_model.py, tests/test_method_skills.py -->

- `resolve` takes the slugs of the role line, or the given text as one slug.
- `expand` turns a slug into the families of its tier, the family number and the effort: `split_effort` cuts the last hyphen part when it is in `EFFORTS`, the part after a dot is the number, and a word of `ALIASES` gives the one family `inherit`.
- `runnable` maps one family to the name that the runtime uses, or to nothing: it drops the `codex:` prefix for Codex, writes `openrouter/<maker>/<model>` and `openai-codex/<model>` for Pi, and refuses a bare Claude family for Pi and each subscription for `openrouter`.
- `pick` keeps the runnable families of each slug and takes the one at the family number, modulo their count.
- When the line of the owner gives nothing, `resolve` runs `pick` on the default line of the role.
- `main` prints the model, a tab and the effort for the first entry, or for each entry with `--all`, and exits with 1 when the list is empty.

#### SDD-13.14 The decision log helper
<!-- id: SDD-13.14 | implements: SRS-SK-37 | code: skills/show-me-your-work/scripts/log.sh | tests: tests/test_decision_log.py -->

- `skills/show-me-your-work/scripts/log.sh` takes six arguments, makes the folder of the log file, and appends the header line when the file is empty and then one row, each with `>>`.
- The function `clean` replaces each tab, line feed and carriage return with a space and puts a quote mark before a first character that starts a formula.
- The time stamp comes from `date -u`.
- `tests/test_decision_log.py` runs the helper with a tab, a line break and formula characters in the cells, on a log that exists, and with a wrong count of arguments.

#### SDD-13.15 The plan check and the worktree audit
<!-- id: SDD-13.15 | implements: SRS-SK-38, SRS-SK-39 | code: skills/raspy/scripts/check-plan.mjs, skills/raspy/scripts/worktree-audit.sh | tests: tests/test_raspy_scripts.py -->

- Both scripts belong to the engineering mode and run with no install step.
- `check-plan.mjs` reads the plan that its argument names, skips the front matter, collects each fault in a list, prints the summary lines on standard output and the faults on the error stream, and exits with 1 when the list is not empty and with 2 when no file is given.
- `worktree-audit.sh` reads `git worktree list`, and for each linked worktree it reads the size, the last commit, the status, the remote branch and the pull request state through `gh`, then prints one tab-separated row, sorted by size.
- The file time and the date come from the GNU form of `stat` and `date` first and from the BSD form second.
- It looks for the last chat in the session records of Claude Code (`~/.claude/projects/`), and it compares each head with `origin/main`.
- The script runs `git fetch origin main` and removes only its own temporary file.
- `tests/test_raspy_scripts.py` runs the plan check on a good plan, on a plan with a missing block and on a plan with faults of form, and runs the audit with a fake `gh` and a bare origin on one clean, one changed and one open pull request worktree, and with a session record that names the clean worktree.
- A test with one session record proves the last chat column.

