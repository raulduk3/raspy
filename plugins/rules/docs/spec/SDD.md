# Software Design Description

How the rules plugin is built to meet each requirement of [SRS.md](SRS.md), item by item, with the code and tests that carry it.

## Document control

| Field               | Value |
| ------------------- | ----- |
| Product             | rules, a plugin of raspy |
| Scope               | The design of each area of the SRS, with one chapter for each section or group of sections. |
| Authority           | This document decides how the plugin is built in its scope. Where code and this document disagree, one is wrong; say which. |
| Companion documents | [SRS.md](SRS.md) states what the plugin must do. |
| Change control      | A change of the design edits the exact lines in the same commit as the code. Git records the change. |

## Conventions

- Each item is a `#### SDD-<section>.<n> Title` heading.
- A trace comment follows it: `<!-- id: SDD-x.y | implements: XX-nn | code: path#Symbol | tests: path or none -->`.
- A cited item is never renumbered; new items are appended. A number that is absent is an item of a different part.
- The code and the test paths are paths of this plugin. A text can name a part that is not in this plugin; the item names the paths of this plugin only.
- This document adds no behavior. A behavior that no SRS item requires goes to the SRS first.

## 1. Specification tree

One module, `lib/raspy_spec/spectree.py`, holds the compiler. `bin/raspy-spec` only starts it. The module reads the config, makes one record for each repository (its SRS items, its SDD items, the paths that they name, the kept test results), joins the optional top document to the SRS items, and writes the page and the JSON tree from that one data structure. The start of the module is the script of the Acme company specification of 2026-11-17; on that day the two programs gave the same status, links and paths for each of 1,011 SRS items and 668 SDD items.

#### SDD-1.12 The two sets of names
<!-- id: SDD-1.12 | implements: SRS-ST-19, SRS-ST-20 | code: lib/raspy_rules/projectrecord.py | tests: tests/test_project_record.py -->

- `specnames` is the one module that spells the names of the two documents.
- `PREFIX`, `DESIGN_LINK`, `TOP_LINK`, `PLACES` and `RECORD_FIELDS` hold each name for the constants `OLD` and `NEW`.
- `vocabulary` takes the paths of a tree and gives `NEW` when a path is an SRS file or lies in an SRS folder outside `NOT_THE_TREE` (templates, vendored code, installed packages).
- `kind` gives the level of an identifier: with a vocabulary, its prefix decides; with none, the shape rule decides, so a cite in an old commit has one meaning.
- `to_new` and `rewrite_ids` change identifiers to the new names in one pass.
- `tree_vocabulary` in the compiler reads the paths of the compiled revision with `revision_paths` (`git ls-tree` for a ref, `git ls-files` for a checkout) and sets the default places of the layout.
- `record_fields` and `repo_fields` give the fields of a record from its schema; `load_config` always gives the settings in one internal form, so that `specwrite` reads one set of keys.
- `projectrecord` writes schema `@2` for a tree with the new names and keeps the schema of a record that exists.

## 3. Specification writes

A second module, `lib/raspy_spec/specwrite.py`, holds the commands that explain and change a specification. `spectree.main` gives it each of its command names. It uses the tree that the compiler builds: the items, their line spans and their links. It works on the checkout of the folder where the command runs, so a session in a worktree changes its own worktree.

#### SDD-3.4 The control: the commit hook, the guard and accept
<!-- id: SDD-3.4 | implements: SW-01, SW-05, SW-11, SW-12, SW-13 | code: hooks/git/pre-commit | tests: tests/test_git_hooks.py, tests/test_guard_rules.py -->

- Where the record of a project has `control` set, three functions enforce that a command makes each change of a specification file.
- `spec_paths` gives the paths of the system requirements, the SRS and the SDD of the repository of a checkout; each other file is free.
- `staged` is the check of the commit hook: `hooks/git/pre-commit` calls `raspy-spec staged`.
- It takes the hash of each staged specification file and looks for it in the hashes that `confirm` and `accept` wrote to `journal.jsonl`; a content with no record is refused, and so is a commit while `open.json` holds an item.
- `hooks/spec_guard.py` is the harness guard: for an edit tool it refuses a path of the specification, and for a shell command it refuses a redirect, an in-place edit, `tee`, `rm`, and `mv` or `cp` with the specification file as the target.
- The pre-tool guard calls it for each shell command, and the Claude Code settings call it for the edit tools.
- `accept` runs only with a terminal on its input and output; it refuses a break of the item form in a changed SRS item and a fault in a changed file, and then records the hashes as the edit of the owner.
- The edit tools of Codex and Pi have no guard yet; the commit hook covers them.
- `spec_paths` gives the files of the names of the tree; in a tree with the new names, a place of the record also protects the same place under the other names.
- `hooks/spec_guard.py` compares the path of a shell write from the top of the checkout, so a file with the same name in a different folder, for example a template, is free.

#### SDD-3.7 The record as the source of the registry
<!-- id: SDD-3.7 | implements: PJ-01 | code: lib/raspy_rules/projectrecord.py#generated, lib/raspy_rules/projectrecord.py#imported, lib/raspy_rules/projectrecord.py#sync, bin/raspy-project, hooks/check-once.sh | tests: tests/test_project_record.py -->

- `raspy-project` is the command (`projectrecord.py`).
- A repository of a record can hold `remote`, an object `git` (`tier`, `mode`, `base`, `forge`, `keep`, `slots`, `large`) and an object `work` (`tracker`, `tasks`, `decisions`, `incoming`, `check`, `check_path`, `env`).
- `registry_line` makes one line of the registry from these, with each field stated, and reads it back with the parser of `tiers.py`, so that a wrong value stops the command.
- The layout of the record gives `spec=` with the same value: `single`, `domains`, `sections` or `none`.
- `env_text` makes the check environment file of a repository: the folders of `check_path` first in the PATH, each variable of `env`, and the check command as `RASPY_CHECK`.
- `generated` refuses a folder that two records hold.
- `sync` shows the difference between the files and the records; with `--write` it writes them and keeps one copy of a file that a person wrote, and with `--check` it exits with 1 on a difference.
- It refuses when a line of the registry has no record.
- `imported` is the one-time step: it makes a record for each line of the registry with the completed values of `tiers.py` (tier 3 for a line that states no tier), and it reads a check environment file that holds only `export` lines.
- A record that exists keeps each field that it has. A line that states a `spec=` different from the layout of the record gives a note; a line with no `spec=` gives none.
- `hooks/check-once.sh` runs `RASPY_CHECK` of the environment file before it looks for a check in the repository; a variable of the session does not count.
- The readers of the registry are not changed: `tiers.py`, the loop and the menu read the file that `sync` makes.

#### SDD-3.8 The parts of the platform
<!-- id: SDD-3.8 | implements: PJ-03, PJ-04 | code: lib/raspy_rules/projectrecord.py#parts_off, hooks/guard_git.py#git_off, hooks/stop-check.sh, hooks/git/pre-push, hooks/git/commit-msg, hooks/git/pre-commit | tests: tests/test_project_record.py -->

- `projectrecord.parts_off` gives the parts that a record does not list in `parts`, without the control, and `registry_line` writes them as the registry field `off=`; `tiers.py` accepts the field and gives an empty value where no line has it.
- The readers:
  - `hooks/git/pre-commit` does not apply the rule of the decision records (`decisions=none` and `decisions=frozen`)
  - `hooks/git/commit-msg` and `hooks/git/pre-push` go to the hook of the repository with no rule
  - `guard_git.py` asks `Context.git_off` for the repository that a command names and then skips the rules of push, merge, commit, history rewrite, branch and the forge command, and keeps the rules for a second session, for a worktree and for the hooks path
  - `pre-tool-use-guard.sh` does not apply the rules of a professional repository
  - `stop-check.sh` exits with a line and runs no check
  - the loop refuses each verb that is no read verb
  - `ol-workspace` refuses to plan or start a seat
- The compiler reads the record directly: `load_config` keeps the list, sets `control` from it, and `main` refuses a project that does not list the tree.
- The check of the commit hook for a controlled specification belongs to the control, so it still runs when the Git rules are off.

#### SDD-3.11 Connect a folder
<!-- id: SDD-3.11 | implements: SRS-PJ-05, SRS-PJ-10 | code: lib/raspy_rules/projectrecord.py#proposal, lib/raspy_rules/projectrecord.py#record_of, lib/raspy_rules/projectrecord.py#connect, lib/raspy_rules/projectrecord.py#check_of, lib/raspy_rules/projectrecord.py#spec_of, lib/raspy_rules/projectrecord.py#record_at, bin/raspy-project | tests: tests/test_project_record.py -->

- `projectrecord.proposal` resolves the main checkout of a folder.
- It refuses a folder that `record_at` finds in a record, and a name that the projects folder already holds.
- It proposes the remote, the tier, the mode, the base, the forge and the work settings with Git commands that only read; a remote with the name `upstream` gives tier 4.
- A folder that `tiers.identity` finds in no Git repository gets tier 0: the remote `local/<name>`, the mode `local`, the forge `none`, no base and the tracker `files`.
- `check_of` takes the check command in the order of `hooks/check-once.sh`, and `spec_of` gives the layout and the paths of the specification.
- `connect` prints each value and, in a terminal, takes a confirmation for each value; `--yes` writes the proposal.
- `record_of` validates the values through `registry_line` before the one write of the record file.
- With `--ghost`, the record gets `spec_root` (a new Git repository when the folder does not exist), `tracker=side`, `decisions=frozen` and `incoming=state`.
- `spec_of` reads the names of the tree.
- For a tree with the new names, `connect` writes schema `@2` with the fields `srs` and `sdd`; `import` keeps the schema of a record that exists.

#### SDD-3.12 The session brief
<!-- id: SDD-3.12 | implements: SRS-PJ-07 | code: lib/raspy_rules/projectrecord.py#brief_text, lib/raspy_rules/projectrecord.py#brief, hooks/claude-settings.hooks.json | tests: tests/test_project_record.py -->

- `brief_text` finds the record that holds the folder of a session: the checkout, a folder in it, a worktree or the side folder.
- It makes the text from the record and from the constants `LANDING` and `RULES`, and it reads no file of the repository.
- The text gives the tier and its landing rule, the parts that are on with their rules, the parts that are off, the place of the specification and of the tasks, and the check command.
- `brief --hook` reads the work folder from the hook input and prints the session start output of Claude Code; with no record or with a fault it prints nothing and exits with 0.
- `hooks/claude-settings.hooks.json` calls it at each session start.
- Codex and Pi do not get the text yet.

#### SDD-3.14 The examination of a folder
<!-- id: SDD-3.14 | implements: SRS-PJ-11, SRS-PJ-12 | code: lib/raspy_rules/projectrecord.py#examination, lib/raspy_rules/projectrecord.py#proposed_rows, lib/raspy_rules/projectrecord.py#record_rows, lib/raspy_rules/projectrecord.py#facts_of, lib/raspy_rules/projectrecord.py#check_candidates, lib/raspy_rules/projectrecord.py#worktrees_of, lib/raspy_rules/projectrecord.py#secrets_of, lib/raspy_rules/projectrecord.py#examine, lib/raspy_rules/projectrecord.py#proposal, bin/raspy-project | tests: tests/test_project_record.py -->

- `raspy-project examine PATH [--json]` is the verb. It resolves the main checkout as `proposal` does, and it accepts a folder that a record holds.
- One function gives one row for each key of `GIT`, of `WORK`, of `PARTS` and of the fields of a repository and of a record that `raspy_spec.spectree` validates (`REPO_FIELDS`, `TOP_FIELDS`): the key, the value, the source and the reason.
- The sources are `repository` (a fact that a Git command or a tracked file gives), `record` (the record that holds the folder), `default` (a default of `tiers.complete` or of the compiler) and `open`.
- `proposal` takes its values from these rows, so that `connect` and `examine` give the same values. `connect --yes` refuses while a row has the source `open`.
- The facts come from Git commands that read: `ls-files` for the languages by file ending and for the build files, `remote -v`, `for-each-ref` with the upstream distance, and `worktree list --porcelain`.
- The live agent processes of a worktree come from the reader of the shared worktree rule (SDD-5.7).
- The candidates for the check command are the result of `check_of`, then the test commands of the build files and of the README, each with its file and line.
- The secret places come from the secret names of the file rules (SDD-5.21) on the tracked paths, and from one list of key patterns on the tracked text files. The output holds the path and the line number only.

#### SDD-3.15 The change of a record
<!-- id: SDD-3.15 | implements: SRS-PJ-13, SRS-PJ-14 | code: lib/raspy_rules/projectrecord.py#same_repository, lib/raspy_rules/projectrecord.py#new_names, lib/raspy_rules/projectrecord.py#address, lib/raspy_rules/projectrecord.py#connect, lib/raspy_rules/projectrecord.py#setting_place, lib/raspy_rules/projectrecord.py#changed_record, lib/raspy_rules/projectrecord.py#write_change, lib/raspy_rules/projectrecord.py#drop_line, lib/raspy_rules/projectrecord.py#set_command, lib/raspy_rules/projectrecord.py#brief_text, bin/raspy-project | tests: tests/test_project_record.py -->

- `same_repository` compares a folder with the checkout of each record: the hash of the first commit (`rev-list --max-parents=0`) and the address of each remote, with the scheme and the ending `.git` removed.
- `proposal` calls it after `record_at`. With a hit, `connect` prints the record and the two folders and asks for one answer: `move` or `second`. With no terminal and no option `--same move|second`, it writes nothing.
- `raspy-project set NAME KEY=VALUE ... [--repository R] [--yes]` is the verb that changes a record. A key is a key of `GIT`, of `WORK`, or one of `name`, `path`, `remote`, `layout`, `parts`, `control` and the place fields of the schema. The key `name` also gives the record file its new name, and the command refuses a name that a record has.
- It prints the old value, the new value and the result of `registry_line` for the changed record, and it writes the record file one time after the confirmation.
- A key that is unknown, and a value that `registry_line` refuses, stop the command before the write.
- An empty value takes a setting out of the record.
- After a change of `path`, `drop_line` takes the line of the old folder out of the registry file. `sync` keeps its refusal of a line with no record, because `new-repo` and a person can add a line.
- The text of `brief_text` names this verb for a change of a setting.
- With the answer `move`, `connect` refuses an option for the tier, the base, the check, the layout or a side folder, and names `raspy-project set`.
- `new_names` is true for a folder whose tracked files have the new names, and for a folder where `spec_of` finds no specification. `proposed_rows` gives such a folder the schema `@2`.
- `changed_record` gives a record of one repository with the schema `@1` the schema `@2` where `new_names` is true: the place field `sdd` becomes `srs`, and `tdd` becomes `sdd`, with their reasons. The change is one of the lines that the command shows.

#### SDD-3.18 The reasons of a record
<!-- id: SDD-3.18 | implements: SRS-PJ-21 | code: lib/raspy_rules/projectrecord.py#record_of, lib/raspy_rules/projectrecord.py#given_reasons, lib/raspy_rules/projectrecord.py#changed_record, lib/raspy_rules/projectrecord.py#write_change, lib/raspy_rules/projectrecord.py#record_rows, lib/raspy_rules/projectrecord.py#proposal, bin/raspy-project | tests: tests/test_project_record.py -->

- A record and each repository of a record can hold the object `reasons`. A key is the name of a setting of that level, with a dot for a setting of `git` or `work` (`git.tier`, `work.check`, `layout`, `parts`); a value is one sentence.
- `record_of` writes the reason of each row of the examination (SDD-3.14), and a reason that the owner typed in the place of it.
- `raspy-project set` needs `--reason TEXT` for each change, or one question for each key in a terminal, and writes the reason with the value.
- A setting that leaves a record takes its reason with it.
- `examine` prints the reason of the record for a row with the source `record`, and the text `no reason in the record` where the object has no key for it.
- `FORM` holds one fixed reason for each field of the form of a record: `schema`, `top`, `repositories` and the `name` of a repository. `record_rows` prints it where the record gives no reason for the field.
- `registry_line` and `env_text` do not read the object. The compiler accepts it and does not read it (SDD-3.5 of the plugin spec).

## 4. Source control

#### SDD-4.1 The tier record of a repository
<!-- id: SDD-4.1 | implements: SRS-SC-01, SRS-SC-29, SRS-SC-35, SRS-SC-36, SRS-SC-37, SRS-SC-43 | code: lib/raspy_rules/tiers.py#KEYS, lib/raspy_rules/tiers.py#parse_line, lib/raspy_rules/tiers.py#read_conf, lib/raspy_rules/tiers.py#identity, lib/raspy_rules/tiers.py#complete, lib/raspy_rules/tiers.py#resolve, lib/raspy_rules/tiers.py#main | tests: tests/test_git_hooks.py, tests/test_guard_rules.py, tests/test_project_record.py -->

- `tiers.py` is the one reader of the registry for the loop, the hooks, the guard, the wrapper, the launcher and the project catalog.
- `parse_line` reads one line: three or four columns and then the pairs of `KEYS`, and it raises an error for an unknown key or value; `read_conf` adds the file and the line number.
- `resolve` takes a path or a repository name, finds the line by the common Git folder (`identity`), and `complete` fills the defaults: the tier (3 where the line states none), the forge from the mode and the remote `origin`, and 2 slots.
- A path with no common Git folder gets the line whose resolved path is the path or a folder above it, the nearest one first.
- A path with no line gets tier 3, or tier 0 where it is no Git checkout.
- `main` prints the record as lines of key and value, as one field or as JSON; the `tier` verb of `implement.sh` starts it before the loop reads its other arguments.
- The file `tests/test_stability.py` also holds `CheckTests` and `GuardTests`, which prove the check and the guard of area GD.

#### SDD-4.3 The GitHub wrapper
<!-- id: SDD-4.3 | implements: SRS-SC-38, SRS-SC-39, SRS-SC-40 | code: lib/raspy_rules/tiers.py#main | tests: none -->

- `ghx` takes the repository name and the arguments of one `gh` command.
- It reads the mode from the third column of the registry line with `awk`.
- Before it selects an identity it refuses the owner acts (`pr merge`, `pr ready`, `pr review`, `release create`, `repo delete`, each `api` call) and each argument that sets a repository or a host.
- For `owner` it runs `gh` with the repository added.
- For `bot` it asks `tiers.py` for the tier, refuses tier 3 and tier 4, reads the token of the machine user from the secret store into the environment of that one process, and exits with 4 when the store holds no token.
- `local` and a repository with no line are refused.

#### SDD-4.21 The project catalog
<!-- id: SDD-4.21 | implements: SRS-SC-91, SRS-SC-92, SRS-SC-93, SRS-SC-37 | code: lib/raspy_rules/tiers.py#read_conf | tests: none -->

- `catalog` in `workspace.py` reads each registry line with `tiers.read_conf`, the one parser of the registry, and makes one project: `project_id` gives a slug of the repository name and eight characters of its SHA-256, and `identity` gives the common Git folder.
- A second line with the same name or the same identity raises an error.
- With `--dev-root`, `dev_root_candidates` lists the folders with `.git` directly below the root and one folder below it; `relocated_checkout` looks in that list for a checkout that is gone, and each candidate with a new identity becomes a project with `loop_enabled` false.
- The group of a project is its first folder below the root, else the owner part of its name.
- `find_project` takes the identifier, the name or the checkout and needs exactly one match.
- `bin/ai-work` only starts `main` of the module.

#### SDD-4.25 Reader seats and company checkouts in the launcher
<!-- id: SDD-4.25 | implements: SRS-SC-05, SRS-SC-97 | code: lib/raspy_rules/tiers.py#resolve | tests: none -->

- `bin/ol-workspace` runs no `git worktree` command: a seat gets the folder that the caller gives.
- `professional` asks `tiers.resolve` for the tier of the folder and is true at tier 3 and above and on an error; `personal` is true for a Git checkout that is not professional.
- On `start`, `main` refuses a professional folder that has no team file of its own, and it refuses the control team (`engineer`: a control seat and an overseer) inside each Git repository, so these readers start in a team folder.
- `worker_seat` refuses a professional folder for `add-worker` also.
- `worker_worktree` accepts a linked worktree with a branch, or a detached slot of the loop that holds a task mark, and refuses each other detached worktree.
- A new Claude or Codex seat in a personal checkout gets the bypass permission policy (`permissive_seat`); that is a rule of area TM.

## 5. Guards and checks

#### SDD-5.1 The entry of the command guard
<!-- id: SDD-5.1 | implements: SRS-GD-08 | code: hooks/pre-tool-use-guard.sh, hooks/guard_git.py#main, hooks/claude-settings.hooks.json | tests: tests/test_guard_rules.py, tests/test_guard_corpus.py -->

- `hooks/pre-tool-use-guard.sh` reads the hook input from standard input: the command of `tool_input.command` and the folder `cwd`.
- It asks `tiers.py` for the tier and the off parts of that folder, gives the command to `guard_git.py` and the input to `spec_guard.py` (SDD-3.4), and then applies its own text rules.
- `refuse` prints one line with the prefix `raspy guard:` to standard error and exits with 2; exit 0 permits the command.
- A status of `guard_git.py` that is not 0 or 2 is refused as a helper that could not run.
- `hooks/claude-settings.hooks.json` names the script for the Bash tool of Claude Code and for the terminal tool of the desktop application (`mcp__terminal__run_in_terminal`), and `main` of `guard_git.py` is the entry of the helper.
- `tests/guard_corpus.tsv` is the corpus of the guard: each line holds a tier, the expected decision and one command. `tests/test_guard_corpus.py` runs each line through the script and compares the decision.
- The decisions `limit-allow` and `limit-refuse` mark a known miss and a known false refusal, so the corpus also records the limits of the guard.

#### SDD-5.2 The shell word reader of the Git rules
<!-- id: SDD-5.2 | implements: SRS-GD-08, SRS-GD-09, SRS-GD-14 | code: hooks/guard_git.py#parse, hooks/guard_git.py#match_paren, hooks/guard_git.py#command_words, hooks/guard_git.py#expand, hooks/guard_git.py#check, hooks/guard_git.py#git_segment, hooks/guard_git.py#Context, hooks/guard_git.py#LAND_VARIABLE | tests: tests/test_guard_rules.py -->

- `parse` splits a command line into simple commands the way a shell does: quoted text is one word, a comment and the body of a here-document are dropped, and a `$( )` or backtick substitution adds its commands (`match_paren`).
- `command_words` drops assignments, keywords and wrappers such as `sudo` and `env`, and it refuses an assignment of `LAND_VARIABLE`.
- `expand` reads the string of `bash -c` and of `eval` again, up to four levels.
- `check` walks the commands in order: `cd` and `pushd` move the folder of the `Context`, a `git` command goes to `git_segment`, a `gh` command to `gh_segment` and an `rm` command to the delete rule (SDD-5.21).
- `git_segment` reads the `-C` option and the work tree option, so each rule gets the folder of the repository that the command names. It sends `add` and `stage` to the staging rule (SDD-5.21) before it reads the off parts of the project.
- `Context` asks `tiers.py` for the tier and Git for the current branch, and it keeps a branch that an earlier `checkout` or `switch` of the same line selected.

#### SDD-5.3 The push rules of the guard
<!-- id: SDD-5.3 | implements: SRS-GD-04, SRS-GD-10, SRS-GD-11, SRS-GD-12, SRS-GD-13 | code: hooks/guard_git.py#rule_push, hooks/guard_git.py#push_target, hooks/guard_git.py#PROTECTED, hooks/guard_git.py#TOOL_BRANCH | tests: tests/test_guard_rules.py -->

- `rule_push` reads the options and the refspecs of a push.
- It refuses `--all`, `--mirror` and `--branches`, each force option, and a push with no refspec except at tier 1.
- `push_target` gives the target branch of one refspec and says if a plus sign forces it; `HEAD` is the current branch.
- A target that starts with `wip/` is refused, a target in `PROTECTED` is refused except main and master at tier 1, and at tier 3 a target that starts with a name of `TOOL_BRANCH` is refused.
- `git_segment` refuses `--no-verify` on a push before it calls the rule.

#### SDD-5.4 The merge rule and the owner actions
<!-- id: SDD-5.4 | implements: SRS-SC-12, SRS-GD-05 | code: hooks/guard_git.py#rule_merge, hooks/guard_git.py#gh_segment, hooks/guard_git.py#git_off | tests: tests/test_guard_rules.py, tests/test_project_record.py -->

- `rule_merge` refuses a merge while the current branch of the named repository is in `PROTECTED`.
- The options `--abort`, `--quit` and `--continue` pass, and `--ff-only` passes for main and master at tier 1.
- `gh_segment` drops the repository option and the host option, then refuses `pr merge`, `pr ready`, `pr review` with the approve option, and an `api` call whose argument names a merge path or the merge mutation.
- `Context.git_off` turns both rules off for a project whose record turns the Git rules off (SDD-3.8).

#### SDD-5.5 Rules for the work of a different session
<!-- id: SDD-5.5 | implements: SRS-GD-06, SRS-GD-07 | code: hooks/guard_git.py#rule_branch, hooks/guard_git.py#rule_worktree, hooks/guard_git.py#rule_clean, hooks/guard_git.py#checked_out | tests: tests/test_guard_rules.py -->

- `rule_branch` acts only on a delete with force.
- `Context.checked_out` reads `git worktree list --porcelain`, and the rule refuses a branch that a worktree other than the own one has checked out.
- `rule_worktree` refuses `worktree remove` for each path that is not the top folder of the session, which `Context` keeps as `own`.
- `rule_clean` finds the worktree of the folder of the command and of each path argument, and refuses when one is not the own worktree; a dry run passes.

#### SDD-5.6 History rewrite and the hooks of Git
<!-- id: SDD-5.6 | implements: SRS-GD-15, SRS-GD-16 | code: hooks/guard_git.py#git_segment, hooks/guard_git.py#rule_commit, hooks/guard_git.py#short_commit_flags, hooks/guard_git.py#rule_config | tests: tests/test_guard_rules.py, tests/test_project_record.py -->

- `git_segment` refuses `rebase`, `filter-branch` and `reset --hard` directly.
- `rule_commit` refuses `--amend`, `--no-verify` and the short flag `-n`; `short_commit_flags` reads a short option group only up to the first letter that takes an argument, so `-nm` is found and the text of a message is not.
- `rule_config` refuses a `config` command that names the hooks path and has no read option, and `git_segment` refuses the `-c` option with the same key.
- The two hooks path rules do not ask `git_off`, so they stay for a project whose record turns the Git rules off.

#### SDD-5.7 The shared worktree rule
<!-- id: SDD-5.7 | implements: SRS-GD-17 | code: hooks/guard_git.py#rule_shared_worktree, hooks/guard_git.py#other_agent_in, hooks/guard_git.py#live_agents, hooks/guard_git.py#ancestors, hooks/guard_git.py#agent_name, hooks/guard_git.py#proc_parent, hooks/guard_git.py#HEAD_MOVERS | tests: tests/test_guard_rules.py -->

- For a subcommand in `HEAD_MOVERS`, and for `stash pop` and `stash apply`, `git_segment` calls `rule_shared_worktree` before each other rule.
- `live_agents` lists each process whose executable or first argument has the name `claude` or `codex` (`agent_name`), with its working folder, from `/proc` or from `ps` and `lsof`.
- `other_agent_in` drops the processes of `ancestors`, which are the agent that runs the guard, and keeps a process whose folder is in the worktree and whose own top folder is that worktree; a nested worktree is thus a different one.
- The refusal names the process and tells the agent to commit where it is and to read a different ref with `git show`.
- The options `--abort`, `--quit` and the help options pass.

#### SDD-5.8 The text rules of the guard script
<!-- id: SDD-5.8 | implements: SRS-GD-13, SRS-GD-18, SRS-GD-19, SRS-GD-20, SRS-GD-21 | code: hooks/pre-tool-use-guard.sh | tests: tests/test_guard_rules.py -->

- `hooks/pre-tool-use-guard.sh` makes one flat line of the command and removes the global options of Git from it.
- Each text rule is one extended regular expression that starts at the start of the line or after `;`, `&` or `|`; these rules do not read quotes, so quoted text after such a mark can match.
- The rules are:
  - a write or a script run in the Desktop folder of the home
  - `worktree add` or `clone` with a target in `/tmp`, `/dev/shm` or `/run/user`
  - `worktree add` in `dev/wt` of a home
  - at tier 3, a commit command or a `gh` pull request or issue command whose text matches the attribution pattern
  - the compose, container and service manager commands that change a run state
  - `ssh` as root or with a remote command that changes the host
- The last two groups are skipped when `RASPY_ALLOW_MUTATIONS` is 1.
- The tier 3 rule is skipped when the record of the project turns the Git rules off.

#### SDD-5.10 The guard of a Pi seat
<!-- id: SDD-5.10 | implements: SRS-GD-08 | code: pi/seat-guard.mjs#check, pi/seat-guard.mjs#GUARD, pi/seat-guard.mjs#seatGuard, pi/seat-guard.mjs#SHELL_TOOLS, lib/raspy_rules/guardrails.py#pi_guard | tests: pi/check-seat-guard.mjs -->

- `pi/seat-guard.mjs` is a Pi extension.
- `seatGuard` listens to each `tool_call` event and acts only on the tools of `SHELL_TOOLS` (`bash`, `powershell`).
- `check` starts `GUARD`, the guard script of the same release, with the input shape of Claude Code and a limit of 20 seconds.
- Status 0 permits, status 2 blocks with the reason of the script, and each other result blocks with the reason that the guard could not run.
- The launchers of a seat write the extension into the Pi agent folder of the seat, and `pi_guard` of `guardrails.py` adds it to the extensions of the owner's Pi.
- `integrations/pi/check-seat-extensions.mjs` is the offline check of the extension, and the class `SeatExtensions` of `tests/test_openrig_launcher.py` runs it.
- `pi/check-seat-guard.mjs` is the offline check of the guard alone, with a stub guard script and with the guard script of the plugin.

#### SDD-5.11 The Codex rules and the Codex hook entry
<!-- id: SDD-5.11 | implements: SRS-GD-23, SRS-GD-08 | code: hooks/codex.rules, hooks/codex-hooks.json, lib/raspy_rules/guardrails.py#codex_rules, lib/raspy_rules/guardrails.py#codex_guard_hook | tests: tests/test_guard_entries.py -->

- `hooks/codex.rules` is a list of `prefix_rule` lines.
- Ten lines permit read commands and build commands.
- The other lines forbid literal forms of a push to develop, main or master, a force push, `--no-verify`, a branch delete with force, `worktree remove`, `clean`, a history rewrite, `gh pr merge` and `gh pr ready`, a `gh api` call with PUT, and container, service and root shell commands.
- `codex_rules` of `guardrails.py` links the file as the default rules of each home.
- `hooks/codex-hooks.json` has the shape of the Codex hooks file and names the guard script for the shell tools; `codex_guard_hook` of `guardrails.py` keeps its `PreToolUse` entry in the hooks file of each home.
- `tests/test_rules.py` asks the installed Codex for its decision with `codex execpolicy check`.

#### SDD-5.12 The pre-push hook and the global hooks path
<!-- id: SDD-5.12 | implements: SRS-SC-11, SRS-GD-01, SRS-GD-02, SRS-GD-24, SRS-GD-25, SRS-GD-26 | code: hooks/git/pre-push, lib/raspy_rules/guardrails.py#hooks_setting | tests: tests/test_git_hooks.py -->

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

#### SDD-5.13 The commit-msg hook
<!-- id: SDD-5.13 | implements: SRS-GD-03, SRS-GD-26 | code: hooks/git/commit-msg | tests: tests/test_git_hooks.py, tests/test_project_record.py -->

- `hooks/git/commit-msg` reads the tier of the top folder from `tiers.py`.
- At tier 3 it drops the comment lines of the message file and looks for the attribution pattern: a `Co-authored-by` line that names anthropic, openai, claude, codex, copilot or a no-reply address, or the words generated with.
- A match prints two lines and exits with 1.
- `chain` then runs the `commit-msg` hook of the repository.
- The pattern is the same text as in the guard script.

#### SDD-5.14 The pre-commit hook
<!-- id: SDD-5.14 | implements: SRS-SC-19, SRS-GD-26 | code: hooks/git/pre-commit | tests: tests/test_git_hooks.py -->

- `hooks/git/pre-commit` reads the field `decisions` of the tier record.
- With `none` or `frozen` it lists the staged paths below `docs/decisions` and each added file with the name `SPEC-AMENDMENTS.md`, prints up to ten of them and exits with 1.
- It then calls `raspy-spec staged`, the check of a controlled specification (SDD-3.4), and last `chain` runs the `pre-commit` hook of the repository.
- `tests/test_git_hooks.py` also holds two tests of the tier record itself: the fields `spec` and `decisions` with their defaults, and the place of the incoming file.

#### SDD-5.15 The source of the full check
<!-- id: SDD-5.15 | implements: SRS-GD-29 | code: hooks/check-once.sh | tests: tests/test_check_once.py, tests/test_project_record.py -->

- `hooks/check-once.sh` finds the top folder of the tree, and the name of the repository from the common Git folder.
- It unsets `RASPY_CHECK`, sources the environment file of that name from the env folder of the platform, and takes the check in this order: the command in `RASPY_CHECK` (the project record writes it, SDD-3.7), an executable `bin/check`, a `check` script of `package.json` run with Bun, an executable `scripts/check`.
- The script unsets `RASPY_CHECK` before it sources the environment file, so only that file states the check.
- With none it prints the places that it looked at and exits with 2.

#### SDD-5.16 The state hash, lock and pass record
<!-- id: SDD-5.16 | implements: SRS-GD-27, SRS-GD-28, SRS-GD-30, SRS-GD-31, SRS-GD-32 | code: hooks/check-once.sh | tests: tests/test_check_once.py -->

- `tree_hash` in `hooks/check-once.sh` makes one SHA-256 of HEAD, the staged index, the mode and the content of each tracked file and each untracked file that Git does not ignore, the environment file, the check command and `PATH`.
- It leaves out an untracked file whose name starts with `.worker-` and each linked worktree below the top folder, and it stops on a submodule with uncommitted changes.
- The pass record is the file `check-pass` in the folder `raspy` of the Git folder of the worktree; when it holds the present hash the script exits with 0 and runs nothing, and `--status` only compares.
- Before a run the script exits with 3 when a `next build` process works in the tree or when the lock folder `check-lock` exists with a live holder; it clears a lock whose holder process is gone.
- The check runs as a child with its output in `check.log`; a TERM, INT or HUP signal ends the tree of processes (`kill_tree`), releases the lock and exits with 143.
- The script writes the hash only when the check exits with 0 and a second hash is the same as the first.
- Only a call with no option runs the check: `--source` prints the check that the script finds (`bin/check`, `bun run check`, `scripts/check` or the command of the record) and exits with 2 when there is none, and `--hash` prints the hash of the present tree.

#### SDD-5.17 The stop check
<!-- id: SDD-5.17 | implements: SRS-GD-33, SRS-GD-34, SRS-GD-35, SRS-GD-36 | code: hooks/stop-check.sh, hooks/check-once.sh, hooks/claude-settings.hooks.json | tests: tests/test_project_record.py -->

- `hooks/stop-check.sh` is the Stop hook of Claude Code; `hooks/claude-settings.hooks.json` names it with a limit of 600 seconds.
- It exits with 0 when the input has `stop_hook_active` true, and it changes to the `cwd` of the input.
- It runs no check when the common Git folder holds `raspy/orchestrated` (`marker` of `forge.py` gives that path, and the loop removes the file at the end of a goal), when the record of the project turns the check off (SDD-3.8), or when no tracked file changed and no commit is ahead of the upstream.
- It also runs no check when `check-once.sh --source` finds no check, so the stop check and `check-once.sh` find the check by one rule (SDD-5.16).
- Else it runs `check-once.sh`: status 0 and status 3 print the last line and let the stop through, and each other status prints the last 30 lines to standard error and exits with 2, which blocks the stop.

#### SDD-5.18 The format hook
<!-- id: SDD-5.18 | implements: SRS-GD-37 | code: hooks/post-tool-use-format.sh, hooks/claude-settings.hooks.json | tests: tests/test_guardrails.py -->

- `hooks/post-tool-use-format.sh` is the PostToolUse hook of Claude Code for the Edit tool and the Write tool (`hooks/claude-settings.hooks.json`).
- It reads `tool_input.file_path` from the hook input and goes on only for a file that exists and has one of the endings ts, tsx, js, mjs, cjs, json, yml, yaml, md, css or html.
- It finds the top folder of the repository of the file and runs `node_modules/.bin/prettier --write --ignore-unknown` on the file from that folder, when that program is executable.
- Each path of the script ends with exit 0.

#### SDD-5.19 The notify hook
<!-- id: SDD-5.19 | implements: SRS-GD-38 | code: hooks/notify.sh, hooks/claude-settings.hooks.json | tests: tests/test_notify_hook.py -->

- `hooks/notify.sh` is the hook of Claude Code for the events Notification and StopFailure (`hooks/claude-settings.hooks.json`, with a limit of 20 seconds).
- It exits at once when `RASPY_NOTIFY` is off or when the machine has no `notify` command.
- It reads the event, its kind, the session identifier, the folder and the message from the hook input, and drops the kinds `idle_prompt`, `auth_success`, `elicitation_complete` and `elicitation_response`.
- A stamp file for the user, the session, the event and the kind in the runtime folder holds the time of the last message; a stamp younger than 10 minutes stops the hook.
- Else it gives the message and one line with the user, the host, the folder and the session to `notify`, with high priority for StopFailure, and exits with 0.
- `tests/test_notify_hook.py` runs the hook with a fake `notify` on a command path of its own and proves the message, the priority, the limit of 10 minutes, the dropped kinds, the switch, the exit 0 on a fault of `notify` and the hook settings for the two events.

#### SDD-5.21 The delete rule and the staging rule
<!-- id: SDD-5.21 | implements: SRS-GD-39, SRS-GD-40 | code: hooks/guard_files.py#rule_delete, hooks/guard_files.py#refused_folder, hooks/guard_files.py#expand_home, hooks/guard_files.py#rule_add, hooks/guard_files.py#secret_name, hooks/guard_files.py#SECRET_NAMES, hooks/guard_files.py#TEMPLATE_ENDINGS, hooks/guard_files.py#SYSTEM_FOLDERS, hooks/guard_files.py#ALL_CONTENT | tests: tests/test_guard_files.py, tests/test_guard_corpus.py -->

- `hooks/guard_files.py` holds the file rules. `guard_git.py` imports it, so the two rules get the command words of the shell word reader (SDD-5.2) and not the raw text.
- `rule_delete` reads the words of an `rm` command: the recursive option in its long form and in a group of short letters, the mark `--`, and each target.
- `refused_folder` resolves one target. `expand_home` replaces `~` and the home variable. A relative path starts at the folder of the command, and the path is made normal, so `..` counts.
- A last part that is a name of `ALL_CONTENT` (`*` and the forms for hidden files) means all the content of the folder before it.
- The refused folders are `SYSTEM_FOLDERS`, the home of the user and the folder that holds it. `rule_delete` refuses a refused folder with the recursive option, and all the content of a refused folder with each option.
- `rule_add` reads the paths of `git add` and `git stage`. `secret_name` compares the last part of a path with the patterns of `SECRET_NAMES`, and a name with an ending of `TEMPLATE_ENDINGS` passes.
- Each rule returns the reason as text, and `guard_git.py` refuses the command with it.
- A copy of the guard needs `guard_files.py` beside `guard_git.py`: the client installer of the plugin `sessions` names the two files in `CLIENT_FILES`, and its bundle test runs the delete rule and the staging rule from the installed copy.

#### SDD-5.22 The file guard of the edit tools
<!-- id: SDD-5.22 | implements: SRS-GD-41 | code: hooks/guard_files.py#main, hooks/guard_files.py#EDIT_TOOLS, hooks/guard_files.py#secret_name, hooks/hooks.json, hooks/claude-settings.hooks.json | tests: tests/test_guard_files.py -->

- `main` of `hooks/guard_files.py` is a `PreToolUse` hook. It reads the hook input from standard input: the tool name, the path of `tool_input.file_path` or `tool_input.notebook_path`, and the folder `cwd`.
- For a tool of `EDIT_TOOLS` it asks `secret_name` for the path. When the name is a secret name and the file exists, it prints one line with the prefix `raspy guard:` to standard error and exits with 2.
- Each other case exits with 0: a different tool, a file that does not exist, a template, and an input that is no JSON object.
- `hooks/hooks.json` names the script for the edit tools where the plugin owns the hooks, and `hooks/claude-settings.hooks.json` names it for the managed settings of a machine.

#### SDD-5.23 The guard hook and the deny list of Antigravity
<!-- id: SDD-5.23 | implements: SRS-GD-42, SRS-GD-43 | code: hooks/antigravity-guard.py, hooks/antigravity-hooks.json, hooks/antigravity-deny.json, lib/raspy_rules/guardrails.py#antigravity_guard_hook, lib/raspy_rules/guardrails.py#antigravity_hook, lib/raspy_rules/guardrails.py#antigravity_deny, lib/raspy_rules/guardrails.py#antigravity_deny_list | tests: tests/test_antigravity.py -->

- `hooks/antigravity-hooks.json` has the shape of `~/.gemini/config/hooks.json`, which the app, the editor and the command `agy` read: each top-level key is one named hook. Its key `raspy-guard` has one `PreToolUse` group with the matcher `run_command`.
- `antigravity_guard_hook` gives that entry with the wrapper at the stable path of the plugin. `antigravity_hook` writes the key into the hook file of the home when it differs; each other key stays.
- `hooks/antigravity-guard.py` reads the hook input of Antigravity: the command is `toolCall.args.CommandLine`, and the folder is `toolCall.args.Cwd`, else `cwd`. It gives them to `pre-tool-use-guard.sh` beside it, in the input form of Claude Code.
- The wrapper always exits with 0 and prints one JSON object: `{"decision": "deny", "reason": ...}` with the last line of the guard for exit code 2, `{}` for exit code 0, and a deny answer when the guard is absent or exits with a different code. It never prints `allow`, which approves the tool with no question to the user.
- `hooks/antigravity-deny.json` lists the deny entries in the form `command(words)`. `antigravity_deny` adds each absent entry to `permissions.deny` of `~/.gemini/antigravity-cli/settings.json`; `antigravity_deny_list` refuses a file with a different shape.
- A file that is not a JSON object stays, and the function gives one note.

#### SDD-5.24 The owner acts and the approval record
<!-- id: SDD-5.24 | implements: SRS-GD-44, SRS-GD-45, SRS-GD-46 | code: hooks/guard_owner.py#find, hooks/guard_owner.py#act_of, hooks/guard_owner.py#facts, hooks/guard_owner.py#claude_code, hooks/guard_owner.py#decide, hooks/guard_owner.py#main, lib/raspy_rules/approval.py#write, lib/raspy_rules/approval.py#take, lib/raspy_rules/approval.py#records, hooks/pre-tool-use-guard.sh, hooks/guard_files.py#APPROVALS, hooks/guard_git.py#APPROVED_VARIABLE | tests: tests/test_guard_owner.py -->

- `hooks/pre-tool-use-guard.sh` starts `hooks/guard_owner.py` as its last rule, only for a command whose text names the loop command or the folder of the records. It prints the answer of the helper, refuses with its reason for exit code 2, and refuses the command when the helper fails.
- `find` reads the command with `parse` and `expand` of `hooks/guard_git.py`. `act_of` finds the loop command with an owner verb in the words of one command. `find` refuses an act that is not the one plain command of the text, a runner program whose words hold the act, and a text that names the folder of the records.
- `facts` gets the tier of the repository from `lib/raspy_rules/tiers.py`, the state of the goal from the verb `state` of the loop command, and the tip commit of the goal branch from Git. It returns nothing for the land of a tier 1 repository and for a repository with no open goal.
- `claude_code` accepts a hook input of the event `PreToolUse` with a shell tool, a permission mode that can ask, and the project folder variable of Claude Code in the environment.
- `decide` refuses where `claude_code` fails. Else it calls `write` of `lib/raspy_rules/approval.py` and returns the text of the question, and `main` prints the decision `ask` as one JSON line.
- `write` makes the folder with mode 0700 and one file with mode 0600 that holds the verb, the repository, the tip and the end time. `take` deletes the first record that matches and returns true; `records` deletes each record that is expired or broken.
- `main` of `hooks/guard_files.py` refuses an edit of a path in `APPROVALS`, and `command_words` of `hooks/guard_git.py` refuses a command that sets `APPROVED_VARIABLE`.

## 6. Loop and forge

#### SDD-6.6 The worker brief and the check step
<!-- id: SDD-6.6 | implements: SRS-SC-08, SRS-LP-22, SRS-LP-41, SRS-LP-42, SRS-SC-24 | code: hooks/check-once.sh | tests: none -->

- `dispatch` in `implement.sh` writes `.worker-brief.md` in the slot and the number of the task in `.worker-issue`.
- The brief names the repository, the goal branch, the task, the scope line and the limits, and it says where the task is: the task file in the slot, the task file in the side folder, or the GitHub issue.
- With `decisions=none` or `decisions=frozen` it adds the rule that no file of the decisions folder changes and no `SPEC-AMENDMENTS.md` is added, and with `spec=domains` the rules of that layout.
- Step 4 is the check: with no `LOOP_PROOF` the worker runs `hooks/check-once.sh`, which records the tree that passed; with `LOOP_PROOF`, which `raspy-forge loop` sets, the brief names that proof and forbids the full check and the build.
- The worker ends with `.worker-pr.md` or `.worker-blocked.md`.
- The fold runs no check, and `close` runs `check-once.sh` one time on the head of the goal branch.
- After a batch of a forge that tree has a pass record (SDD-6.18), so `close` and `land` start no second check.

#### SDD-6.8 The decisions setting and the commit hook
<!-- id: SDD-6.8 | implements: SRS-SC-19, SRS-SC-28, SRS-LP-60 | code: lib/raspy_rules/tiers.py#KEYS, lib/raspy_rules/tiers.py#complete, lib/raspy_rules/projectrecord.py#registry_line, hooks/git/pre-commit, lib/raspy_rules/tiers.py#resolve | tests: tests/test_git_hooks.py, tests/test_project_record.py -->

- `tiers.py` accepts the registry field `decisions` with `none`, `frozen` and `open` (`KEYS`).
- `complete` gives `none` to a registered line that states no value, and `resolve` gives `open` to a path that no line names.
- `projectrecord.registry_line` writes the field from `work.decisions`.
- `hooks/git/pre-commit` reads the field for the top folder of the commit: with `none` or `frozen` it lists the staged paths below the decisions folder and each added `SPEC-AMENDMENTS.md`, prints them with the value and exits with 1.
- A change of a `SPEC-AMENDMENTS.md` that exists passes.
- Where the registry field `off` holds `git`, the hook does not apply the rule; the hook then runs the hook of the repository.

#### SDD-6.9 The place of the incoming file
<!-- id: SDD-6.9 | implements: SRS-SC-10, SRS-LP-03 | code: lib/raspy_rules/tiers.py#with_incoming, lib/raspy_rules/tiers.py#KEYS, lib/raspy_rules/projectrecord.py#registry_line | tests: tests/test_git_hooks.py, tests/test_project_record.py -->

- `tiers.py` accepts the registry field `incoming` with `state` and `project` (`KEYS`).
- `with_incoming` adds `incoming_file` to each tier record: with `project` and a checkout it is `docs/incoming.html` of that checkout, else a file with the name of the repository in the incoming folder of the state folder.
- `projectrecord.registry_line` writes the field from `work.incoming`.
- `raspy-implement tier` prints both fields.

#### SDD-6.17 The loop door and the task brief
<!-- id: SDD-6.17 | implements: SRS-SC-24, SRS-LP-18, SRS-LP-28, SRS-LP-29, SRS-LP-41, SRS-LP-42, SRS-LP-43, SRS-LP-52, SRS-LP-53 | code: hooks/stop-check.sh | tests: none -->

- `cmd_loop` runs `implement.sh` with the values of the profile in the environment: `LOOP_CAP` from `workers.limit`, `LOOP_PROOF` from `proof_line`, `LOOP_MODEL` from `workers.model`, and `LOOP_RUNTIME` or the seat variables from the worker runtime.
- `proof_line` joins the cheap command and the proof command through `raspy-forge run light`.
- `implement.sh` starts the worker of that runtime: one headless run, one seat through `ol-workspace add-worker`, or nothing for the runtime `hand`.
- On a passed `start`, `go` or `resume`, `cmd_loop` writes the file that `marker` names in the common Git folder, which `hooks/stop-check.sh` reads; on a passed `land`, `finish` or `close` it removes the file, and so does `cmd_end`.
- `cmd_brief` prints a brief for one open task with its scope, the `workers.rules` of the profile (default `RULES`), the proof and the post command.
- `end_rig` in `implement.sh` removes the check folder and the marker when a goal ends on the local base.

#### SDD-6.18 The batch and its full check
<!-- id: SDD-6.18 | implements: SRS-LP-01, SRS-SC-22, SRS-SC-23, SRS-LP-44, SRS-LP-45, SRS-LP-46, SRS-LP-47, SRS-LP-48, SRS-LP-49 | code: hooks/check-once.sh | tests: none -->

- `cmd_batch` takes the commit of each task from its slot (`head_of`) and refuses more tasks than `batch.max_tasks`.
- `trial_tree` makes or resets the check folder `TRIAL`, a detached worktree at the goal tip.
- The function squashes each commit onto the stack there and leaves out a task that conflicts or adds nothing.
- With no full check it prints the stack and returns 3.
- Else `passes` checks out a commit of the stack and runs the install command and the full check through `gated` in a heavy place, with a log for each task in the folder `failures`; when the last commit fails, a search in halves finds the first bad task.
- The function then calls the fold of the loop for the tasks before it, compares the folded tip with the checked commit outside the task folder, and calls `record_pass`.
- Where `check-once.sh --source` in the goal worktree names the full check of the profile, `record_pass` writes the output of `check-once.sh --hash` as the pass record of that worktree, so `close` runs no second check on that tree.
- The function then posts the failure with the last 25 lines of the log.

## 7. Task items

#### SDD-7.4 The task form and a new repository
<!-- id: SDD-7.4 | implements: SRS-TK-01, SRS-TK-12, SRS-TK-10, SRS-TK-20, SRS-LP-60 | code: lib/raspy_rules/tiers.py#KEYS, lib/raspy_rules/tiers.py#complete, lib/raspy_rules/projectrecord.py#registry_line | tests: tests/test_project_record.py -->

- `tiers.py` accepts the registry field `tasks` with the values `md` and `json` (`KEYS`), and `complete` gives `md` where a line states none; the record of a folder with no line has `md` also.
- `projectrecord.registry_line` writes the field from `work.tasks` of the project record.
- `bin/new-repo` copies the templates into each new repository: `templates/docs/tasks/task.schema.json`, a copy of the platform schema, and `templates/scripts/check`, which runs the task check.
- The templates hold no decision template and no amendment log, so a new repository starts with none; no test reads this.
- With `--personal` it puts `tasks=json` on the registry line that `--register` writes; each other repository gets `tasks=md`.
- The platform changes no tracker of a registered repository: the form only selects what `tasks new` writes.

## 8. Teams

#### SDD-8.2 Model and agent folder of a Pi seat
<!-- id: SDD-8.2 | implements: SRS-TM-04, SRS-TM-05, SRS-TM-25 | code: pi/seat-guard.mjs | tests: none -->

- `model` runs `raspy-model resolve <role> --runtime openrouter --no-inherit` and returns the model with its effort; an empty answer raises an error.
- `seat_model` maps the seat names of `SEAT_ROLES` to their roles and each other seat to the worker role, and `maker` gives the maker part of a model name, which `rigshape.render` compares for the two overseers.
- `prepare_dir` makes the agent folder with mode 0700, copies an optional Pi model list, and writes `settings.json` so that the extension list ends with the paths of `EXTENSIONS` and of the extra names; it keeps each other setting.
- `prepare` does this for the agent folder of one seat below the OpenRig home, and `main` gives the loop script the verbs `prepare-dir` and `model`.
- The guard extension is the code of area GD and the advice tool is the code of area RT; this item only loads them.

#### SDD-8.4 The rig command and the owner approval
<!-- id: SDD-8.4 | implements: SRS-TM-07, SRS-TM-08, SRS-TM-09 | code: lib/raspy_rules/paths.py#daemon_path, lib/raspy_rules/paths.py#openrig_runtime | tests: none -->

- `bin/rig` builds the paths of the pinned Node and of the OpenRig command below the runtime folder and exits with one line when one is absent.
- It sets the search path of the daemon (`paths.daemon_path`) and sets `OPENRIG_NO_KERNEL` to 1 where the caller set none.
- `rigapproval.needs_approval` is true for `up` with no plan, dry-run or help option.
- `rig_name` takes the first word that is no option, or the `name:` line of a spec file, and accepts only a name of letters, digits, dot, hyphen and underscore.
- `approve` prints the reason and returns false with no name or with no terminal; else it runs the approval helper of the machine (`HELPER`) through `sudo`.
- `bin/rig` then replaces itself with the OpenRig command, with the arguments unchanged.

#### SDD-8.6 Seat start: plan, reuse and placement
<!-- id: SDD-8.6 | implements: SRS-TM-12, SRS-TM-13, SRS-TM-14, SRS-TM-15, SRS-TM-16, SRS-TM-17, SRS-TM-19, SRS-TM-08, SRS-PJ-04, SRS-SC-05 | code: lib/raspy_rules/tiers.py#resolve | tests: tests/test_project_record.py -->

- For `plan` and `start`, `main` reads the rig inventory and looks for the rig name: `development-<runtime>`, `development-<runtime>-<account>`, or the `--rig` name of a control rig.
- One match gives `up <name> --existing`; an archived match, two matches and a cut inventory end the command.
- With no match it chooses the spec: the `rig.yaml` of the team folder when `--rig` names it, the template `engineer.yaml` under the project name written to the state folder (`write_state_file`), a generated spec (`render_openrig_spec`, `render_member`, `write_generated_spec`) for an account or a personal checkout, or the fixed `claude.yaml` or `codex.yaml`.
- `professional` and `personal` read the tier of the folder through `tiers.resolve` and `git_common_dir`; `permissive_seat` adds the policy line and prints the notice.
- `tiers.resolve` also gives the field `off`, and `main` refuses each seat action where that field lists `team`.
- The command runs one time with `--plan`; `start` then calls `rigapproval.approve` and runs the same command with no `--yes`.

## 9. Accounts

#### SDD-9.17 The service keys and the secret readers
<!-- id: SDD-9.17 | implements: SRS-AC-52, SRS-AC-53, SRS-AC-54, SRS-AC-55, SRS-AC-51 | code: lib/raspy_rules/secret.py#read, lib/raspy_rules/secret.py#_owner_read, lib/raspy_rules/secret.py#available, lib/raspy_rules/secret.py#HOW, lib/raspy_rules/secret.py#NAME, lib/raspy_rules/secret.py#OFF, lib/secret.sh | tests: tests/test_paths.py -->

- `_check_entry` accepts a `service` name only on an API key entry with no clients, so `candidates` and `options` do not find it.
- `secret.read` examines the name against `NAME` and reads the file of that name in the folder that `CREDENTIALS_DIRECTORY` gives.
- With no value, `_owner_read` runs the credential helper with `sudo -n` and the request `secret`, only for a member of the group `wheel` and only when `OL_SECRET_LAUNCH_ONLY` is not set.
- `lib/secret.sh` holds `platform_secret`, the same steps for a shell script.
- `cmd_secret` of the helper refuses a terminal as output and an entry with no `owner_read`, writes a journal line and prints the key.
- `available` and `HOW` serve the callers that report a missing secret.

## 10. Sessions

#### SDD-10.22 The installer bundle
<!-- id: SDD-10.22 | implements: SRS-SE-61, SRS-SE-62, SRS-SE-63, SRS-SE-64, SRS-SE-65 | code: lib/raspy_rules/guardrails.py#NAMING_RULE, lib/raspy_rules/guardrails.py#naming_document, lib/raspy_rules/guardrails.py#naming_rule, lib/raspy_rules/guardrails.py#NAMING_CORE | tests: tests/test_title_parts.py -->

- `NAMING_RULE` is `naming_rule` of `NAMING_CORE` and the path of `docs/session-naming.md` of the plugin sessions (`naming_document`, by the home rule of the commands, with the stable tree); without that file it names the document in words (`NAMING_IN_WORDS`).
- `bin/ai-title-bundle` uses `naming_rule(NAMING_IN_WORDS)`, because its text goes to a different machine, and its installer looks for `NAMING_CORE` in the block of a platform home.
- `bin/ai-title-bundle` writes the text of `INSTALLER` with the files of `FILES` as base64 data and with the rule text from `guardrails.NAMING_RULE` and `owner-words.md` of the session entry (the folder that `RASPY_SESSION_ENTRY` names).
- With `--client` it adds the files of `CLIENT_FILES`, the commit rule, the remote rule and the writing standard.
- The installer writes the files below `~/.local/share/raspy-naming`.
- `add_hooks` removes an older copy of a hook from each event and adds one group; `add_rule` puts the rule between two marks and adds none where the block of the platform is present; `write` copies a file to the backup folder and then replaces it.
- `trust_codex` calls `codex_control.trust_hooks`, and `status` lists each absent part.
- With the client option, `add_ste` and `set_git_hooks` add the writing standard and the Git hooks path, and leave a different text or a path of the owner.

#### SDD-10.23 The session length guard
<!-- id: SDD-10.23 | implements: SRS-SE-66, SRS-SE-67, SRS-SE-68 | code: hooks/session-length.sh, pi/session-length.mjs#sessionLengthExtension, hooks/claude-settings.hooks.json | tests: pi/check-session-length.mjs -->

- `hooks/session-length.sh` is a UserPromptSubmit hook of Claude Code and Codex; `hooks/claude-settings.hooks.json` lists it.
- It exits at once for the user that the first line of `/etc/raspy/owner` names, unless `RASPY_LOOP_WORKER` is 1, and it calls `id` by its full path.
- It finds the kind of the transcript, counts with `jq` the user messages that are typed turns, and adds one for the present prompt.
- Above `SESSION_TURN_STOP` (30) it prints a block decision for Codex or exits with 2 for Claude Code; from `SESSION_TURN_WARN` (20) it prints a system message.
- `sessionLengthExtension` in `pi/session-length.mjs` does the same count on the `input` event of a role session and returns `handled` past the limit; it does not count input from an extension.
- `check-session-length.mjs` is its offline check, and `bin/check` of the repository runs it.

#### SDD-10.24 The delivery of the session entry
<!-- id: SDD-10.24 | implements: SRS-SE-69, SRS-SE-70 | code: lib/raspy_rules/guardrails.py#block | tests: none -->

- `guardrails.block` makes the block of the platform for a prompt file.
- For Claude Code its first line imports `skills/develop/SKILL.md` with `@`; for each other client it is a sentence that tells the agent to read and apply that file at session start, on resume and when the task changes.
- `loadRoleResources` in `integrations/pi/role-resources.mjs` reads the same file and puts it in the context files of a role session.
- The two code files belong to other areas; this item names only the part that carries the session entry.

## 13. Skills and method

#### SDD-13.1 The skill links of a home
<!-- id: SDD-13.1 | implements: SRS-SK-01, SRS-SK-02, SRS-SK-03 | code: lib/raspy_rules/guardrails.py#wanted_skills, lib/raspy_rules/guardrails.py#link_skills, lib/raspy_rules/guardrails.py#SKILL_DIRS, lib/raspy_rules/guardrails.py#OURS, lib/raspy_rules/guardrails.py#NoSkill, lib/raspy_rules/guardrails.py#OLD_SKILL_DIRS | tests: tests/test_home_skills.py -->

- `wanted_skills` returns the skill folders that a home gets, by name: each folder with a `SKILL.md` in `skills/` of each plugin of raspy, in `skills/` of the release and in the `skills` folder of each role of the release. A later folder wins, so a skill of the release replaces a plugin skill of the same name.
- For a role it returns the session entry (the skill `develop` of that set) and the entries of the row of the role in `agents/skills.json`. An entry is the path of a skill folder in the release; an entry with no such folder names a skill of the set by its last part. An entry that names no skill raises `NoSkill`, and the command stops before it changes the home.
- `link_skills` goes through the two folders of `SKILL_DIRS` (`.claude/skills`, `.agents/skills`) and makes one symbolic link for each skill, into the release or into the install of raspy. Codex and Pi read `.agents/skills`. In each folder of `OLD_SKILL_DIRS` (`.codex/skills`) it removes each link of ours, and `status` reports such a link.
- A link that points into a platform install (`OURS`) is moved to the wanted folder or, when the home does not get its skill, removed.
- A folder or a link of a different origin stays and gives one note; the function returns the notes and raises no error for them.

#### SDD-13.2 The marked block of the instruction files
<!-- id: SDD-13.2 | implements: SRS-SK-04, SRS-SK-05, SRS-SK-03, SRS-SK-45, SRS-SK-46 | code: lib/raspy_rules/guardrails.py#prompt_files, lib/raspy_rules/guardrails.py#block, lib/raspy_rules/guardrails.py#write_block, lib/raspy_rules/guardrails.py#output_format, lib/raspy_rules/guardrails.py#drop_hand_copies, lib/raspy_rules/guardrails.py#HAND_COPIES, lib/raspy_rules/guardrails.py#owner_words, lib/raspy_rules/guardrails.py#COMMIT_RULE, lib/raspy_rules/guardrails.py#NAMING_RULE, lib/raspy_rules/guardrails.py#BEGIN, lib/raspy_rules/guardrails.py#session_entry, lib/raspy_rules/guardrails.py#machine_values, lib/raspy_rules/guardrails.py#MACHINE_VALUES, skills/develop/SKILL.md, skills/develop/owner-words.md | tests: tests/test_home_skills.py -->

- `prompt_files` lists the instruction files of a home with their kind: `~/.claude/CLAUDE.md`, the `CLAUDE.md` of each folder of `~/.claude-accounts` that holds a settings file, `~/.codex/AGENTS.md`, and `~/.pi/agent/APPEND_SYSTEM.md` when the Pi agent folder exists.
- `session_entry` gives the folder of the session entry: the skill `develop` of the release when the release holds one, else `skills/develop` of this plugin, the public base. The base names the owner, the roles and the machine by general terms, and `skills/develop/owner-words.md` of the plugin shows the form of a word list.
- `machine_values` gives the values file of the release, `skills/develop/machine.md` (`MACHINE_VALUES`), or nothing.
- `block` builds the text between `BEGIN` and `END`: the include or the read instruction for the `SKILL.md` of the session entry, then the values of the machine when the release has them, then `COMMIT_RULE`, `NAMING_RULE` and the words of `owner_words`, which reads `skills/develop/owner-words.md` of the release.
- For the kind `claude` the values and the words are an include of the file in the release; for each other kind they are the text.
- For each kind but `claude`, `output_format` adds the part "Output format" of the session entry.
- `write_block` replaces the text between the two markers or adds the block at the end, drops the copies that `HAND_COPIES` names when the block gives their part, keeps each other line, and writes through a temporary file only when the content differs.
- `bin/ai-title-bundle` imports the two rules for a machine that has no release. It reads the owner's words from the session entry, not from `owner_words`.

#### SDD-13.3 The guards and hooks of a home
<!-- id: SDD-13.3 | implements: SRS-SK-08, SRS-SK-09, SRS-SK-03 | code: lib/raspy_rules/guardrails.py#codex_rules, lib/raspy_rules/guardrails.py#codex_config, lib/raspy_rules/guardrails.py#codex_title_hook, lib/raspy_rules/guardrails.py#codex_guard_hook, lib/raspy_rules/guardrails.py#codex_guard_group, lib/raspy_rules/guardrails.py#codex_guard_hooks, lib/raspy_rules/guardrails.py#codex_guard_status, lib/raspy_rules/guardrails.py#guard_target, lib/raspy_rules/guardrails.py#guard_path, lib/raspy_rules/guardrails.py#pi_title_extension, lib/raspy_rules/guardrails.py#pi_guard, lib/raspy_rules/guardrails.py#hooks_setting, lib/raspy_rules/guardrails.py#hooks_path, lib/raspy_rules/guardrails.py#config_file, lib/raspy_rules/guardrails.py#TITLE_EVENTS, lib/raspy_rules/guardrails.py#sessions_plugin | tests: tests/test_title_parts.py, tests/test_guard_entries.py -->

- `codex_rules` links `~/.codex/rules/default.rules` to `hooks/codex.rules` of the release.
- `codex_config` puts `sandbox_mode = "workspace-write"` above the first table of `~/.codex/config.toml` when no top-level line states the key.
- `sessions_plugin` gives the folder of the plugin sessions by the home rule of the commands: `RASPY_HOME`, else the tree that holds this plugin. The installer takes files from it by path and imports no code of it.
- `codex_title_hook` links `hooks/codex-session-title.py` of the plugin sessions into `~/.codex/hooks` and adds one command group for each event of `TITLE_EVENTS` to `~/.codex/hooks.json`; it does nothing when the installer of the title bundle already put the hook there, and it gives one note and links nothing when the plugin sessions has no such file.
- `codex_guard_hook` puts the `PreToolUse` group of `hooks/codex-hooks.json` (`codex_guard_group`) into `~/.codex/hooks.json`, with the guard script at the stable path (`guard_target`).
- `codex_guard_hooks` finds each hook that names the guard script, and `guard_path` gives its path.
- `codex_guard_hook` adds an absent entry, replaces a hook at a different path or with a different matcher, removes a second copy and keeps each other hook; it gives one note when the entry is new or changed, and it leaves a file that it cannot read.
- `codex_guard_status` gives the line that `status` prints for the entry.
- `pi_title_extension` copies `pi/session-title.mjs` of the plugin sessions to the extensions folder of Pi as a `.ts` file (one note when the file is absent), and `pi_guard` puts `pi/seat-guard.mjs` at the end of the `extensions` list of the Pi settings.
- `hooks_setting` reads `core.hooksPath` from the global Git config of the home (`hooks_path`, `config_file`) and sets it to `hooks/git` of the release when it is not set or points into a platform install.
- Each function returns one note for a file that it left alone.

#### SDD-13.4 The equip command: install and status
<!-- id: SDD-13.4 | implements: SRS-SK-06, SRS-SK-07, SRS-SK-10 | code: bin/ai-guardrails, lib/raspy_rules/guardrails.py#install, lib/raspy_rules/guardrails.py#status, lib/raspy_rules/guardrails.py#main, lib/raspy_rules/roles.py#role_names, lib/raspy_rules/roles.py#role_of, lib/raspy_rules/roles.py#main, lib/raspy_rules/guardrails.py#values_folder, lib/raspy_rules/guardrails.py#words_file | tests: tests/test_roles.py, tests/test_second_machine.py -->

- `bin/ai-guardrails` starts `guardrails.main`, which takes the command `install` or `status` and the options `--home`, `--release`, `--values` and `--role`.
- The one choice of `--role` is the name of the role assistant on this machine: `roles.role_names` reads `~/.config/raspy/roles.json`, keeps each entry of a known role whose name is a lowercase slug, and keeps the generic name for each other role.
- `roles.role_of` gives the role of a name; the menu, the title hook, the session index and the conversations of the plugin sessions use the same module; a shell command such as `new-repo` of the plugin implement runs `roles.py ROLE`, which prints the name of the role.
- The release is the activated one (`paths.install`) unless the option names one, and a release with no `skills` folder ends the command with 1. With `--release none` the release is `None`: `wanted_skills` and `wanted_agents` take nothing from a release, `session_entry` is the base of the plugin rules, and a role ends the command with 1.
- `values_folder` gives the folder of `machine.md` and `owner-words.md`: the one that `--values` names, else `skills/develop` of the release; `machine_values`, `words_file` and `owner_words` read it, and `block` takes it as an argument.
- `install` calls the link step, the Codex steps, the Pi steps, the block step and the Git step in a fixed sequence, and `main` prints each note on the error stream.
- `status` builds the same wanted state and returns one line for each difference; `main` exits with 1 when the list is not empty.
- Each step writes only on a difference, so a second run changes nothing.
- `tests/test_guardrails.py` also holds the tests of the formatter hook `hooks/post-tool-use-format.sh`, which is not a part of this command.

#### SDD-13.10 The schemas, the request and the answer check
<!-- id: SDD-13.10 | implements: SRS-SK-27, SRS-SK-28, SRS-SK-29 | code: lib/raspy_rules/jev.py#load_schema, lib/raspy_rules/jev.py#validate_schema, lib/raspy_rules/jev.py#ALLOWED_TYPES, lib/raspy_rules/jev.py#request_for, lib/raspy_rules/jev.py#systemone_questions, lib/raspy_rules/jev.py#validate_result, lib/raspy_rules/jev.py#score_choice_from_probabilities, lib/raspy_rules/jev.py#JevError, schemas/jev/ | tests: tests/test_jev.py -->

- The schemas are JSON files in `schemas/jev/`.
- `load_schema` refuses a name with a slash or a first dot and calls `validate_schema`, which accepts the version 1, a name equal to the file name, and questions of the types in `ALLOWED_TYPES`.
- `request_for` builds the provider request from the state, the model of the config and `systemone_questions`, which turns each question into its type, its instruction and its criteria.
- `validate_result` compares the answer keys with the question identifiers, examines each choice against the declared options and each number against the range 0 to 1, and returns the clean form with `schema`, `model`, `usage` and `answers`.
- For a score with probabilities, `score_choice_from_probabilities` names the level with the highest probability.
- Each fault raises `JevError`, which `main` prints before it exits with 2.

#### SDD-13.11 The providers, the month limit and the key
<!-- id: SDD-13.11 | implements: SRS-SK-30, SRS-SK-31, SRS-SK-32 | code: lib/raspy_rules/jev.py#decide, lib/raspy_rules/jev.py#assert_budget_allows, lib/raspy_rules/jev.py#usage_status, lib/raspy_rules/jev.py#record_usage, lib/raspy_rules/jev.py#estimate_tokens, lib/raspy_rules/jev.py#read_usage, lib/raspy_rules/jev.py#write_usage, lib/raspy_rules/jev.py#openrouter_provider, lib/raspy_rules/jev.py#answer_schema, lib/raspy_rules/jev.py#command_provider, lib/raspy_rules/jev.py#http_provider, lib/raspy_rules/jev.py#resolve_key, lib/raspy_rules/jev.py#redacted_config, lib/raspy_rules/jev.py#load_config, lib/raspy_rules/jev.py#install_research_config | tests: tests/test_jev.py, tests/test_jev_openrouter.py -->

- `decide` builds the request and, with no fixture answer, calls `assert_budget_allows`, one provider and `record_usage`.
- `assert_budget_allows` takes a file lock, reads the usage record of the month (`usage_status`), and refuses the call when the config is disabled, when the spend has reached `monthly_limit_micros`, or when the spend plus the estimate of `estimate_tokens` passes it; it then marks the record as disabled with the reason.
- `record_usage` adds the cost in millionths of a dollar, which is the `cost` that the provider reports or else the tokens at the configured price; the record is `jev/usage.json` in the state folder and the config is `jev.json` in the config folder, both with the mode 0600.
- `openrouter_provider` posts the questions with a JSON schema of the answer (`answer_schema`) to the address of the local proxy or to `JEV_OPENROUTER_URL`, `command_provider` runs `JEV_COMMAND`, and `http_provider` posts to the configured endpoint with the key of `resolve_key`, which reads `JEV_API_KEY` or the key store through `secret.read`.
- `redacted_config` gives the status only the fact that a key is available, and a provider error reports only the status code.
- When the proxy cannot be reached, the error names the host of `paths.server_host` as the place of the proxy service.
- `install_research_config` writes the default config and also a new empty usage record, so the spend of the month goes back to zero.

#### SDD-13.12 The classifier command and the MCP server
<!-- id: SDD-13.12 | implements: SRS-SK-33, SRS-SK-27, SRS-SK-28 | code: bin/ai-jev, lib/raspy_rules/jev.py#main, lib/raspy_rules/jev.py#serve_mcp, lib/raspy_rules/jev.py#read_json_arg, lib/raspy_rules/jev.py#schema_names | tests: tests/test_jev.py, tests/test_jev_openrouter.py -->

- `bin/ai-jev` starts `jev.main`, which has the commands `list`, `status`, `show`, `request`, `decide`, `mcp`, `install-research` and `import-key-from-env`; the last one stores nothing and ends with 2.
- `read_json_arg` takes JSON as text, as `@file`, or as `-` for standard input.
- `decide` uses the provider `command` when `JEV_COMMAND` is set and `openrouter` in each other case, unless `--provider` names one.
- `serve_mcp` reads one JSON-RPC message for each line, answers `initialize`, `tools/list`, `tools/call` and `ping`, and gives no answer to a notification.
- A tool call loads the schema from the tool name, calls `decide` with the provider `openrouter`, and returns the answer as text or the `JevError` as an error result.

#### SDD-13.17 The private check
<!-- id: SDD-13.17 | implements: SRS-SK-42, SRS-SK-43, SRS-SK-44 | code: bin/raspy-private, lib/raspy_rules/private.py#check, lib/raspy_rules/private.py#kinds_of, lib/raspy_rules/private.py#scan_files, lib/raspy_rules/private.py#scan_commits, lib/raspy_rules/private.py#read_allow, lib/raspy_rules/private.py#words_file, lib/raspy_rules/private.py#word_pattern, lib/raspy_rules/private.py#tracked, lib/raspy_rules/private.py#main | tests: tests/test_private.py -->

- `bin/raspy-private` starts `private.main`, which takes the command `check` and the options `--root`, `--words`, `--allow` and `--range`.
- `tracked` lists the files of the checkout with `git ls-files` (the tracked files and the files that Git would track).
- `kinds_of` examines one line: `HOME`, `NETWORK` and `ACCOUNT` are the three patterns, `PLACEHOLDERS` holds the names that are no person, and `word_pattern` makes one pattern from the word list with a full-word edge on each side.
- `words_file` gives the word list: the file of `RASPY_PRIVATE_WORDS`, else `~/.config/raspy-public/denylist.txt`. `read_allow` reads `.private-allow` of the checkout: a `word` line removes one word from the list, and a `text` line is removed from each line before `kinds_of` reads it.
- `scan_files` examines each path name, each link target and each line of each text file, and `scan_commits` examines the author and the message of each commit of the range (the default is `origin/main..HEAD`).
- `check` prints one line for each hit with its place and its kind, then one line with the counts; it never prints the text of a hit.
- `bin/check` of the repository runs the command first, before each test and each other check.

#### SDD-13.5 The form of a skill file
<!-- id: SDD-13.5 | implements: SRS-SK-11, SRS-SK-49 | code: tests/test_skill_frontmatter.py#front_matter, tests/test_skill_frontmatter.py#skill_files, tests/test_skill_frontmatter.py#CODEX_POLICY, tests/test_skill_frontmatter.py#CODEX_TEXT | tests: tests/test_skill_frontmatter.py -->

- No command holds this rule; the test is the check.
- `skill_files` lists each `SKILL.md` in the `skills` folder of this plugin and of each plugin beside it; a vendor copy is not in such a folder.
- `front_matter` reads the lines between the two `---` lines with the standard library only: a key at the first column with a plain value, a value in quote marks, a list in the JSON form, or a block value. It refuses each other text, for example a plain value that holds a colon and a space.
- The test compares the name with the name of the folder and refuses a description that is empty or ends with the mark of a cut text.
- Where the package `yaml` is installed, the test also compares the result with `yaml.safe_load`.
- For a skill whose front matter has `disable-model-invocation: true`, the test reads `agents/openai.yaml` of the skill (`CODEX_POLICY`) and compares it with `CODEX_TEXT`, the policy that turns off the implicit start in Codex. A skill with no flag has no such file.
- For a ported skill of the plugin method, the port writes the folder name into the front matter and the file `agents/openai.yaml`.

#### SDD-13.18 The owner of the hooks of a machine
<!-- id: SDD-13.18 | implements: SRS-SK-50 | code: hooks/hooks.json, hooks/claude-settings.hooks.json | tests: tests/test_hook_owner.py -->

- `hooks/claude-settings.hooks.json` of the plugin rules has the part `env` with `RASPY_HOOKS=settings` before its hooks. The bootstrap of a machine renders the whole file into the managed settings, so the variable comes with the hooks.
- Each command of `hooks/hooks.json` of the plugins rules, sessions and spec starts with `[ "${RASPY_HOOKS:-}" = settings ] ||`. With the variable the shell ends the command with 0 before the hook starts.
- `tests/test_hook_owner.py` reads the hook files of each plugin beside the plugin rules.

#### SDD-13.19 The hooks of Claude Code in the settings of a user
<!-- id: SDD-13.19 | implements: SRS-SK-51 | code: lib/raspy_rules/guardrails.py#managed_hooks, lib/raspy_rules/guardrails.py#managed_folders, lib/raspy_rules/guardrails.py#wanted_hooks, lib/raspy_rules/guardrails.py#merged_settings, lib/raspy_rules/guardrails.py#claude_hooks, lib/raspy_rules/guardrails.py#claude_hooks_status, lib/raspy_rules/guardrails.py#HOOKS_FILE, lib/raspy_rules/guardrails.py#HOOKS_MARK, lib/raspy_rules/guardrails.py#MANAGED | tests: tests/test_second_machine.py -->

- `managed_hooks` reads the managed settings files of the machine (`managed-settings.json` and each file of `managed-settings.d` in the folders of `MANAGED`, or in the folder that `RASPY_MANAGED_SETTINGS` names for a test) and is true when one names the guard hook of the plugin rules (`HOOKS_MARK`).
- `wanted_hooks` reads `hooks/claude-settings.hooks.json` (`HOOKS_FILE`) and puts the stable path of the install of raspy in place of each `${RASPY_HOME:-...}`.
- `merged_settings` puts the variable of the part `env` into the settings of the user, removes each hook group with a command of the plugins rules or spec, and adds the wanted groups; each other key and group stays.
- `claude_hooks` writes `~/.claude/settings.json` through a temporary file when the merged settings differ, and only when `managed_hooks` is false. `claude_hooks_status` reports a difference.
- `install` calls `claude_hooks` last, and `status` adds the line of `claude_hooks_status`.

<!-- retired: SDD-13.20 -->

#### SDD-13.21 The rules and the skills of Antigravity
<!-- id: SDD-13.21 | implements: SRS-SK-52 | code: lib/raspy_rules/guardrails.py#antigravity_links, lib/raspy_rules/guardrails.py#antigravity_own_skills, lib/raspy_rules/guardrails.py#antigravity, lib/raspy_rules/guardrails.py#antigravity_status | tests: tests/test_antigravity.py -->

- `antigravity_links` makes `~/.gemini/AGENTS.md` a relative link to `.codex/AGENTS.md` of the home, and `~/.gemini/config/skills` a relative link to `.agents/skills` of the home, when the place is empty.
- A place that already is, or links to, its target stays. A different file or link stays also, with one note.
- `antigravity_own_skills` gives the skills folder when it is a real folder; `antigravity_links` then makes one link for each skill in it, with the function that fills the other skill folders.
- `antigravity` runs the links, the guard hook and the deny list (SDD-5.23). `install` calls it after the prompt files, for a home with no role only.
- `antigravity_status` gives one line for each part that is absent or different, and `status` adds these lines for a home with no role.

#### SDD-13.22 The names in a skill file
<!-- id: SDD-13.22 | implements: SRS-SK-53 | code: tests/test_skill_names.py#markdown_files, tests/test_skill_names.py#lines, tests/test_skill_names.py#faults, tests/test_skill_names.py#all_faults, tests/test_skill_names.py#OUTSIDE, tests/test_skill_names.py#RETIRED, tests/test_skill_names.py#KNOWN | tests: tests/test_skill_names.py -->

- No command holds this rule; the test `tests/test_skill_names.py` of the plugin rules is the check.
- The test reads each `.md` file below the `skills` folder of this plugin and of each plugin beside it. It does not read the lines of a fenced code block.
- A skill name is a text in backticks next to the word `skill` or `skills`, and a text of the form `/name` in backticks. It must be the name of a skill folder of a plugin. The set `OUTSIDE` holds the skills that a different product gives.
- A command name is the first word of a text in backticks that starts with `raspy-` or `ai-`, and the word `ghx`. It must be the name of a file in a `bin` folder of a plugin.
- A file is the target of a Markdown link that is not a web address and not an anchor. The test resolves it from the folder of the file that holds the link.
- `RETIRED` is the list of the terms that fail in each place, each with the name that replaces it.
- `KNOWN` is a list of faults that do not fail, each as the file and the name. A row that the test does not find fails, so that the list holds no old row. The list is empty when no skill has a fault.

## 14. Release and machine

#### SDD-14.4 The places of the platform on a machine
<!-- id: SDD-14.4 | implements: SRS-RL-10, SRS-RL-11, SRS-RL-12 | code: lib/raspy_rules/paths.py#share, lib/raspy_rules/paths.py#install, lib/raspy_rules/paths.py#checkout, lib/raspy_rules/paths.py#pi_runtimes, lib/raspy_rules/paths.py#openrig_runtime, lib/raspy_rules/paths.py#daemon_path, lib/raspy_rules/paths.py#SEAT_BIN, lib/raspy_rules/paths.py#node_platform, lib/raspy_rules/paths.py#expand, lib/raspy_rules/paths.py#machine, lib/raspy_rules/paths.py#machine_file, lib/raspy_rules/paths.py#rigs, lib/raspy_rules/paths.py#server_host, lib/raspy_rules/paths.py#stable_tree | tests: tests/test_paths.py, tests/test_stable_home.py -->

- `paths.py` is the one module that knows the places.
- `share`, `install` and `checkout` return the shared folder, the active release and the checkout of the owner: the variable `RASPY_MACHINE_<NAME>`, else its line in `/etc/raspy/machine` (`machine_file`), else `None`; `install` is `current` of the shared folder when only the shared folder is given. `rigs` returns the folder of the rig folders. `pi_runtimes` and `openrig_runtime` are folders of the shared folder, or `None`.
- `settings`, `state` and `system` return `~/.config/raspy`, `~/.local/state/raspy` and `/etc/raspy`; no function reads an older name.
- `daemon_path` builds the command path of the OpenRig daemon: the folder `SEAT_BIN` when it exists, then the given folders, then the path of the caller.
- `node_platform` gives the name of the Node distribution of the machine for the pinned runtime.
- `stable_tree` gives the name of the tree that holds the plugins for a path that goes into a home or a settings file: for a release folder `<root>/releases/<name>` that the link `<root>/current` resolves to, it gives `<root>/current`; for each other tree, the tree itself.
- `guardrails.PLUGIN` is the plugin rules below that stable tree, and `guardrails.RELEASES` is the folder of the releases, so that a link into an older release counts as a link of ours and is replaced.
- `server_host` gives the host name of the server as a client machine reaches it: `RASPY_SERVER_HOST`, else `server`.
- `expand` expands a shell text with `${NAME:-default}` as a shell does.
- `tests/test_paths.py` also holds one test of the credential reader, which belongs to the accounts area.

#### SDD-14.5 How a command runs from the release
<!-- id: SDD-14.5 | implements: SRS-PJ-08 | code: lib/raspy_rules/paths.py#install, hooks/claude-settings.hooks.json, hooks/codex-hooks.json | tests: tests/test_paths.py -->

- Each command file of `bin` that loads the library resolves the links of its own path (`resolve` in Python, `readlink -f` in shell) and takes the library from that platform folder, so a link on the command path to `current/bin/<command>` runs the code of one release.
- The hook settings of Claude Code and of Codex name each hook below the raspy tree as `${RASPY_HOME:-/opt/raspy/current}/plugins/rules/hooks/<file>`; the session start hook of Claude Code names `plugins/rules/bin/raspy-project` of the same tree.
- The menu starts each tool with `tool`, from its own platform folder, and `upgrade_if_released` moves an open menu to the active release (T13).
- `stale_release` of the diagnostic command finds a skill link that points into a different release or into the checkout.
- This repository makes no link on the command path; the setup of the machine makes them.

#### SDD-14.27 Managed hook settings and equipped homes
<!-- id: SDD-14.27 | implements: SRS-MA-44, SRS-MA-45, SRS-MA-46, SRS-MA-47, SRS-MA-49, SRS-SK-01, SRS-SK-02, SRS-SE-68 | code: hooks/claude-settings.hooks.json, lib/raspy_rules/guardrails.py#install | tests: none | gap: #40 -->

- The step "guardrails" writes the name of the owner to `/etc/raspy/owner` with mode 644.
- When the release has `hooks/claude-settings.hooks.json` and `bin/ai-guardrails`, it replaces each `${RASPY_HOME:-...}` default with the fixed path of `current` with `jq`, and installs the result as one file of the machine layer in the managed settings folder of Claude Code only when the first pre-tool hook then names that fixed path.
- It runs `ai-guardrails install` as the owner for his home and as each agent user with `--role`.
- The step "models" installs `etc/models.md` as the model file of the machine, owned by root with mode 644.
- No code of the platform renders the managed settings; `lib/raspy_rules/guardrails.py` leaves the hooks to this step.

#### SDD-14.28 Role agent files in the owner home
<!-- id: SDD-14.28 | implements: SRS-MA-48 | code: lib/raspy_rules/guardrails.py#wanted_skills, lib/raspy_rules/guardrails.py#link_agents, lib/raspy_rules/guardrails.py#wanted_agents | tests: none -->

- The release holds a role file for the engineering role and for the systems role.
- For the home of the owner (`install` with no role), `link_agents` makes `~/.claude/agents/<role>.md` a link to `agents/<role>/role.md` of the release for each role that `wanted_agents` finds, so that `claude --agent` with the role name finds the role file through the link `current`.
- A role with no `role.md` gets no link, and a role home gets no agent links.
- A real file or a link outside a platform install with that name stays, and `install` gives a note for it.
- A platform link to a role file that is gone is removed; other links stay.
- `status` lists each agent link that does not point to its role file.
- `wanted_skills` links the skill that each role file names into the home of the owner.
- `check_agents` in `ai-env doctor` reports each broken link of the agent folder and each role with no link.
- `tests/test_guardrails.py` and `tests/test_doctor.py` prove the item.
