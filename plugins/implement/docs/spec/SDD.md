# Software Design Description

How the loop plugin is built to meet each requirement of [SRS.md](SRS.md), item by item, with the code and tests that carry it.

## Document control

| Field               | Value |
| ------------------- | ----- |
| Product             | loop, a plugin of raspy |
| Scope               | The design of each area of the SRS that the plugin carries, with one chapter for each section or group of sections. |
| Authority           | This document decides how the plugin is built in its scope. Where code and this document disagree, one is wrong; say which. |
| Companion documents | [SRS.md](SRS.md) states what the plugin must do. |
| Change control      | A change of the design edits the exact lines in the same commit as the code. Git records the change. |

## Conventions

- Each item is a `#### SDD-<section>.<n> Title` heading.
- A trace comment follows it: `<!-- id: SDD-x.y | implements: XX-nn | code: path#Symbol | tests: path or none -->`.
- A cited item is never renumbered; new items are appended. A number that is absent is an item of a part that is not in this plugin.
- The paths are paths of the plugin. A path of a different part is not named; the text of an item can still name that part.
- This document adds no behavior. A behavior that no SRS item requires goes to the SRS first.

## 3. Specification writes

A second module, `lib/ai_ecosystem/specwrite.py`, holds the commands that explain and change a specification. `spectree.main` gives it each of its command names. It uses the tree that the compiler builds: the items, their line spans and their links. It works on the checkout of the folder where the command runs, so a session in a worktree changes its own worktree.

#### SDD-3.9 The rig profile
<!-- id: SDD-3.9 | implements: SC-23, PJ-01 | code: lib/raspy_implement/forge.py#resolved, lib/raspy_implement/forge.py#record_repository, lib/raspy_implement/forge.py#load_profile, lib/raspy_implement/forge.py#cmd_init | tests: tests/test_forge.py -->

- The profile of a rig is one file in the rig folder, read by `forge.load_profile`.
- `resolved` fills what the project record holds, so that the profile does not state it a second time.
- The field `project` names a record, and `record_repository` takes its one repository with a remote, or the one that the field `repository` names.
- From that repository come the remote, the worker slots where `workers.limit` is null, and the check command where `commands.full` is null.
- A value of the profile wins; a `repo` that differs from the record is refused.
- With no project, the slots come from the registry line of `repo`.
- The field `kind` is one of the names of `KINDS` and gives the worker runtime; a profile that states a runtime of a different kind is refused, and a profile with a runtime only gets its kind from it.
- `cmd_init` proposes a profile that names the project (`record_at` finds the record of the checkout) and leaves each value of the record empty.

#### SDD-3.10 The side folder of a ghost project
<!-- id: SDD-3.10 | implements: PJ-10 | code: skills/implement/scripts/implement.sh, lib/raspy_implement/forge.py#task_home | tests: tests/test_forge.py -->

- A repository of a record can hold `spec_root`.
- `load_config` makes it an absolute path and refuses a path that is no folder or that is not the top folder of its Git repository.
- `load_repo` keeps two folders: `root`, the checkout or the worktree of the compiler, where `resolve_paths` looks for the code paths and the test paths, and `spec_root`, which is the side folder or else `root`; each parser, the capability catalogue, the top document and `touched_lines` read `spec_root`.
- In the write commands, `propose` writes the trial and the proposal to `spec_root`, so `confirm`, the journal and the open list belong to the side folder.
- `config_of` finds the record from the checkout and from the side folder.
- `spec_paths` gives the specification paths only for the repository of the side folder, so the commit hook and the guard act there and a file of the foreign repository is free.
- `spec_home` gives the side folder to `open` when it runs in the checkout.
- The tasks use the same folder.
- `projectrecord.registry_line` writes `tracker=side` with the registry field `side=`, the absolute path of `spec_root`, and refuses the tracker with no side folder.
- In the loop, `side_mode` is a local mode:
  - `tasks_dir` and `tasks_ref` give the side folder and its HEAD to the task reader in place of the checkout and the base branch
  - the brief of a worker names the task file by its full path
  - `side_done` moves the task file to the done folder and commits only that move in the side folder after the fold commit
- The forge reads the same place through `task_home`.

#### SDD-3.17 The adoption skill
<!-- id: SDD-3.17 | implements: SRS-PJ-15, SRS-PJ-16, SRS-PJ-17, SRS-PJ-18, SRS-PJ-19, SRS-PJ-20 | code: skills/adopt-repo/SKILL.md, skills/adopt-repo/AGENTS.template.md | tests: tests/test_adopt_skill.py -->

- `skills/adopt-repo/SKILL.md` is the skill. It is in this plugin because this plugin can use each other plugin: the skill starts `raspy-project` (rules), `raspy-spec` (spec), `ai-session` (sessions) and `raspy-forge init` (this plugin).
- Its front matter has the flag that stops a start by the model, as `new-repo` has: only the owner starts an adoption.
- The text is one procedure: examine (`raspy-project examine PATH --json`), stop on a live session, page, record (`raspy-project connect` or `raspy-project set`, each with the reasons, then `raspy-project sync --write`), specification (`raspy-spec start`, then `raspy-spec add` for one accepted section at a time), instruction file, page.
- At tier 4, and where the owner says that the repository is not ours, the record step uses `raspy-project connect --ghost`, and the skill leaves out the instruction file.
- The skill holds no list of the settings: the output of `raspy-project examine` is the list, so a new setting of the record needs no change of the skill.
- The instruction file is `AGENTS.md`, and `CLAUDE.md` holds the one line that imports it, as the templates of `new-repo` do. The skill has its own short template, `skills/adopt-repo/AGENTS.template.md`, with the parts for the commands, the boundaries and the facts, and with the line that names `raspy-project brief`.
- The page is `~/inbox/<date>-<project>-adopt.html`, in the form of the output format rule of the session entry.
- `tests/test_adopt_skill.py` reads the skill file: the front matter, the order of the steps, and that each command that the text names is a command of a plugin.

## 4. Source control

#### SDD-4.1 The tier record of a repository
<!-- id: SDD-4.1 | implements: SRS-SC-01, SRS-SC-29, SRS-SC-35, SRS-SC-36, SRS-SC-37, SRS-SC-43 | code: skills/implement/scripts/implement.sh | tests: tests/test_new_repo.py -->

- `tiers.py` is the one reader of the registry for the loop, the hooks, the guard, the wrapper, the launcher and the project catalog.
- `parse_line` reads one line: three or four columns and then the pairs of `KEYS`, and it raises an error for an unknown key or value; `read_conf` adds the file and the line number.
- `resolve` takes a path or a repository name, finds the line by the common Git folder (`identity`), and `complete` fills the defaults: the tier (3 where the line states none), the forge from the mode and the remote `origin`, and 2 slots.
- A path with no common Git folder gets the line whose resolved path is the path or a folder above it, the nearest one first.
- A path with no line gets tier 3, or tier 0 where it is no Git checkout.
- `main` prints the record as lines of key and value, as one field or as JSON; the `tier` verb of `implement.sh` starts it before the loop reads its other arguments.
- The file `tests/test_stability.py` also holds `CheckTests` and `GuardTests`, which prove the check and the guard of area GD.

#### SDD-4.2 The tier rule in the agent guidance
<!-- id: SDD-4.2 | implements: SRS-SC-02, SRS-SC-86 | code: templates/AGENTS.md, bin/new-repo | tests: tests/test_new_repo.py -->

- The rule is text, not code.
- The session entry skill (`skills/develop/SKILL.md`) holds the table of the tiers and the rule R1, which tells the agent to find the tier before it changes a file.
- `templates/AGENTS.md` holds the line `Source control tier: @TIER@`, and `bin/new-repo` puts the tier of the new repository in the place of the mark with `sed`.
- In the same way `bin/new-repo` puts the name of `RASPY_OWNER_NAME` (default `The owner`) in the place of `@OWNER_NAME@` in `AGENTS.md`, and at tiers 1, 2 and 4 in the lines of `AGENTS.md` and `CONTRIBUTING.md` that say who lands a goal.
- No code refuses a change of an agent that did not read the tier; the hooks and the guard of area GD apply the tier rules to each push and each commit.

#### SDD-4.3 The GitHub wrapper
<!-- id: SDD-4.3 | implements: SRS-SC-38, SRS-SC-39, SRS-SC-40 | code: skills/implement/scripts/ghx, bin/ghx | tests: tests/test_ghx_command.py -->

- `bin/ghx` is the command of the plugin: it finds the plugin through the link of the command (`readlink -f`) and starts `skills/implement/scripts/ghx`.
- `ghx` takes the repository name and the arguments of one `gh` command.
- It reads the mode from the third column of the registry line with `awk`.
- Before it selects an identity it refuses the owner acts (`pr merge`, `pr ready`, `pr review`, `release create`, `repo delete`, each `api` call) and each argument that sets a repository or a host.
- For `owner` it runs `gh` with the repository added.
- For `bot` it asks `tiers.py` for the tier, refuses tier 3 and tier 4, reads the token of the machine user from the secret store into the environment of that one process, and exits with 4 when the store holds no token.
- `local` and a repository with no line are refused.

#### SDD-4.4 The base of a goal
<!-- id: SDD-4.4 | implements: SRS-SC-41, SRS-SC-42 | code: skills/implement/scripts/implement.sh | tests: none -->

- `base_branch` in `implement.sh` gives the base.
- While a goal is open it reads the file `rig-base` of the ledger, which the start verb wrote.
- Else it takes the base of the tier record; with none, a tier 1 or tier 2 repository (`is_personal`) uses the branch of `origin/HEAD`, and each other case uses `develop`.
- `git check-ref-format` refuses a wrong name.
- `base_tip` gives the local base where the tasks are files, and the base of `origin` where they are issues.

#### SDD-4.5 The start of a goal
<!-- id: SDD-4.5 | implements: SRS-SC-03, SRS-SC-30, SRS-SC-44, SRS-SC-45 | code: skills/implement/scripts/implement.sh | tests: none -->

- The verb `start` of `implement.sh` refuses when the ledger has an open goal (the file `rig-branch`), when the name does not match the pattern of type and slug, and when a local branch has the name.
- It fetches the base where the tasks are issues, and runs `git worktree add -b` to cut the goal branch from `base_tip` into the folder `rig-<type>-<slug>` below `.claude/worktrees`.
- It writes `rig-branch` and `rig-base`, writes the steer `pause` where no steer exists, and prints the plan.
- A closed ledger of the same name moves to a numbered folder.
- The verb does not read the tier, so a tier 1 goal gets a branch as each other goal.
- `loop_argv` of the workspace command examines the name before it starts the loop.

#### SDD-4.6 The worker slots
<!-- id: SDD-4.6 | implements: SRS-SC-04, SRS-SC-31, SRS-SC-46 | code: skills/implement/scripts/implement.sh | tests: none -->

- `free_slot` in `implement.sh` gives the first folder from `slot-1` to `slot-S` below `.claude/worktrees` that has no `.worker-issue` file; S is the variable `LOOP_SLOTS` or the setting `slots`.
- `prepare_slot` makes the worktree with `git worktree add --detach` the first time, and after that it runs `git checkout -f --detach` at the goal branch and `git clean -fdx`.
- With `large=1` it runs `git sparse-checkout set --cone` with the folders that `scope_dirs` takes from the scope.
- `slot_head` gives the commit of the detached head of a slot.
- `release_slot` removes the `.worker-*` files of the slot, so the folder stays for the next task.
- `dispatch` writes the task number into `.worker-issue`.

#### SDD-4.7 The plan of a goal
<!-- id: SDD-4.7 | implements: SRS-SC-47, SRS-SC-48, SRS-SC-49 | code: skills/implement/scripts/implement-sense.sh, skills/implement/scripts/implement.sh | tests: none -->

- `sense` in `implement.sh` writes the exclusions (the folded tasks and the tasks with a worker) to a file and starts `implement-sense.sh`.
- That script reads the open issues, the closed issues and the open pull requests with `gh`, or the task files through `implement-tasks.py` for a repository with file tasks.
- `jq` takes the `Scope:` line and the `Depends on:` line from each body.
- The script goes through the tasks with the label `sprint-ready` in order, and it skips a task in review, an excluded task, a task with a missing line, a task with an open dependency, a task whose scope is a prefix of a selected scope or the reverse, and each task over the limit.
- It prints the plan and writes it to `plan.md` of the ledger.
- `select_from_plan` then applies the words `only` and `skip` of the go verb to the selected numbers.

#### SDD-4.8 The gate and the dispatch
<!-- id: SDD-4.8 | implements: SRS-SC-50, SRS-SC-51, SRS-SC-52, SRS-SC-53, SRS-SC-54, SRS-SC-55 | code: skills/implement/scripts/implement.sh, skills/implement/scripts/worker-run.py#running_workers | tests: none -->

- The verbs `go`, `tick` and `resume` take the lock with `mkdir` of `dispatch-lock` in the ledger and remove it at exit.
- `verify_loop_account` asks `ai-account resolve` for one account and returns 2 on a refusal, before a change.
- `owner_present` accepts a terminal on the input or one of the three values `term`, `desk` and `phone` of the portal variable.
- `go` writes the steer and dispatches; `tick` dispatches only where the steer file starts with `go`, and else it prints `NO_REPLY`.
- `dispatch` stops at `LOOP_CAP` live workers (`running_workers`) and at the last free slot, prepares the slot, writes `.worker-brief.md` and calls `launch_worker`.
- `launch_worker` starts the worker of the runtime: a headless run under the supervisor, a seat of a team, a Pi run, or nothing for a start by hand (SC-24; areas LP and TM).

#### SDD-4.9 The worker supervisor
<!-- id: SDD-4.9 | implements: SRS-SC-56, SRS-SC-57, SRS-SC-58, SRS-SC-59, SRS-SC-60 | code: skills/implement/scripts/worker-run.py#main, skills/implement/scripts/worker-run.py#process_identity, skills/implement/scripts/worker-run.py#common_dir, skills/implement/scripts/worker-run.py#running_workers, skills/implement/scripts/implement.sh | tests: none -->

- `launch_worker` in `implement.sh` starts `worker-run.py` through a small Python starter with `start_new_session`, writes the process number of the supervisor to `<N>.pid` and sends the output to `<N>.log`.
- `main` of `worker-run.py` writes an identity record (`process_identity`: the process, its start time, its folder, the hash of its command), builds the environment from a fixed list of names and the names of `RASPY_ENV_PASS`, and starts the worker command in a new session.
- At the time limit or a signal it sends TERM to the process group, waits 5 seconds and sends the signal that a process cannot catch.
- It always writes `<N>.exit` with the exit code, the reason and the seconds.
- `running_workers` prints a task only where the `.pid` file has no `.exit` file, the command of the process is the supervisor of that exit file, and `common_dir` of its folder is the repository; a record that differs ends the dispatch.

#### SDD-4.10 Resume and drop of a task
<!-- id: SDD-4.10 | implements: SRS-SC-61, SRS-SC-62 | code: skills/implement/scripts/implement.sh | tests: none -->

- The verb `resume` of `implement.sh` finds the slot with `worker_wt_of` and skips a task with a live worker, with `.worker-pr.md`, with `.worker-blocked.md` or with no brief.
- It reads the task again, writes the present scope line into the brief, keeps the old log under a new name and calls `launch_worker`, which starts a new conversation.
- The verb `drop` refuses a live worker and a task with a seat record; it calls `release_slot` and deletes the branch of an old worker worktree where one exists.

#### SDD-4.11 The status, the state and the cycle report
<!-- id: SDD-4.11 | implements: SRS-SC-63, SRS-SC-64 | code: skills/implement/scripts/implement.sh, skills/implement/scripts/implement-collect.sh, skills/implement/scripts/implement-sense.sh | tests: tests/test_time_zone.py -->

- `worker_rows` in `implement.sh` makes one row for each slot with a task: the task, the slot, the count of commits ahead of the goal branch, the state and the team of its seat.
- The state is `blocked` with `.worker-blocked.md`, `running` with a live supervisor, `ready for review` with `.worker-pr.md`, `no commits`, else `working`.
- The verb `status` prints these rows with the steer, the goal branch, `folded.tsv` and the pull request; the verb `state` gives the same values to `jq` and prints one JSON object.
- `implement.sh`, `implement-sense.sh` and `implement-collect.sh` write the day and the times of `STATUS`, `GO` and `TICK` in the zone that `RASPY_TIME_ZONE` names; the default is `Etc/UTC`.
- The verb `collect` counts the selected tasks of the plan and the started workers and starts `implement-collect.sh`.
- That script reads the slots and the ledger, asks `check-once.sh --status` for each ready result, reads the pull request with `gh` where one exists, and writes `cycle.md`.

#### SDD-4.12 The fold of a task
<!-- id: SDD-4.12 | implements: SRS-SC-07, SRS-SC-32, SRS-SC-65, SRS-SC-66 | code: skills/implement/scripts/implement.sh | tests: none -->

- The verb `fold` of `implement.sh` needs a clean goal worktree.
- For each task it takes the commit of the slot (`slot_head`) and goes through the refusals in order: no commit, a live worker, `.worker-blocked.md`, a seat that is still attached (it calls `ol-workspace remove-worker` where the ledger names the team), managed context in the diff, uncommitted changes, a `.worker-*` file in the diff.
- Then come the specification rules: `spec-guard.py` of area LP where the registry sets the domains layout or frozen decisions, and for a task with no `spec` label a `git diff -U0` of the specification, decision and task folders in which only trace comment lines and lock lines are permitted.
- A small Python step compares each changed path with the prefixes of the `Scope:` line.
- `git merge --squash` and one `git commit -F` make the commit in the goal worktree; a conflict is undone with `git reset --hard`.
- The fold appends a row to `folded.tsv`, keeps the text of the worker as `folded-<N>.md` and calls `release_slot`.

#### SDD-4.13 The fold of a cloud branch
<!-- id: SDD-4.13 | implements: SRS-SC-15, SRS-SC-34 | code: skills/implement/scripts/implement.sh | tests: none -->

- `fold N --from <branch>` in `implement.sh` takes one task number.
- It refuses each pair of tier and forge that is not tier 2 or tier 3 with `github`, examines the branch name, runs `git fetch origin` for the branch and takes `FETCH_HEAD` as the commit.
- The commit then goes through the same refusals and the same squash commit as a slot result.
- After the commit it runs `git push origin --delete` for the branch and says so, or it names the branch for the owner when the delete fails.

#### SDD-4.14 The owner acts of the loop
<!-- id: SDD-4.14 | implements: SRS-SC-67 | code: skills/implement/scripts/implement.sh | tests: tests/test_goal_without_fold.py -->

- `owner_terminal` in `implement.sh` returns when the input and the output are a terminal.
- It also returns when `owner_approved` succeeds: that function returns false when the variable `CLAUDECODE` is not 1; else it reads the goal branch and its tip commit and runs `approval.py take` of the plugin rules with the verb, the repository and the tip. After a take it sets `RASPY_LOOP_APPROVED`, so that the close inside a land passes with the same record.
- It also returns for `close --push` with no `--ready` at tier 1 or tier 2, and for `tidy` where the portal variable is `unit` and `RASPY_LOOP_TIDY_UNIT` is 1.
- Else it prints one line and exits with 4.
- The verbs `finish`, `tidy --apply`, `land` at tiers 2 to 4, and `close` with `--push`, `--ready` or `--merge` call it before a change.

#### SDD-4.15 The close and the end of a goal
<!-- id: SDD-4.15 | implements: SRS-SC-73, SRS-SC-74, SRS-SC-75, SRS-SC-76, SRS-SC-77 | code: skills/implement/scripts/implement.sh, skills/implement/scripts/ghx | tests: none -->

- The verb `close` of `implement.sh` needs a row in `folded.tsv` and a clean goal worktree.
- It runs `check-once.sh` in the goal worktree and stops with exit code 1 on a failure.
- It builds `pr.md` from the sections of each `folded-<N>.md` and one `Closes #N` line for each task; where `is_personal` is 0 it looks for the pattern `ATTRIBUTION` in these texts and stops on a match.
- With `--merge` (file tasks) it runs `git merge --no-ff` in the checkout on the base, moves the task files with `implement-tasks.py to-move`, and calls `end_rig`.
- With `--push` it pushes the goal branch and calls `ghx pr create --draft`, or `ghx pr edit` where the file `pr-url` exists.
- `end_rig` removes the goal worktree and the check folder and the marker of a forge, deletes the branch, and writes `last-rig` and the steer `pause`; `finish` does the same after `gh pr view` shows the state MERGED, and it closes the folded issues through `ghx`.

#### SDD-4.16 The land by tier
<!-- id: SDD-4.16 | implements: SRS-SC-09, SRS-SC-68, SRS-SC-69, SRS-SC-70, SRS-SC-71, SRS-SC-72 | code: skills/implement/scripts/implement.sh | tests: none -->

- The verb `land` of `implement.sh` reads the tier of the record.
- Tier 0 exits with 2, tier 1 goes on with no terminal, and tiers 2 to 4 call `owner_terminal`.
- Tier 3 with the forge `github` becomes `close --push`; each other case runs `close` first for the check and `pr.md`.
- Tier 3 and tier 4 then run `git push -u origin` for the goal branch only and record `pushed-as`.
- Tiers 1 and 2 find the worktree that holds the base: there they run `git merge --ff-only`, or `git merge --no-ff` with `pr.md` when the base moved; with no such worktree they move the ref with `git update-ref` when it is a fast-forward.
- They push the base with `RASPY_LOOP_LAND=1`, which the push hook of area GD reads, and call `end_rig`.

#### SDD-4.17 The tidy of refs and worktrees
<!-- id: SDD-4.17 | implements: SRS-SC-78, SRS-SC-79, SRS-SC-80, SRS-SC-81, SRS-SC-82 | code: skills/implement/scripts/implement.sh | tests: none -->

- The verb `tidy` of `implement.sh` fetches `origin` with `--prune` where the tasks are issues or the forge is `bare`.
- `protected` holds the names `main` and `develop`, the base, the open goal branch, each name of the setting `keep` and each head of an open pull request (`gh pr list`).
- The verb lists:
  - the remote branches that are ancestors of the remote base
  - the worktrees that are clean, are not in `live_worktrees` (the folders of the running `claude` processes) and have a merged branch or a detached head
  - the local branches that are merged and not checked out in a kept worktree
- The folders `rig-*`, `slot-N` and `forge-check` are never listed.
- With `--apply` it runs `git bundle create` and `git bundle verify` in the folder `tidy-<date>` of the ledger, then deletes the remote branches, removes the worktrees, deletes the local branches and prints the counts.

#### SDD-4.18 The daily tidy timer
<!-- id: SDD-4.18 | implements: SRS-SC-13, SRS-SC-33 | code: skills/implement/scripts/tidy-all.sh, systemd/, skills/implement/scripts/implement.sh | tests: none -->

- `systemd/raspy-implement-tidy.timer` starts `raspy-implement-tidy.service` each day at 04:30 with a random delay of up to 15 minutes, and a missed run starts at the next boot.
- The service runs `tidy-all.sh` of the release.
- That script reads the first column of each line of the registry and runs `implement.sh tidy <repo> --apply` with the portal variable `unit` and `RASPY_LOOP_TIDY_UNIT=1`, which `owner_terminal` accepts in place of a terminal.
- It goes on after a failure and exits with 1 when one repository failed.
- The owner links the two unit files by hand (`systemd/README.md`); the release does not install them.
- The tidy has no age rule, and the requirement asks for none: the rule of the tidy decides what leaves.
- `tests/test_stability.py` runs `tidy-all.sh` with the real `implement.sh` and no terminal, and proves the removal of a merged branch and a clean merged worktree after the bundle, the need for both unit variables, the run of the next repository after a failure, and the timer and service files.
- No test runs the systemd timer.

#### SDD-4.19 The new repository command
<!-- id: SDD-4.19 | implements: SRS-SC-83, SRS-SC-84, SRS-SC-85, SRS-SC-86, SRS-SC-87, SRS-SC-88 | code: bin/new-repo, templates/, github/rulesets/main.json, github/rulesets/develop.json | tests: tests/test_new_repo.py -->

- `bin/new-repo` finds the release through the link of the command (`readlink -f`), so the installed link finds `templates/`.
- It refuses a folder that is not empty, copies the templates, writes the login into the code owners file and the tier into `AGENTS.md`, and for a tier that is not 3 it puts `main` in the place of `develop` in the policy, the workflows, the Dependabot file and the hygiene check with `sed`.
- Its last message names the engineering role by the name of this machine: `raspy_rules/roles.py engineer` of the plugin rules, with a capital first letter.
- It puts the zone of `RASPY_TIME_ZONE` (default `Etc/UTC`) in the place of `@TIME_ZONE@` in the Dependabot file.
- It writes `.gitignore`, `README.md` and one hygiene test, runs `git init -b main`, makes the first commit and the annotated tag `v0.1.0`, makes `develop` at tier 3, and runs the version script as a proof.
- With `--github` it runs `gh repo create`, pushes the branches, sets the default branch and the merge settings, and posts `github/rulesets/main.json` (and `develop.json` at tier 3).
- With `--register` it appends one line to the registry unless the name is there; else it prints the line.

#### SDD-4.20 The checks of a new repository
<!-- id: SDD-4.20 | implements: SRS-SC-89, SRS-SC-90 | code: templates/scripts/check, templates/scripts/checks/hygiene.py#check_hygiene, templates/scripts/checks/hygiene.py#check_message, templates/scripts/checks/hygiene.py#check_diff, templates/scripts/version.py#derive, templates/scripts/version.py#branch_slug | tests: tests/test_new_repo.py -->

- `templates/scripts/check` is the check of a new repository: it runs `hygiene.py`, `version.py`, the task check `tasks.py` (area LP) and then `scripts/check-local` where the project has one.
- `check_hygiene` takes the commits after the base (the merge base with the remote base branch, else the parent commit).
- `check_message` examines the form of the subject, a co-author trailer that names a tool and a generated-with line, and `check_diff` looks for the tool names in each added line below the source and document folders.
- `derive` in `version.py` reads the nearest tag of the form `vX.Y.Z` with `git describe` and makes the version from the tag, the branch slug, the distance and the short commit.
- `tests/test_consolidation.py` loads the template `hygiene.py` and runs it on a real history; its class `StopHookTests` proves the stop check of area GD.

#### SDD-4.23 The loop bridge of the workspace command
<!-- id: SDD-4.23 | implements: SRS-SC-95 | code: skills/implement/scripts/implement.sh | tests: none -->

- `loop_argv` builds the argument list for `implement.sh` from a project of the catalog.
- It refuses a project with `loop_enabled` false or with no checkout, a verb outside `VERBS`, a start with no valid goal branch name, and each selector that is not `only` or `skip` with positive numbers after the go verb.
- `main` runs the list with `subprocess.run` and no shell, and it sets the registry variable to the registry that the catalog read; with `--dry-run` it prints the list.
- The menu (`bin/ai`) and the goal forge start the same `implement.sh`, so the ledger, the lock and the steer are shared.

## 5. Guards and checks

#### SDD-5.12 The pre-push hook and the global hooks path
<!-- id: SDD-5.12 | implements: SRS-SC-11, SRS-GD-01, SRS-GD-02, SRS-GD-24, SRS-GD-25, SRS-GD-26 | code: skills/implement/scripts/implement.sh | tests: none -->

- `hooks/git/pre-push` reads the tier and the off parts from `tiers.py`, then each line of the push from standard input.
- In order it refuses:
  1. a delete of main, master or develop
  2. a target below `refs/heads/wip/`
  3. an update whose old commit is not in the repository or is not an ancestor of the new commit
  4. a push to main, master or develop
  5. at tier 3, a branch that starts with `claude/`, `codex/` or `copilot/`
- The push to a protected ref passes at tier 1 for main and master, and at tiers 1 and 2 when `RASPY_LOOP_LAND` is 1, which the land verb of `skills/implement/scripts/implement.sh` sets for its push.
- `chain` then starts the `pre-push` hook of the repository with the same arguments and the same input.
- `hooks_setting` of `guardrails.py` points the global `core.hooksPath` of a home at `hooks/git` of the release when the home sets none or sets an older release.

#### SDD-5.17 The stop check
<!-- id: SDD-5.17 | implements: SRS-GD-33, SRS-GD-34, SRS-GD-35, SRS-GD-36 | code: lib/raspy_implement/forge.py#marker | tests: tests/test_forge.py -->

- `hooks/stop-check.sh` is the Stop hook of Claude Code; `hooks/claude-settings.hooks.json` names it with a limit of 600 seconds.
- It exits with 0 when the input has `stop_hook_active` true, and it changes to the `cwd` of the input.
- It runs no check when the common Git folder holds `raspy/orchestrated` (`marker` of `forge.py` gives that path, and the loop removes the file at the end of a goal), when the record of the project turns the check off (SDD-3.8), or when no tracked file changed and no commit is ahead of the upstream.
- It also runs no check when `check-once.sh --source` finds no check, so the stop check and `check-once.sh` find the check by one rule (SDD-5.16).
- Else it runs `check-once.sh`: status 0 and status 3 print the last line and let the stop through, and each other status prints the last 30 lines to standard error and exits with 2, which blocks the stop.

#### SDD-5.20 The rules that only guidance carries
<!-- id: SDD-5.20 | implements: SRS-SC-14, SRS-SC-16, SRS-SC-17 | code: skills/implement/scripts/implement.sh | tests: none -->

- Three items have no code of their own.
- For SC-17, rule R5 of `skills/develop/SKILL.md` and the role guidance of the worker seat and of the control seat tell the agent to write commit, pull request and issue text in ASD-STE100; the worker brief in `skills/implement/scripts/implement.sh` gives the same rule, and the overseer guidance gives it for review text.
- For SC-14, `skills/develop/SKILL.md` says that a desktop session uses a `wip/` branch and renames it before a push; the pre-push hook and the push rules of the guard refuse the push.
- For SC-16, `docs/zed.md` gives the Zed settings and three check steps that the owner does by hand on the Mac; the repository holds no Zed settings file.
- `tests/test_guidance_rules.py` reads each of these texts for the exact rule, and reads the read settings and the check steps of `docs/zed.md`.
- No part checks the name of a branch, and the Zed settings on the Mac stay a check by hand.

## 6. Loop and forge

#### SDD-6.1 The task reader of the loop
<!-- id: SDD-6.1 | implements: SRS-TK-07, SRS-LP-04, SRS-LP-05, SRS-LP-06, SRS-LP-07 | code: skills/implement/scripts/implement-tasks.py#main, skills/implement/scripts/implement-tasks.py#files, skills/implement/scripts/implement-tasks.py#collect, skills/implement/scripts/implement-tasks.py#task, skills/implement/scripts/implement-tasks.py#NAME, skills/implement/scripts/implement.sh | tests: tests/test_implement_tasks_json.py, tests/test_forge.py -->

- `implement-tasks.py` gives the tasks of a local project in the shape that the list of GitHub issues has.
- `files` lists the task folder on a Git ref with `git ls-tree`, and `collect` keeps each name that `NAME` accepts: a number with a short name and the Markdown ending, or a number with the JSON ending.
- `main` refuses two files with one number, takes a file in the done folder as closed, and prints the open tasks, the closed numbers, one task or its path.
- `task` reads a Markdown task with `git show`: the first heading is the title, and a ready status gives the label that the plan selects.
- In `implement.sh`, `local_mode` is true for the trackers `files` and `side`; `issue_json` then calls this reader, and the verb `tasks` refuses each other tracker.

#### SDD-6.2 Done by trailer or by the done folder
<!-- id: SDD-6.2 | implements: SRS-TK-05, SRS-LP-02, SRS-LP-06 | code: skills/implement/scripts/implement-tasks.py#trailer_closed, skills/implement/scripts/implement-tasks.py#main, skills/implement/scripts/implement.sh | tests: tests/test_implement_tasks_json.py -->

- `trailer_closed` reads the log of the ref with the trailer format of Git and returns each number of a `Closes:` trailer.
- `main` adds these numbers to the closed set only for a number whose file is a JSON file, so a trailer closes no Markdown task.
- The verb `to-move` prints the path of an open Markdown task and nothing for a JSON task.
- The fold in `implement.sh` writes the two trailers at the end of the message of the squash commit and moves the file that `to-move` names to the done folder in the same commit.
- `close --merge` does the same move for a folded task that is still open on the base.

#### SDD-6.3 New tasks, their numbers and the task check
<!-- id: SDD-6.3 | implements: SRS-LP-08, SRS-LP-09, SRS-LP-10, SRS-LP-11, SRS-TK-13 | code: skills/implement/scripts/implement-tasks.py#next_number, skills/implement/scripts/implement-tasks.py#new, skills/implement/scripts/implement-tasks.py#new_json, skills/implement/scripts/implement-tasks.py#slug, skills/implement/scripts/implement-tasks.py#check, skills/implement/scripts/implement-tasks.py#json_depends, skills/implement/scripts/implement-tasks.py#disk_files, skills/implement/scripts/implement-tasks.py#PLACEHOLDER, skills/implement/scripts/implement.sh | tests: tests/test_implement_tasks_json.py -->

- `next_number` takes the highest number of the task files on the ref and of the files in the checkout, open or done, and adds one.
- `new` writes a Markdown draft with the status, scope and dependency lines; `slug` makes the short name of the file.
- With `LOOP_TASKS=json`, which the verb `tasks new` of `implement.sh` sets from the registry field `tasks`, `new_json` writes the JSON draft with `PLACEHOLDER` lines and needs a goal.
- The verb `tasks` uses the worktree where the command runs when that worktree belongs to the repository.
- `check` reads the files of the checkout with `disk_files`: it reports two files with one number, a Markdown task with no title, status, scope or dependency line, a wrong dependency (`json_depends` for a JSON task), a ready JSON task with a `PLACEHOLDER`, and each problem of the schema check.

#### SDD-6.4 The decision gate of a ready task
<!-- id: SDD-6.4 | implements: SRS-LP-12, SRS-LP-13, SRS-LP-14, SRS-LP-15 | code: skills/implement/scripts/implement-tasks.py#governance, skills/implement/scripts/implement-tasks.py#decision_status, skills/implement/scripts/implement-tasks.py#CITED, skills/implement/scripts/implement-tasks.py#task, skills/implement/scripts/implement-tasks.py#json_task, skills/implement/scripts/implement.sh | tests: none -->

- `governance` returns the reason why a ready task waits, or nothing.
- `implement.sh` exports `LOOP_DECISIONS` from the tier record, with `none` where the record gives no value.
- With `none` or `frozen`, a citation holds nothing, and a governed label (`LOOP_GOVERNED_LABELS`) always waits for the word of the owner.
- With each other value, `CITED` finds each citation (a path below the decisions folder, or a decision line with numbers of four digits) and `decision_status` reads the status line of each decision file on the ref: a cited decision that is absent or not accepted holds the task, and so does a governed label with no citation.
- `task` and `json_task` give a held task the label `waits-on-owner` in place of the ready label, and the task list prints the reason.

#### SDD-6.5 The plan and the dispatch
<!-- id: SDD-6.5 | implements: SRS-TK-06, SRS-LP-04, SRS-LP-16, SRS-LP-17, SRS-LP-18, SRS-LP-19, SRS-LP-20, SRS-LP-21 | code: skills/implement/scripts/implement-sense.sh, skills/implement/scripts/implement.sh | tests: none -->

- `implement-sense.sh` writes the plan.
- It reads the tasks from `implement-tasks.py` or from the GitHub issue list and keeps a task with the ready label and with both the scope line and the dependency line.
- It skips a task with an open dependency (a folded task counts as closed), a task whose scope starts with a selected scope or the reverse, and a task over the cap.
- In `implement.sh`, `go` writes the steer and dispatches the selected tasks, `tick` does the same only while the first word of the steer file is `go`, and `pause` writes `pause`.
- `go`, `tick` and `resume` take a lock folder, and they call `owner_present` and start nothing when the owner is absent.
- `dispatch` stops at `CAP` running workers (`LOOP_CAP`, default 3), skips a task that `worker_wt_of` finds in a slot, and takes a free slot for each other task.

#### SDD-6.6 The worker brief and the check step
<!-- id: SDD-6.6 | implements: SRS-SC-08, SRS-LP-22, SRS-LP-41, SRS-LP-42, SRS-SC-24, SRS-LP-62 | code: skills/implement/scripts/implement.sh | tests: tests/test_forge.py, tests/test_stable_home.py, tests/test_worker_method.py -->

- `dispatch` in `implement.sh` writes `.worker-brief.md` in the slot and the number of the task in `.worker-issue`.
- The brief names the repository, the goal branch, the task, the scope line and the limits, and it says where the task is: the task file in the slot, the task file in the side folder, or the GitHub issue.
- With `decisions=none` or `decisions=frozen` it adds the rule that no file of the decisions folder changes and no `SPEC-AMENDMENTS.md` is added, and with `spec=domains` the rules of that layout.
- `implement.sh` names `check-once.sh` and `tiers.py` of the plugin rules below the stable tree: in a release install (`<root>/releases/<name>` and a link `<root>/current` that resolves to it) the tree is `<root>/current`, so the path in the brief and in the settings of a slot survives the next install.
- `method_text` gives the method lines of the brief, after the line on the writing standard: the labels of the task choose the playbook file of the skill raspy in the plugin method beside the plugin (bug, enhancement or feature, refactor, perf), the writing standard for documentation, three playbooks for a task with no such label, and no playbook for a spec task. With no plugin method it gives no line. The verb `method` prints the lines for a label list.
- Step 4 is the check: with no `LOOP_PROOF` the worker runs `hooks/check-once.sh`, which records the tree that passed; with `LOOP_PROOF`, which `raspy-forge loop` sets, the brief names that proof and forbids the full check and the build.
- The worker ends with `.worker-pr.md` or `.worker-blocked.md`.
- The fold runs no check, and `close` runs `check-once.sh` one time on the head of the goal branch.
- After a batch of a forge that tree has a pass record (SDD-6.18), so `close` and `land` start no second check.

#### SDD-6.7 The specification guard of the fold
<!-- id: SDD-6.7 | implements: SRS-SC-19, SRS-SC-28, SRS-LP-23, SRS-LP-24 | code: skills/implement/scripts/spec-guard.py#main, skills/implement/scripts/spec-guard.py#domain_problems, skills/implement/scripts/spec-guard.py#owner_of, skills/implement/scripts/spec-guard.py#MARKER, skills/implement/scripts/implement.sh, skills/implement/scripts/spec-guard.py#record_problems, skills/implement/scripts/spec-guard.py#vocab_of, skills/implement/scripts/spec-guard.py#cited | tests: tests/test_fold_spec_guard.py -->

- The fold in `implement.sh` calls `spec-guard.py` where the tier record has `spec=domains` or a `decisions` value that is not `open`, with the body of the task on standard input.
- `main` takes the changed paths between the merge base and the commit of the worker.
- With `none` or `frozen`, `record_problems` reports each path below the decisions folder and each added `SPEC-AMENDMENTS.md`, for a spec task also, and names the value in each line.
- `domain_problems` runs for a task with no spec label where the layout is domains: it reads the diff of each domain file with no context, finds the item of each changed line with `owner_of`, and reports a line that is no `MARKER` line and a marker of an item that the body does not cite.
- For the layout single, `implement.sh` itself refuses a task with no spec label that changes more than a trace comment or a lock line below the specification, decisions and task folders.
- `vocab_of` reads the names of the tree of the commit; `HEADING`, `DOMAIN_FILE` and `cited` use those names, and `--names` gives `implement.sh` the two domain file names for the brief of a worker.

#### SDD-6.9 The place of the incoming file
<!-- id: SDD-6.9 | implements: SRS-SC-10, SRS-LP-03 | code: skills/implement/scripts/implement.sh | tests: none -->

- `tiers.py` accepts the registry field `incoming` with `state` and `project` (`KEYS`).
- `with_incoming` adds `incoming_file` to each tier record: with `project` and a checkout it is `docs/incoming.html` of that checkout, else a file with the name of the repository in the incoming folder of the state folder.
- `projectrecord.registry_line` writes the field from `work.incoming`.
- `raspy-implement tier` prints both fields.

#### SDD-6.12 The rig folder and the profile
<!-- id: SDD-6.12 | implements: SRS-LP-25, SRS-LP-26, SRS-LP-27, SRS-LP-28 | code: bin/raspy-forge, lib/raspy_implement/forge.py#main, lib/raspy_implement/forge.py#rig_dir, lib/raspy_implement/forge.py#load_profile, lib/raspy_implement/forge.py#merged, lib/raspy_implement/forge.py#resolved, lib/raspy_implement/forge.py#record_repository, lib/raspy_implement/forge.py#DEFAULT, lib/raspy_implement/forge.py#KINDS, lib/raspy_implement/forge.py#cmd_profile, lib/raspy_implement/forge.py#Refused, lib/raspy_implement/forge.py#REMOVED | tests: tests/test_forge.py -->

- `bin/raspy-forge` starts `forge.main`, which gives each verb to its function and prints a `Refused` error as one line with the exit code 2.
- `rig_dir` finds the rig folder: the option `--rig`, else `RASPY_FORGE_RIG`, else the folder of the command or a parent with a `forge.json`.
- `load_profile` reads that file over `DEFAULT` with `merged`, which refuses a field that `DEFAULT` does not hold, and examines the schema name and the count of places.
- `resolved` then sets the kind and the worker runtime from `KINDS`, fills the repository, the worker limit and the full check from the project record (SDD-3.9), and examines the worker limit.
- `cmd_profile` prints the result.
- `merged` refuses each field of `REMOVED` (`commands.build`, `batch.max_wait_s` and `review_kinds`, which no function read) with one line that names the field as removed, and `detect` proposes no build command.

#### SDD-6.13 The proposal of a profile
<!-- id: SDD-6.13 | implements: SRS-LP-30, SRS-LP-31 | code: lib/raspy_implement/forge.py#cmd_init, lib/raspy_implement/forge.py#detect, lib/raspy_implement/forge.py#record_at, lib/raspy_implement/forge.py#CULTURE, lib/raspy_implement/forge.py#RIG_YAML, lib/raspy_implement/forge.py#rig_agents | tests: tests/test_forge.py -->

- `cmd_init` reads the tier record of the repository and calls `detect` on its checkout.
- `detect` chooses the commands from the build file (a package file with its package manager and scripts, or a Python, Rust or Go project) and takes an executable check script as the full check.
- `record_at` finds the project record of the checkout; the proposal then names the project and leaves the values of the record empty.
- With no `--write` the function prints the profile and its notes.
- With `--write` and a rig folder it refuses a profile that exists, writes `forge.json`, the text of `CULTURE`, the text of `RIG_YAML` and an ignore file, and runs `git init` in the folder.
- `RIG_YAML` names the agent files `control` and `overseer` in the folder of `rig_agents`: `RASPY_RIG_AGENTS`, else `integrations/openrig/agents` of the active release of the machine layer (`paths.install`); with neither, `init --write` refuses.

#### SDD-6.14 The file channel
<!-- id: SDD-6.14 | implements: SRS-SC-27, SRS-LP-32, SRS-LP-33 | code: lib/raspy_implement/forge.py#inbox, lib/raspy_implement/forge.py#post, lib/raspy_implement/forge.py#cmd_post, lib/raspy_implement/forge.py#cmd_wait, lib/raspy_implement/forge.py#cmd_stale, lib/raspy_implement/forge.py#available_mb, lib/raspy_implement/forge.py#NAME | tests: tests/test_forge.py -->

- `inbox` makes the folder of a name below `inbox` in the rig folder, with a `read` folder, and refuses a name that `NAME` does not match.
- `post` writes the report with the sender, the reader and the time to a temporary file and moves it into the inbox with one rename.
- `cmd_wait` records its process in the inbox and ends an older wait, then looks for report files at each poll: it prints each one, moves it to `read` and ends.
- With no report it ends at the time limit, or with `--mem` when `available_mb` is below the given value two times in sequence.
- `cmd_stale` lists each report in an inbox that is older than the given minutes.

#### SDD-6.15 The places of the machine
<!-- id: SDD-6.15 | implements: SRS-SC-25, SRS-LP-34, SRS-LP-35, SRS-LP-36 | code: lib/raspy_implement/forge.py#state_dir, lib/raspy_implement/forge.py#take_place, lib/raspy_implement/forge.py#gated, lib/raspy_implement/forge.py#calm, lib/raspy_implement/forge.py#low_priority, lib/raspy_implement/forge.py#cmd_run | tests: tests/test_forge.py -->

- `state_dir` is one folder for the machine, so each rig uses the same lock files.
- `take_place` first takes an exclusive lock on the queue file of the kind, so one waiter at a time looks for a place; it then tries each place file from 1 to the count of the profile and keeps the first lock that it gets.
- `gated` holds the place, calls `calm`, runs the command with `bash` and returns its exit code; `low_priority` sets the score that makes the kernel stop this command first.
- `calm` waits while the free memory is below `places.mem_min_mb` (half for a light command) or the load is at `places.load_max`.
- `cmd_run` is the verb `run`.

#### SDD-6.16 The ready list and the scope rule
<!-- id: SDD-6.16 | implements: SRS-SC-26, SRS-LP-37, SRS-LP-38, SRS-LP-39, SRS-LP-40 | code: lib/raspy_implement/forge.py#goal, lib/raspy_implement/forge.py#task_home, lib/raspy_implement/forge.py#tasks_of, lib/raspy_implement/forge.py#field, lib/raspy_implement/forge.py#in_work, lib/raspy_implement/forge.py#ready_rows, lib/raspy_implement/forge.py#clash, lib/raspy_implement/forge.py#cmd_ready | tests: tests/test_forge.py -->

- `goal` reads the tier record and the state of the loop, and refuses a tracker that is not `files` or `side`.
- `task_home` gives the folder and the ref of the task files, and `tasks_of` reads the open tasks and the closed numbers through `implement-tasks.py` and takes the scope and the dependencies from each body with `field`.
- `in_work` reads the task number in each slot.
- `ready_rows` keeps a task with the ready label and closed dependencies and gives it one state: in work, free, alone (no scope while a task runs), or held by a running task for which `clash` finds a shared path.
- The paths of `wide` are taken out before the comparison.
- `cmd_ready` prints the rows and the counts.

#### SDD-6.17 The loop door and the task brief
<!-- id: SDD-6.17 | implements: SRS-SC-24, SRS-LP-18, SRS-LP-28, SRS-LP-29, SRS-LP-41, SRS-LP-42, SRS-LP-43, SRS-LP-52, SRS-LP-53 | code: lib/raspy_implement/forge.py#cmd_loop, lib/raspy_implement/forge.py#proof_line, lib/raspy_implement/forge.py#cmd_brief, lib/raspy_implement/forge.py#marker, lib/raspy_implement/forge.py#cmd_end, lib/raspy_implement/forge.py#RULES, lib/raspy_implement/forge.py#loop, skills/implement/scripts/implement.sh | tests: tests/test_forge.py -->

- `cmd_loop` runs `implement.sh` with the values of the profile in the environment: `LOOP_CAP` from `workers.limit`, `LOOP_PROOF` from `proof_line`, `LOOP_MODEL` from `workers.model`, and `LOOP_RUNTIME` or the seat variables from the worker runtime.
- `proof_line` joins the cheap command and the proof command through `raspy-forge run light`.
- `implement.sh` starts the worker of that runtime: one headless run, one seat through `ol-workspace add-worker`, or nothing for the runtime `hand`.
- On a passed `start`, `go` or `resume`, `cmd_loop` writes the file that `marker` names in the common Git folder, which `hooks/stop-check.sh` reads; on a passed `land`, `finish` or `close` it removes the file, and so does `cmd_end`.
- `cmd_brief` prints a brief for one open task with its scope, the `workers.rules` of the profile (default `RULES`), the proof and the post command.
- `end_rig` in `implement.sh` removes the check folder and the marker when a goal ends on the local base.

#### SDD-6.18 The batch and its full check
<!-- id: SDD-6.18 | implements: SRS-LP-01, SRS-SC-22, SRS-SC-23, SRS-LP-44, SRS-LP-45, SRS-LP-46, SRS-LP-47, SRS-LP-48, SRS-LP-49 | code: lib/raspy_implement/forge.py#cmd_batch, lib/raspy_implement/forge.py#trial_tree, lib/raspy_implement/forge.py#head_of, lib/raspy_implement/forge.py#TRIAL, lib/raspy_implement/forge.py#loop_state, lib/raspy_implement/forge.py#gated, lib/raspy_implement/forge.py#post, lib/raspy_implement/forge.py#record_pass | tests: tests/test_forge.py -->

- `cmd_batch` takes the commit of each task from its slot (`head_of`) and refuses more tasks than `batch.max_tasks`.
- `trial_tree` makes or resets the check folder `TRIAL`, a detached worktree at the goal tip.
- The function squashes each commit onto the stack there and leaves out a task that conflicts or adds nothing.
- With no full check it prints the stack and returns 3.
- Else `passes` checks out a commit of the stack and runs the install command and the full check through `gated` in a heavy place, with a log for each task in the folder `failures`; when the last commit fails, a search in halves finds the first bad task.
- The function then calls the fold of the loop for the tasks before it, compares the folded tip with the checked commit outside the task folder, and calls `record_pass`.
- Where `check-once.sh --source` in the goal worktree names the full check of the profile, `record_pass` writes the output of `check-once.sh --hash` as the pass record of that worktree, so `close` runs no second check on that tree.
- The function then posts the failure with the last 25 lines of the log.

#### SDD-6.19 The batch ledger and the measure
<!-- id: SDD-6.19 | implements: SRS-LP-50, SRS-LP-51 | code: lib/raspy_implement/forge.py#cmd_batch, lib/raspy_implement/forge.py#cmd_measure | tests: tests/test_forge.py -->

- `cmd_batch` appends one row to `batches.tsv` in the rig folder: the time, the count of stacked and folded tasks, the count of full checks, the result, the failed task and the seconds.
- `cmd_measure` reads the rows and prints the batches, the failed batches, the folds, the checks, the checks for each fold, the hours and the folds for each hour.
- It appends the same values to `trend.tsv`.

## 7. Task items

#### SDD-7.1 A JSON task as a task body
<!-- id: SDD-7.1 | implements: SRS-TK-06, SRS-TK-18, SRS-TK-19, SRS-TK-07, SRS-TK-21 | code: skills/implement/scripts/implement-tasks.py#json_task, skills/implement/scripts/implement-tasks.py#json_body, skills/implement/scripts/implement-tasks.py#check_line, skills/implement/scripts/implement-tasks.py#WORKER_KINDS | tests: tests/test_implement_tasks_json.py -->

- `json_task` loads the JSON file and gives it the fields of a Markdown task, with its kind, goal, state, dependencies and acceptance checks beside them.
- `json_body` writes the body: the title, the status, kind and goal lines, the scope line from `work.scope`, the dependency line, then the lists of references, facts, work, changes and acceptance, and the brief as the last block.
- `check_line` writes one acceptance check with its way and its fields.
- A ready task gets the label of the plan only when its kind is in `WORKER_KINDS` and its assignee is not a person; each other ready task gets the label `not-for-workers`.
- A task of the kind spec also gets the label spec, so the fold reads it as a spec task.

#### SDD-7.2 The task schema and its check
<!-- id: SDD-7.2 | implements: SRS-TK-02, SRS-TK-13, SRS-TK-03, SRS-TK-14, SRS-TK-04, SRS-TK-15, SRS-TK-16, SRS-TK-17, SRS-TK-09, SRS-TK-11 | code: schemas/task/v1.schema.json, templates/scripts/checks/tasks.py#problems, templates/scripts/checks/tasks.py#task_files, skills/implement/scripts/implement-tasks.py#schema_check | tests: tests/test_task_schema.py, tests/test_implement_tasks_json.py, tests/fixtures/tasks -->

- `schemas/task/v1.schema.json` is a JSON Schema of the 2020-12 draft with closed objects.
- The field `schema` of a task is `raspy/task@1`. `task_schema` of `implement-tasks.py` gives a new task the first identifier that the copy of the schema in the repository permits, where that copy does not permit `raspy/task@1`.
- It fixes the kinds, the states with their `blocked` and `cancelled` objects, the pattern of the goal, the brief, the title, one `work` object for each kind, from one to eight acceptance checks of six ways, the `routing` object and the `ext` object whose keys start with `x-`.
- `templates/scripts/checks/tasks.py` is the check: `problems` loads each file, compares the identifier with the number of the file name, and runs the schema with the `jsonschema` package or with `check-jsonschema` through `uvx`.
- `schema_check` in `implement-tasks.py` loads that module, so the loop and the check script of a repository use the same code.
- The folder `tests/fixtures/tasks` holds one valid task of each kind; it is support for the two test files.
- No code reads the `routing` object.

#### SDD-7.3 The task view
<!-- id: SDD-7.3 | implements: SRS-TK-08 | code: skills/implement/scripts/implement-tasks.py#html_table, skills/implement/scripts/implement.sh | tests: tests/test_implement_tasks_json.py -->

- The verb `html` of `implement-tasks.py`, which `raspy-implement tasks` reaches with the verb `view`, calls `html_table` with the open tasks.
- The function writes one page with a heading, the count and one table.
- Each cell is escaped text, and the checks of a JSON task are joined with line breaks.
- The page has no `style` element, no class, no script and no link.

#### SDD-7.4 The task form and a new repository
<!-- id: SDD-7.4 | implements: SRS-TK-01, SRS-TK-12, SRS-TK-10, SRS-TK-20, SRS-LP-60, SRS-LP-63 | code: bin/new-repo, templates/docs/tasks/task.schema.json, templates/scripts/check, templates/scripts/checks/tasks.py#main, templates/.claude/settings.json | tests: tests/test_new_repo.py, tests/test_task_schema.py -->

- `tiers.py` accepts the registry field `tasks` with the values `md` and `json` (`KEYS`), and `complete` gives `md` where a line states none; the record of a folder with no line has `md` also.
- `projectrecord.registry_line` writes the field from `work.tasks` of the project record.
- `bin/new-repo` copies the templates into each new repository: `templates/docs/tasks/task.schema.json`, a copy of the platform schema, and `templates/scripts/check`, which runs the task check.
- The templates hold no decision template and no amendment log, so a new repository starts with none; no test reads this.
- With `--personal` it puts `tasks=json` on the registry line that `--register` writes; each other repository gets `tasks=md`.
- The platform changes no tracker of a registered repository: the form only selects what `tasks new` writes.
- The template folder holds `.claude/settings.json`: `extraKnownMarketplaces` names the marketplace `raspy` on GitHub, and `enabledPlugins` turns on `spec@raspy`, `rules@raspy` and `implement@raspy`. `new-repo` copies it with the other files of the template.

## 8. Teams

#### SDD-8.3 The limits of a headless Pi worker
<!-- id: SDD-8.3 | implements: SRS-TM-26, SRS-TM-25 | code: pi/worker-limits.mjs#limits, pi/worker-limits.mjs#changed, pi/worker-limits.mjs#workerLimits | tests: none -->

- `worker-limits.mjs` is a Pi extension that the loop adds to the agent folder of a headless worker.
- `limits` reads the caps from the environment of the worker and uses the defaults where the loop sets none.
- The handler of `message_end` adds the cost and the tokens of each assistant message, and it compares the tokens only while no message reported a cost.
- The handler of `turn_end` counts the turns and calls `changed` at the first-change turn, which asks Git for a commit after the base or for a changed file that is not a worker note.
- The inner function `stop` writes the blocked note, aborts the turn and ends Pi, and the handler of `tool_call` then blocks each call.
- `check-seat-extensions.mjs` is the offline check of the guard, the advice tool and the limits with stand-in Pi objects; the class `SeatExtensions` of `tests/test_openrig_launcher.py` runs it where Node is installed.

#### SDD-8.9 Worker seats in the workers pod
<!-- id: SDD-8.9 | implements: SRS-TM-22, SRS-TM-23, SRS-TM-24, SRS-TM-25, SRS-TM-14, SRS-TM-20, SRS-PJ-06 | code: skills/implement/scripts/implement.sh | tests: none -->

- `worker_worktree` accepts a folder that is the top of a linked worktree with a branch and returns the member name (`issue-<N>` from a folder `loop-<N>-...`, else the branch name in a safe form), the branch and the common Git folder.
- It also accepts a detached slot of the loop: a folder `slot-<K>` in `.claude/worktrees` of the main checkout that holds the task mark `.worker-issue` with a number.
- For a slot the member name is `issue-<N>` from the task mark, because the loop sends its start message to the seat `workers-issue-<N>@<rig>`, and the slot name takes the place of the branch.
- A free slot and each other detached worktree are refused.
- `worker_seat` refuses a professional checkout, a rig that is not one running rig (`running_rig_id`) and a seat that exists; a Pi worker gets its model from `piseat.model` and its agent folder from `piseat.prepare`.
- It adds `.openrig/` and the local Claude settings file to the exclude file of the repository, writes the member fragment (the worker agent, the runtime, the folder, the policy line for a personal checkout) to the state folder and runs `rig add <rig> workers <fragment>` one time.
- It then reads `seat_names` each three seconds until the seat shows or `OL_WORKSPACE_ADD_WAIT` ends, and `seat_session_env` and `name_tmux_window` give the seat its naming context of area SE.
- For `remove-worker` it runs `rig remove` where the seat exists, and `strip_managed_blocks` removes each block that `MANAGED_BLOCK` matches from `CLAUDE.md` and `AGENTS.md` and deletes a file with no other text.
- The loop script calls `add-worker` for a seat worker (`LOOP_SEAT_RIG`) and `remove-worker` at the fold.

#### SDD-8.11 The identity of a worker supervisor
<!-- id: SDD-8.11 | implements: SRS-TM-27, SRS-TM-28, SRS-TM-29 | code: skills/implement/scripts/worker-run.py#running_workers, skills/implement/scripts/worker-run.py#process_identity, skills/implement/scripts/worker-run.py#common_dir, skills/implement/scripts/worker-run.py#main, skills/implement/scripts/implement.sh | tests: none -->

- `worker-run.py` starts one worker command and writes its exit record.
- At its start `main` writes an identity receipt beside the result file: the process number, the start time, the folder and a hash of the command line (`process_identity`).
- `running_workers` reads each process file of the ledger of one repository and prints a worker only when the result file is absent, the process is alive, its command line is the supervisor call for that result file, and its folder is in a checkout with the same common Git folder (`common_dir`).
- A receipt that differs from the live process ends the listing with a failure, which the loop script shows for `status`, `go`, `tick` and `resume`; a live supervisor with no receipt still counts.
- `main` builds the environment of the worker from a fixed list of names and sets `RASPY_LOOP_WORKER` to 1.
- The wall time limit and the exit record of this file belong to the items of area SC.
