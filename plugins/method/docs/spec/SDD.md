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

#### SDD-13.6 The port and its check
<!-- id: SDD-13.6 | implements: SRS-SK-12, SRS-SK-13, SRS-SK-15, SRS-SK-16, SRS-SK-17, SRS-SK-41, SRS-SK-47 | code: bin/pstack-port#build, bin/pstack-port#adapt, bin/pstack-port#same, bin/pstack-port#main, bin/pstack-port#PARKED, bin/pstack-port#RENAMED, bin/pstack-port#MARKDOWN_SUBS, bin/pstack-port#MODEL_SUBS, bin/pstack-port#NOTE, bin/pstack-port#LEFT_OUT, bin/pstack-port#other_skills, ported.txt, NOTICE, bin/pstack-port#CODEX_POLICY, bin/pstack-port#FLAG | tests: tests/test_pstack_port.py -->

- `build` copies each folder of `vendor/pstack/skills` that holds a `SKILL.md` into a target folder, except the names of `PARKED`, with the new name of `RENAMED`, then copies the overlay of that skill over it and removes each path that `LEFT_OUT` lists for the skill.
- `adapt` applies `MARKDOWN_SUBS` and `MODEL_SUBS` to each Markdown file of the skill, writes the folder name and a fixed description (`DESCRIPTIONS`) into the front matter, and inserts the line `NOTE` below it. When the front matter has `FLAG`, it writes `CODEX_POLICY` (`agents/openai.yaml`, the policy that turns off the implicit start in Codex), and it stops when the vendor copy or an overlay already holds that file.
- `main` always builds into a temporary folder.
- With `--check` it compares each built skill with `skills/<name>` through `same`, a full comparison of the two trees, compares the listing `ported.txt`, and exits with 1 and the names when one differs.
- With no option it stops when a folder that the previous listing does not hold has a new name, or when a skill of a different plugin of the tree has that name (`other_skills`); then it removes each folder of the previous and the new listing, copies the built skills and writes the listing.
- `vendor/pstack/UPSTREAM` and `vendor/pstack/LICENSE` hold the source, the commit and the license, `NOTICE` holds the license text for each copy of the built skills, and the port writes nothing below `vendor/`.

#### SDD-13.7 The overlays of the port
<!-- id: SDD-13.7 | implements: SRS-SK-14, SRS-SK-48 | code: bin/pstack-port#OVERLAYS, bin/pstack-port#ADAPTED, bin/pstack-port#build, overlays/poteto-mode/scripts/worktree-audit.sh, overlays/poteto-mode/scripts/package.json | tests: tests/test_pstack_port.py -->

- `OVERLAYS` is the folder `overlays` of the plugin; a folder in it has the vendor name of the skill (`poteto-mode`, `setup-pstack`) and the same file paths as the vendor skill.
- `build` copies it over the copy of the vendor skill, so a file of the overlay replaces the file of the same path and each other file stays.
- `adapt` adds the sentence `ADAPTED` to the platform line of a skill that has an overlay.
- The overlays of `unslop` and `typescript-best-practices` are the vendor `SKILL.md` with no line `disable-model-invocation: true`, so the model starts each one when it fits, and the port writes no Codex setting for them.
- The overlay of `setup-pstack` adds the line `disable-model-invocation: true`, so the model setup starts only on the word of the owner, and the port writes its Codex setting.
- The overlay of the front door skill holds seven playbooks, `scripts/worktree-audit.sh` and `scripts/package.json`.
- The audit script differs from the vendor script in two lines: the file time and the date come from the GNU form of `stat` and `date` first and from the BSD form second; it is the source of `skills/raspy/scripts/worktree-audit.sh`.
- The package file keeps the dependencies of the vendor file, so the lock file stays valid, and has no script that names the left-out watcher.

#### SDD-13.8 The model file and its lines
<!-- id: SDD-13.8 | implements: SRS-SK-21, SRS-SK-22, SRS-SK-24, SRS-SK-25 | code: bin/pstack-model#DEFAULTS, bin/pstack-model#SYSTEM, bin/pstack-model#files, bin/pstack-model#parse, bin/pstack-model#load, bin/pstack-model#main | tests: tests/test_pstack_model.py, tests/test_pstack_port.py -->

- `DEFAULTS` is the default model file as text: four `tier` lines and one line for each role. The start lines name the three general roles (`assistant start`, `ops start`, `engineer start`); a machine that gives a role its own name states the line of that name in its file.
- `files` gives the two files in force, lowest first: the machine file `/etc/dev-platform/pstack-models.md` (`SYSTEM`) and the user file `~/.config/dev-platform/pstack-models.md`; the variables `DEV_PLATFORM_PSTACK_SYSTEM` and `DEV_PLATFORM_PSTACK_MODELS` replace the two paths for a test.
- `parse` reads `key: value` lines into tiers and roles, skips empty lines and comments, and prints each other line with its file and number on the error stream.
- `load` starts from the defaults, updates the tiers and the roles from each file, and keeps the origin of each line.
- `main` prints the defaults for `defaults`, each line with its origin for `show`, and one origin for `source`.

#### SDD-13.9 The resolution of a role to a model
<!-- id: SDD-13.9 | implements: SRS-SK-18, SRS-SK-19, SRS-SK-20, SRS-SK-23, SRS-SK-26 | code: bin/pstack-model#resolve, bin/pstack-model#expand, bin/pstack-model#split_effort, bin/pstack-model#runnable, bin/pstack-model#pick, bin/pstack-model#EFFORTS, bin/pstack-model#ALIASES, bin/pstack-model#RUNTIMES | tests: tests/test_pstack_model.py, tests/test_pstack_port.py -->

- `resolve` takes the slugs of the role line, or the given text as one slug.
- `expand` turns a slug into the families of its tier, the family number and the effort: `split_effort` cuts the last hyphen part when it is in `EFFORTS`, the part after a dot is the number, and a word of `ALIASES` gives the one family `inherit`.
- `runnable` maps one family to the name that the runtime uses, or to nothing: it drops the `codex:` prefix for Codex, writes `openrouter/<maker>/<model>` and `openai-codex/<model>` for Pi, and refuses a bare Claude family for Pi and each subscription for `openrouter`.
- `pick` keeps the runnable families of each slug and takes the one at the family number, modulo their count.
- When the line of the owner gives nothing, `resolve` runs `pick` on the default line of the role.
- `main` prints the model, a tab and the effort for the first entry, or for each entry with `--all`, and exits with 1 when the list is empty.

#### SDD-13.14 The decision log helper
<!-- id: SDD-13.14 | implements: SRS-SK-37 | code: skills/show-me-your-work/scripts/log.sh | tests: tests/test_decision_log.py -->

- `skills/show-me-your-work/scripts/log.sh` is a byte copy of the vendor script.
- It takes six arguments, makes the folder of the log file, and appends the header line when the file is empty and then one row, each with `>>`.
- The function `clean` replaces each tab, line feed and carriage return with a space and puts a quote mark before a first character that starts a formula.
- The time stamp comes from `date -u`.
- `tests/test_decision_log.py` runs the helper with a tab, a line break and formula characters in the cells, on a log that exists, and with a wrong count of arguments.

#### SDD-13.15 The plan check and the worktree audit
<!-- id: SDD-13.15 | implements: SRS-SK-38, SRS-SK-39 | code: overlays/poteto-mode/scripts/worktree-audit.sh, skills/raspy/scripts/check-plan.mjs, skills/raspy/scripts/worktree-audit.sh | tests: tests/test_raspy_scripts.py -->

- Both scripts belong to the engineering mode and run with no install step.
- `check-plan.mjs` is a byte copy of the vendor script: it reads the plan that its argument names, skips the front matter, collects each fault in a list, prints the summary lines on standard output and the faults on the error stream, and exits with 1 when the list is not empty and with 2 when no file is given.
- `worktree-audit.sh` comes from the overlay of the port.
- It reads `git worktree list`, and for each linked worktree it reads the size, the last commit, the status, the remote branch and the pull request state through `gh`, then prints one tab-separated row, sorted by size.
- It looks for the last chat in the transcript folder of the vendor's client (`~/.cursor/projects/`), not in the transcript folders that the platform map names, and it compares each head with `origin/main`.
- The script runs `git fetch origin main` and removes only its own temporary file.
- `tests/test_raspy_scripts.py` runs the plan check on a good plan, on a plan with a missing block and on a plan with faults of form, and runs both copies of the audit with a fake `gh` and a bare origin on one clean, one changed and one open pull request worktree.
- No test proves the last chat column, which reads the transcript folder of the vendor's client.

#### SDD-13.16 The orchestration store and its command
<!-- id: SDD-13.16 | implements: SRS-SK-40 | code: skills/raspy/scripts/orch/orch.ts#main, skills/raspy/scripts/orch/store.ts#openStore, skills/raspy/scripts/orch/store.ts#Store, skills/raspy/scripts/bootstrap.ts#ensureDependenciesInstalled | tests: skills/raspy/scripts/orch/orch.test.ts -->

- `orch/orch.ts` and `orch/store.ts` are byte copies of the vendor code.
- `orch.ts` first calls `ensureDependenciesInstalled` of `bootstrap.ts`, which runs `bun install --frozen-lockfile` in the scripts folder when the installed packages do not match the hash of `package.json` and `bun.lock`, and then starts the command again.
- `main` builds the commands `init`, `unit`, `ledger`, `inbox`, `gate`, `frontier`, `standing` and `status`, and maps a not-found error to 2 and each other error to 1.
- `openStore` returns the `Store` of one folder (`--store` or `ORCH_STORE`): `units.tsv`, `ledger.tsv`, one file for each inbox pointer, `gates.md`, `preferences.md`, `frontier.json` and `status.md`.
- A write first takes the lock file `.orch.lock`; a lock of a dead process is replaced, and a lock of a live process only with `--force`.
- `orch.test.ts` is the vendor test of the two files.
