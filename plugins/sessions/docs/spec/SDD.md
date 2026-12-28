# Software Design Description

How the plugin sessions is built to meet each requirement of [SRS.md](SRS.md), item by item, with the code and tests that carry it.

## Document control

| Field               | Value |
| ------------------- | ----- |
| Product             | sessions, a plugin of raspy |
| Scope               | The design of each area of the SRS, with one chapter for each section or group of sections. |
| Authority           | This document decides how the plugin is built in its scope. Where code and this document disagree, one is wrong; say which. |
| Companion documents | [SRS.md](SRS.md) states what the plugin must do. |
| Change control      | A change of the design edits the exact lines in the same commit as the code. Git records the change. |

## Conventions

- Each item is a `#### SDD-<section>.<n> Title` heading.
- A trace comment follows it: `<!-- id: SDD-x.y | implements: XX-nn | code: path#Symbol | tests: path or none | status: ... -->`.
- A cited item is never renumbered; new items are appended. A number that is absent is an item of the machine that installs the plugin, or of a different plugin.
- The code and test paths name only the files of this plugin. An item whose design also has files of the machine keeps them in the specification of the machine.
- This document adds no behavior. A behavior that no SRS item requires goes to the SRS first.

## 4. Source control

#### SDD-4.5 The start of a goal
<!-- id: SDD-4.5 | implements: SRS-SC-03, SRS-SC-30, SRS-SC-44, SRS-SC-45 | code: lib/raspy_sessions/workspace.py#loop_argv | tests: tests/test_workspace.py -->

- The verb `start` of `implement.sh` refuses when the ledger has an open goal (the file `rig-branch`), when the name does not match the pattern of type and slug, and when a local branch has the name.
- It fetches the base where the tasks are issues, and runs `git worktree add -b` to cut the goal branch from `base_tip` into the folder `rig-<type>-<slug>` below `.claude/worktrees`.
- It writes `rig-branch` and `rig-base`, writes the steer `pause` where no steer exists, and prints the plan.
- A closed ledger of the same name moves to a numbered folder.
- The verb does not read the tier, so a tier 1 goal gets a branch as each other goal.
- `loop_argv` of the workspace command examines the name before it starts the loop.

#### SDD-4.21 The project catalog
<!-- id: SDD-4.21 | implements: SRS-SC-91, SRS-SC-92, SRS-SC-93, SRS-SC-37 | code: lib/raspy_sessions/workspace.py#catalog, lib/raspy_sessions/workspace.py#project_id, lib/raspy_sessions/workspace.py#identity, lib/raspy_sessions/workspace.py#dev_root_candidates, lib/raspy_sessions/workspace.py#relocated_checkout, lib/raspy_sessions/workspace.py#find_project, bin/ai-work | tests: tests/test_workspace.py -->

- `catalog` in `workspace.py` reads each registry line with `tiers.read_conf`, the one parser of the registry, and makes one project: `project_id` gives a slug of the repository name and eight characters of its SHA-256, and `identity` gives the common Git folder.
- A second line with the same name or the same identity raises an error.
- With `--dev-root`, `dev_root_candidates` lists the folders with `.git` directly below the root and one folder below it; `relocated_checkout` looks in that list for a checkout that is gone, and each candidate with a new identity becomes a project with `loop_enabled` false.
- The group of a project is its first folder below the root, else the owner part of its name.
- `find_project` takes the identifier, the name or the checkout and needs exactly one match.
- `bin/ai-work` only starts `main` of the module.

#### SDD-4.22 The session list of a project
<!-- id: SDD-4.22 | implements: SRS-SC-94 | code: lib/raspy_sessions/workspace.py#session_rows, lib/raspy_sessions/workspace.py#main | tests: tests/test_workspace.py -->

- `session_rows` reads each manifest file of the session index that has a valid identifier and the present version.
- It takes `identity` of the working folder of the session, with a cache for each folder, and finds the project with that identity; a folder that is gone or relative gives no project.
- It keeps six fields and the title of each row: the title of the owner, the native title or the title from the transcript. With `subagents=False` it leaves out the threads of Codex subagents before it cuts the list. It sorts by the update time and cuts the list at the limit.
- `main` refuses a limit outside 1 to 200.
- The function opens no native transcript and makes no folder.

#### SDD-4.23 The loop bridge of the workspace command
<!-- id: SDD-4.23 | implements: SRS-SC-95 | code: lib/raspy_sessions/workspace.py#loop_argv, lib/raspy_sessions/workspace.py#VERBS, lib/raspy_sessions/workspace.py#main, bin/ai-work | tests: tests/test_workspace.py -->

- `loop_argv` builds the argument list for `implement.sh` (the command `raspy-implement`) from a project of the catalog.
- It refuses a project with `loop_enabled` false or with no checkout, a verb outside `VERBS`, a start with no valid goal branch name, and each selector that is not `only` or `skip` with positive numbers after the go verb.
- `main` runs the list with `subprocess.run` and no shell, and it sets the registry variable to the registry that the catalog read; with `--dry-run` it prints the list.
- The menu (`bin/ai`) and the goal forge start the same `implement.sh`, so the ledger, the lock and the steer are shared.

#### SDD-4.24 The projection for the team tool
<!-- id: SDD-4.24 | implements: SRS-SC-96 | code: lib/raspy_sessions/workspace.py#sync_openrig, lib/raspy_sessions/workspace.py#safe_path, lib/raspy_sessions/workspace.py#atomic, lib/raspy_sessions/workspace.py#digest | tests: tests/test_workspace.py -->

- `sync_openrig` refuses a target that is a symbolic link or inside a Git repository, makes the folder, and holds a file lock for the run.
- It builds each file in memory: `workspace.yaml`, and for each project `project.yaml` and `SPEC.md`; the two YAML files are written as JSON, which is valid YAML.
- Before a write, `safe_path` examines each path for a symbolic link and a wrong type, and each file that exists is compared with its hash in the receipt `.ai-work-projection.json`; a difference raises an error.
- `atomic` writes each changed file through a temporary file, and the receipt gets the new hashes (`digest`).
- The function deletes nothing.

## 8. Teams

#### SDD-8.7 A seat on a named account
<!-- id: SDD-8.7 | implements: SRS-TM-18, SRS-TM-19, SRS-TM-20, SRS-AC-07, SRS-AC-22 | code: lib/raspy_sessions/accounts.py#configuration_check, lib/raspy_sessions/registry.py#resolve | tests: none -->

- `resolve_account_plan` runs in the process of the launcher: it calls `accounts.configuration_check` on the folder and then `registry.resolve` with the provider of the runtime (`PROVIDER`), the client and the named account.
- A refusal of one of the two ends the command with status 2 and the reason, before the inventory call.
- Its answer holds the selected account, the reason and a member of runtime and folder, with no home path.
- `main` renders the member into `development-<runtime>-<account>.yaml` in the state folder with mode 0600, and it removes `CODEX_HOME` and `CODEX_THREAD_ID` from the environment of each child; `worker_seat` calls the same function for a worker seat on an account.
- After the start, `seat_names` reads the sessions of the rig and `record_seat_account` writes one file for each seat in the `seats` folder of the usage records, through a temporary file and a rename.

## 9. Accounts

#### SDD-9.1 The registry file and its checks
<!-- id: SDD-9.1 | implements: SRS-AC-01, SRS-AC-02, SRS-AC-03 | code: lib/raspy_sessions/registry.py#load, lib/raspy_sessions/registry.py#_check_entry, lib/raspy_sessions/registry.py#merge, lib/raspy_sessions/registry.py#paths, lib/raspy_sessions/registry.py#TEMPLATE, lib/raspy_sessions/registry.py#SECRET_WORDS, lib/raspy_sessions/registry.py#RENAMED, lib/raspy_sessions/registry.py#get, lib/raspy_sessions/registry.py#ids, bin/ai-account, lib/raspy_sessions/accounts.py#main | tests: tests/test_registry.py -->

- `load` reads the registry of the machine at the path that `paths` gives, or the template `config/accounts.json` of the installed platform release when the machine has none.
- It accepts only version 2 and gives each entry to `_check_entry`, which examines the necessary fields, the kind, the clients, the billing map, the bound folders, the service name and each field name against `SECRET_WORDS`.
- `load` then refuses a name that occurs two times and a provider with two defaults.
- `merge` copies the template and puts back the expected identity of each account of the machine copy, with `RENAMED` for an older name.
- `ai-account list` prints the entries; the installer that calls `merge` is not in this repository.
- The tests use the fixed list `tests/support/accounts.json` through the variable `RASPY_ACCOUNTS_TEMPLATE`.

#### SDD-9.2 The folders that bind an account
<!-- id: SDD-9.2 | implements: SRS-AC-04, SRS-AC-05, SRS-AC-06 | code: lib/raspy_sessions/registry.py#for_place, lib/raspy_sessions/registry.py#within, lib/raspy_sessions/registry.py#candidates, lib/raspy_sessions/registry.py#resolve, lib/raspy_sessions/registry.py#MODEL_PROVIDERS, lib/raspy_sessions/registry.py#_check_entry | tests: tests/test_registry.py -->

- `for_place` returns the entries whose `places` hold the work folder, and when it finds none it returns only the entries with no `places`.
- `within` compares real paths by whole folder names.
- `candidates` applies `for_place` to the entries of the provider and client, except when `resolve` passes `anywhere`: a named account whose provider is in `MODEL_PROVIDERS`.
- `resolve` refuses a named account that is not in the candidate rows and says which accounts serve the folder.
- `_check_entry` refuses a bound entry that is a default or has a folder that is not absolute.

#### SDD-9.3 The resolver and its candidates
<!-- id: SDD-9.3 | implements: SRS-AC-07, SRS-AC-08, SRS-AC-09, SRS-AC-10, SRS-AC-11, SRS-AC-12, SRS-AC-13, SRS-AC-14, SRS-AC-15 | code: lib/raspy_sessions/registry.py#candidates, lib/raspy_sessions/registry.py#resolve, lib/raspy_sessions/registry.py#billing, lib/raspy_sessions/registry.py#KIND_BILLING, lib/raspy_sessions/registry.py#signed_in, lib/raspy_sessions/registry.py#signin, lib/raspy_sessions/registry.py#credential_client, lib/raspy_sessions/registry.py#options, lib/raspy_sessions/registry.py#Refused, lib/raspy_sessions/accounts.py#_resolve | tests: tests/test_registry.py, tests/test_account_selection.py -->

- `candidates` makes one row for each account of the provider that serves the client: the billing from `billing`, the remainder from `remaining`, the usage line and one state.
- The state is `other billing` when the billing differs from that of the default account, `not signed in` when `signed_in` finds no verified sign-in record, `exhausted` when the remainder is zero, else `eligible`.
- `resolve` with a name takes that row, refuses a metered row without `metered_ok` and refuses each state that is not `eligible`.
- Without a name it refuses when each row is metered, keeps the eligible rows that are not metered, and sorts the rows with a known remainder by the remainder and then by the default mark; rows with no remainder come after them.
- With no eligible row it raises `Refused` with the state of each row.
- `ai-account resolve` and `ai-account options` print the result, and the launcher asks the same function through `cmd_resolve` of the credential helper.

#### SDD-9.4 The rotation record
<!-- id: SDD-9.4 | implements: SRS-AC-16, SRS-AC-18, SRS-AC-11 | code: lib/raspy_sessions/registry.py#resolve, lib/raspy_sessions/registry.py#_record, lib/raspy_sessions/registry.py#_named, lib/raspy_sessions/registry.py#_last_path, lib/raspy_sessions/registry.py#rotations_path, lib/raspy_sessions/registry.py#append_line, lib/raspy_sessions/registry.py#NAME | tests: tests/test_registry.py -->

- `resolve` reads the last choice from the file `last-<provider>-<client>` in the state folder with `read_safe` and accepts it only when `_named` finds it in the registry.
- When it differs from the new choice, `_record` appends one line to `rotations.log`; the line names `who` when `who` is a plain name.
- `resolve` then writes the new choice with `write_atomic`.
- Each write fails without an error for a user that cannot write the state folder, so only the resolver that runs as root records a change.
- A choice of a bound account returns before these steps.

#### SDD-9.5 The selection of the owner
<!-- id: SDD-9.5 | implements: SRS-AC-19, SRS-AC-20, SRS-AC-07, SRS-AC-63 | code: lib/raspy_sessions/accounts.py#select, lib/raspy_sessions/accounts.py#selection, lib/raspy_sessions/accounts.py#selection_path, lib/raspy_sessions/accounts.py#_resolve, lib/raspy_sessions/accounts.py#session_account, lib/raspy_sessions/accounts.py#SESSION_EMAIL, lib/raspy_sessions/accounts.py#main | tests: tests/test_account_selection.py -->

- `select` examines that the account has a verified sign-in record for one of its clients and writes the name for its provider into the selection file with a rename.
- The file is `account-selection.json` in the configuration folder of the user; `RASPY_ACCOUNT_SELECTION` moves it.
- `--clear` removes one provider or all.
- `session_account` reads `CLAUDE_CODE_USER_EMAIL` and returns the Anthropic account with the Claude client whose `expected_identity`, or whose verified sign-in identity, is that email, with no difference of case; else `None`.
- `_resolve` gives `registry.resolve` the account of the launch, else the account of the session, else the selected account, and sets the reason to the account of the session or the selection of the owner.
- `main` gives the account of the session to the launcher as `OL_ACCOUNT` when `run` names no account, and `session` prints it.
- `selection` raises an error for a file that is not a map of text values, and `main` turns it into exit 2.

#### SDD-9.6 The launch guards and the run command
<!-- id: SDD-9.6 | implements: SRS-AC-21, SRS-AC-22, SRS-AC-23 | code: lib/raspy_sessions/accounts.py#conflicts, lib/raspy_sessions/accounts.py#CONFLICTS, lib/raspy_sessions/accounts.py#DEFAULT_ADDRESSES, lib/raspy_sessions/accounts.py#default_address, lib/raspy_sessions/accounts.py#configuration_check, lib/raspy_sessions/accounts.py#FORBIDDEN_OVERRIDES, lib/raspy_sessions/accounts.py#default_model, lib/raspy_sessions/accounts.py#launch_user, lib/raspy_sessions/accounts.py#main, bin/ai-account | tests: tests/test_account_selection.py -->

- `ai-account run` accepts only the clients `claude` and `codex`.
- `default_address` is true for a variable of `DEFAULT_ADDRESSES` whose value, without a last `/`, is the default address of its provider; `run` gives the launcher no such variable.
- `conflicts` lists the variables of the environment that are in `CONFLICTS` or start with a provider prefix, except a default address, and `configuration_check` reads the client settings files of the work folder and of each folder above it for a word of `FORBIDDEN_OVERRIDES`; each finding raises `Refused`.
- `default_model` asks `raspy-model`, by its name on the command path, for the model of the line `judgment and prose`.
- `launch_user` gives the user for the launcher: `RASPY_LAUNCH_USER`, else the user that runs the command.
- `main` then replaces the process with the launcher command `agent USER CWD --` and gives it `OL_MODEL`, the named `OL_ACCOUNT` and the `RASPY_SESSION_` variables; it does not resolve and holds no credential.
- `resolve_account_plan` of `bin/ol-workspace` runs the same `configuration_check` before it asks `registry.resolve` for a seat.
- The launcher command is not in this repository.

#### SDD-9.7 The sign-in command and the status table
<!-- id: SDD-9.7 | implements: SRS-AC-37, SRS-AC-36, SRS-AC-25 | code: lib/raspy_sessions/registry.py#status, lib/raspy_sessions/registry.py#table, lib/raspy_sessions/accounts.py#status, lib/raspy_sessions/accounts.py#load, lib/raspy_sessions/accounts.py#runtime, lib/raspy_sessions/accounts.py#main | tests: tests/test_registry.py -->

- `bin/ol-login` is the command of the owner.
- `root` starts the credential helper: with `sudo -n` for `verify` and `usage`, and through the entry point `ol-login-root-admin`, where `sudo` asks for the password, for `signin` and `signout`.
- `status` and `menu` call `refresh` (a check and a usage refresh that keeps a reading younger than ten minutes) and print `registry.table(registry.status(...))`.
- `registry.status` makes one row for each account and client from the sign-in record and the usage reading, and `table` writes `yes (you)` for a credential whose identity only the owner confirmed.
- `ai-account status` prints the same table, and `ai-account status <account>` prints the older view of one account from `accounts.status`, which uses `accounts.load` and `accounts.runtime`.

#### SDD-9.17 The service keys and the secret readers
<!-- id: SDD-9.17 | implements: SRS-AC-52, SRS-AC-53, SRS-AC-54, SRS-AC-55, SRS-AC-51 | code: lib/raspy_sessions/registry.py#service, lib/raspy_sessions/registry.py#SERVICE_NAME, lib/raspy_sessions/registry.py#_check_entry | tests: tests/test_registry.py -->

- `_check_entry` accepts a `service` name only on an API key entry with no clients, so `candidates` and `options` do not find it.
- `secret.read` examines the name against `NAME` and reads the file of that name in the folder that `CREDENTIALS_DIRECTORY` gives.
- With no value, `_owner_read` runs the credential helper with `sudo -n` and the request `secret`, only for a member of the group `wheel` and only when `OL_SECRET_LAUNCH_ONLY` is not set.
- `lib/secret.sh` holds `platform_secret`, the same steps for a shell script.
- `cmd_secret` of the helper refuses a terminal as output and an entry with no `owner_read`, writes a journal line and prints the key.
- `available` and `HOW` serve the callers that report a missing secret.

#### SDD-9.18 The usage reading and its safe read
<!-- id: SDD-9.18 | implements: SRS-AC-57, SRS-AC-58, SRS-AC-59, SRS-AC-60, SRS-AC-09 | code: lib/raspy_sessions/registry.py#read_safe, lib/raspy_sessions/registry.py#read_json, lib/raspy_sessions/registry.py#READ_LIMIT, lib/raspy_sessions/registry.py#clean, lib/raspy_sessions/registry.py#_num, lib/raspy_sessions/registry.py#reading, lib/raspy_sessions/registry.py#windows, lib/raspy_sessions/registry.py#remaining, lib/raspy_sessions/registry.py#describe, lib/raspy_sessions/registry.py#write_atomic | tests: tests/test_registry.py, tests/test_usage.py -->

- One reading is the file `<account>.json` in the usage folder.
- `read_safe` opens it with no link follow and no wait, and returns nothing for a file that is not ordinary, has a second name or is longer than `READ_LIMIT`; `read_json` returns nothing for text that is no JSON.
- `clean` drops a window, a capture time or a credit value that `_num` finds out of range.
- `windows` keeps the windows whose reset time is in the future, `remaining` returns 100 minus the highest used percent or the share of the credits that is left, and `describe` writes the line with the age.
- `write_atomic` writes a new file with a random name and renames it over the old name.

#### SDD-9.20 The usage view and the seat readings
<!-- id: SDD-9.20 | implements: SRS-AC-61, SRS-AC-62, SRS-AC-57 | code: lib/raspy_sessions/usage.py#unified_view, lib/raspy_sessions/usage.py#absorb, lib/raspy_sessions/usage.py#openrig_seat_readings, lib/raspy_sessions/usage.py#seat_account, lib/raspy_sessions/usage.py#_row, lib/raspy_sessions/usage.py#table, lib/raspy_sessions/usage.py#rotations, lib/raspy_sessions/usage.py#main, lib/raspy_sessions/usage.py#_parse_iso, bin/ai-usage | tests: tests/test_usage.py, tests/test_registry.py -->

- `unified_view` first calls `absorb` with `openrig_seat_readings`.
- That function reads the status line cache of OpenRig, keeps the seats whose runtime is Claude Code in the read-only database of OpenRig, and takes the account of each seat from the file that the seat launcher wrote (`seat_account`).
- `absorb` writes a seat reading into the usage folder only when it has a current window and is newer than the record.
- `_row` gives each account a state from the sign-in record and `registry.remaining`, and `table` adds the last five lines that `rotations` reads from the rotation record.
- `bin/ai-usage` starts `main`, which prints the table or the JSON view.

## 10. Sessions

#### SDD-10.1 The store of the session index
<!-- id: SDD-10.1 | implements: SRS-SE-04, SRS-SE-11, SRS-SE-12, SRS-SE-13, SRS-SE-14 | code: lib/raspy_sessions/store.py#Store, lib/raspy_sessions/store.py#session_id, lib/raspy_sessions/store.py#check_id, lib/raspy_sessions/store.py#RevisionConflict, lib/raspy_sessions/store.py#MAX_HANDOFF, lib/raspy_sessions/store.py#default_root, lib/raspy_sessions/__init__.py | tests: tests/test_sessions.py -->

- `Store` keeps the state below one root: the folders `manifests`, `handoffs`, `events`, `locks` and `text`, and the file `sources.json`.
- `session_id` makes the identifier from the client name and the first 20 hex characters of a SHA-256 of the client, the native store and the native identifier; `check_id` refuses each other form.
- `put` runs under the lock of the caller, compares the expected revision, adds one to the revision and replaces the file through `_write_atomic` (a temporary file with a dot name, `fsync`, `os.replace`).
- `event` writes one file with a unique name for each change, and `write_handoff` refuses a text above `MAX_HANDOFF`.
- The folders have the mode 0750 and the files 0640, so the group of the owner can read and other users cannot.
- `lib/raspy_sessions/__init__.py` holds only the description line of the package.

#### SDD-10.2 The adapters of the native stores
<!-- id: SDD-10.2 | implements: SRS-SE-01, SRS-SE-02, SRS-SE-03, SRS-SE-06 | code: lib/raspy_sessions/adapters.py#discover, lib/raspy_sessions/adapters.py#Source, lib/raspy_sessions/adapters.py#_rec, lib/raspy_sessions/adapters.py#read_codex, lib/raspy_sessions/adapters.py#_codex_rollouts, lib/raspy_sessions/adapters.py#_codex_transcript, lib/raspy_sessions/adapters.py#_codex_subagent, lib/raspy_sessions/adapters.py#read_claude, lib/raspy_sessions/adapters.py#read_pi, lib/raspy_sessions/adapters.py#pi_roots | tests: tests/test_sessions.py, tests/test_session_text.py -->

- `discover` returns one `Source` for each native store of a home: the Codex home, the Pi roots of `pi_roots`, the Claude Code home and the account homes that the older account file of the home names.
- Each reader yields records through `_rec`, which keeps single values only.
- `read_codex` opens the newest state database read-only and examines its columns, with the rollout files and the index file as the second choice; `_codex_rollouts` reads the first line of each rollout file, and `_codex_subagent` finds the thread of a subagent from its source; `read_claude` reads the session index of each project and then the first 40 lines or 256 KiB of each transcript that the index does not name; `read_pi` reads the head of each session file.
- Codex compresses an older rollout file and adds `.zst` to its name, but the state database keeps the first name. For a thread of the state database, `_codex_transcript` gives the transcript path: the rollout path of the database, or the same path with `.zst`. A thread with neither file gets no transcript path. `_codex_rollouts` reads each `rollout-*.jsonl` file and each `rollout-*.jsonl.zst` file.
- A store that an earlier scan found and that is absent now becomes a source that raises `FileNotFoundError`.
- No reader opens a credential file.

#### SDD-10.3 The scan and the status
<!-- id: SDD-10.3 | implements: SRS-SE-01, SRS-SE-05, SRS-SE-06, SRS-SE-10 | code: lib/raspy_sessions/sessions.py#scan, lib/raspy_sessions/sessions.py#KEPT, lib/raspy_sessions/sessions.py#MERGED | tests: tests/test_sessions.py -->

- `scan` reads each source and stops at the limit.
- For each record it takes the lock, copies the fields of `KEPT` from the old record, sets the fields of `MERGED`, and sets the status: `stale` for an absent transcript and `unknown` for each other record.
- It writes the record and a `scan` event only when a field changed.
- When the source was read in full, each record of that source that the scan did not see is read again under its lock and becomes `stale` with a `missing` event.
- A source that raises gets the state `error` or `unavailable`, and its records stay; `save_sources` keeps the report.

#### SDD-10.4 The commands list, title and handoff
<!-- id: SDD-10.4 | implements: SRS-SE-07, SRS-SE-08, SRS-SE-09, SRS-SE-11, SRS-SE-12 | code: bin/ai-session, lib/raspy_sessions/sessions.py#main, lib/raspy_sessions/sessions.py#title_of, lib/raspy_sessions/sessions.py#when_of, lib/raspy_sessions/sessions.py#load, lib/raspy_sessions/sessions.py#jev_rank_sessions | tests: tests/test_sessions.py -->

- `bin/ai-session` starts `sessions.main`.
- `list` filters by client and owner, compares the search text with the two titles, the derived title, the native identifier, the working directory and the owner, sorts by `when_of` and cuts to the limit.
- `jev_rank_sessions` gives the first 30 matches to the `ai-jev` classifier and keeps the order on each failure.
- `title` writes `title_override` (200 characters) with the optional expected revision and a `title` event.
- `handoff` prints the kept text, or reads at most `MAX_HANDOFF` plus one byte and calls `write_handoff`.
- `main` gives exit status 3 for `RevisionConflict` and exit status 1 for each other error.

#### SDD-10.5 Export and ingest of agent homes
<!-- id: SDD-10.5 | implements: SRS-SE-15, SRS-SE-16, SRS-SE-17 | code: lib/raspy_sessions/sessions.py#export, lib/raspy_sessions/sessions.py#ingest, lib/raspy_sessions/sessions.py#agents, lib/raspy_sessions/sessions.py#readable | tests: tests/test_session_text.py -->

- `export` runs `adapters.discover` on one home and prints one JSON line for each record, an error line for a source that fails and a `done` line for a source that is complete; `readable` adds the text when the transcript changed at or after `--since`.
- `agents` gives the names of the roles assistant, ops and engineer on this machine, from `raspy_rules.roles.role_names` (the file `roles.json`; the generic names are the default).
- `ingest` accepts only a name of `agents`, groups the lines by source, makes one `Source` with the key `AGENT:SOURCE` for each and gives them to `scan`; a source with no `done` line raises, so its records stay.
- It sets `launch` on a record whose derived change time is at or after `--launch-since`.
- The `scan` command removes the sources of agents from the list of earlier sources, so a scan of the home of the owner does not call them absent.

#### SDD-10.6 The readable transcript and the mask
<!-- id: SDD-10.6 | implements: SRS-SE-20, SRS-SE-21, SRS-SE-22 | code: lib/raspy_sessions/transcript.py#render, lib/raspy_sessions/transcript.py#mask, lib/raspy_sessions/transcript.py#has_secret, lib/raspy_sessions/transcript.py#SECRETS, lib/raspy_sessions/transcript.py#READERS, lib/raspy_sessions/transcript.py#open_native, lib/raspy_sessions/transcript.py#damaged, lib/raspy_sessions/sessions.py#show_text, lib/raspy_sessions/sessions.py#_attach_text, lib/raspy_sessions/sessions.py#readable | tests: tests/test_session_text.py -->

- `transcript.render` takes a client and a path and returns the text and the facts that the transcript states: the title, the working directory, the model, the account, the first time and the last time.
- One reader for each client (`READERS`) writes the turns through `_Out`: a heading for each change of role, one arrow line for a tool call with its main argument, and a clipped result.
- The readers leave out thinking blocks, meta lines and injected context, and a Pi compaction shows its summary.
- `open_native` opens a transcript file, and a file with the suffix `.zst` through the zstd module of Python 3.14. With an older Python, or with a file that `damaged` finds cut or damaged, the reader raises `OSError` and the session gets no text.
- `mask` replaces each match of `SECRETS` with `[secret hidden]`, and `has_secret` answers with one joined pattern if `mask` changes a text.
- `_attach_text` in the scan renders a local transcript only when its change time differs from the kept one, and writes the text to `text/<id>.md`.
- `show_text` prints the title, the facts line, the resume line, the handoff and the text; `show --json` prints the record with the handoff and the count of events.

#### SDD-10.7 The resume plan
<!-- id: SDD-10.7 | implements: SRS-SE-23, SRS-SE-24, SRS-SE-25, SRS-SE-26, SRS-SE-27, SRS-SE-28 | code: lib/raspy_sessions/sessions.py#resume_plan, lib/raspy_sessions/sessions.py#agent_resume_plan, lib/raspy_sessions/sessions.py#metered_through_pi, lib/raspy_sessions/sessions.py#resume_environment, lib/raspy_sessions/sessions.py#NATIVE_ID_RE, lib/raspy_sessions/accounts.py#conflicts, lib/raspy_sessions/sessions.py#agents, lib/raspy_sessions/sessions.py#old_users | tests: tests/test_sessions.py, tests/test_session_text.py -->

- `resume_plan` returns a dictionary with the key `supported`.
- It refuses, in this sequence:
  1. a record with the archived flag, with its own reason for a Codex thread
  2. a record whose owner is not the owner and no agent
  3. a Pi session in the own store of the owner
  4. a stale record
  5. a native identifier that does not match `NATIVE_ID_RE`
  6. a record with no absolute working directory
- `accounts.conflicts` lists the provider and routing variables of the environment, and one hit refuses the plan with a reason that names no value.
- For a Claude Code or Codex session of the owner the plan has the argument list, the working directory, the home variable of the record and a shell command made with `shlex.quote` and `env -u` for the two home variables.
- A record whose owner is in `agents` goes to `agent_resume_plan`.
- It first refuses a record whose owner is in `old_users`, an old session of the removed users engineer and ops (by the names of these roles on this machine), with a reason that names `ai-session show` and the identifier of the record; the transcript of such a session is in the home of that user, and the owner's Claude Code does not find it there.
- For Assistant it gives `agent WHO -- --resume ID` for Claude Code; for Pi it gives the launcher with the Pi model switch, the account of the session and the approval variable when `metered_through_pi` says that the account is metered, and it refuses a Pi record with no conversation.
- No function gives a command for a Pi session in the own store of the owner, because `ai-role` starts nothing without the login folder that the launcher gives to a role.
- `main` prints the plan, returns 2 for a plan that is not supported, and with `--execute` starts the argument list with `resume_environment` only when the input and the output are terminals.

#### SDD-10.8 Conversation records and homes
<!-- id: SDD-10.8 | implements: SRS-SE-29, SRS-SE-30, SRS-SE-31 | code: lib/raspy_sessions/conversations.py#create, lib/raspy_sessions/conversations.py#ensure_envelope, lib/raspy_sessions/conversations.py#resolve_id, lib/raspy_sessions/conversations.py#path_for, lib/raspy_sessions/conversations.py#read, lib/raspy_sessions/conversations.py#list_conversations, lib/raspy_sessions/conversations.py#show, lib/raspy_sessions/conversations.py#slugify, lib/raspy_sessions/conversations.py#_sync_views, lib/raspy_sessions/workspace.py#catalog, lib/raspy_sessions/workspace.py#find_project, lib/raspy_sessions/workspace.py#identity | tests: tests/test_conversations.py -->

- `conversations.create` takes the name of a role on this machine, finds its role with `raspy_rules.roles.role_of` and applies the scope rule of that role; a name that is no role of the machine raises.
- `conversations.create` examines the agent, the title, the name and the scope rule, finds a project through `workspace.catalog` and `workspace.find_project`, and compares `workspace.identity` of the workspace with the common Git folder of the project.
- It makes the identifier `conversation-` plus 20 hex characters and gives the data to `ensure_envelope`, which writes the home: `conversation.json`, the same content as `session.json` for older readers, `README.md`, `handoff.md` and the folders `native/pi`, `sessions`, `events`, `artifacts` and `worktrees`.
- `_sync_views` writes one `ref.json` below `work/` by name, by agent and by scope.
- `resolve_id` accepts the identifier or the name, and `path_for`, `read` and `_write_ref` refuse a symbolic link.
- `ensure_envelope` also gives an older record a name and the absent parts when `list_conversations` or `show` reads it.

#### SDD-10.9 The bind of a native session
<!-- id: SDD-10.9 | implements: SRS-SE-32, SRS-SE-33, SRS-SE-34, SRS-SE-10 | code: lib/raspy_sessions/conversations.py#bind, lib/raspy_sessions/conversations.py#_update_native_refs, lib/raspy_sessions/conversations.py#_write_session_ref, lib/raspy_sessions/sessions.py#KEPT | tests: tests/test_conversations.py -->

- `bind` takes the lock of the session record.
- For a project or a formation it compares the recorded working directory with the workspace of the conversation: the same Git identity for a project, the same folder or a folder below it for a formation.
- It refuses a record that names a different conversation, writes `conversation_id` with the expected revision, adds a `conversation-bound` event and writes a reference file in the folder `sessions` of the home.
- `_update_native_refs` then writes the list of the bound sessions into the conversation record and the views.
- The scan keeps `conversation_id` because the field is in `KEPT`.

#### SDD-10.10 The title format and the formatter
<!-- id: SDD-10.10 | implements: SRS-SE-35, SRS-SE-36, SRS-SE-37, SRS-SE-39 | code: lib/raspy_sessions/naming.py#format_title, lib/raspy_sessions/naming.py#clean_what, lib/raspy_sessions/naming.py#project_of, lib/raspy_sessions/naming.py#client_label, lib/raspy_sessions/naming.py#model_label, lib/raspy_sessions/naming.py#default_who, lib/raspy_sessions/naming.py#token, lib/raspy_sessions/naming.py#TITLE, lib/raspy_sessions/naming.py#WHAT, lib/raspy_sessions/naming.py#PURPOSES, lib/raspy_sessions/naming.py#TYPES, lib/raspy_sessions/naming.py#WHAT_MAX, lib/raspy_sessions/naming.py#ELLIPSIS | tests: tests/test_naming.py -->

- `naming.py` is the one implementation of the format.
- `TITLE` and `WHAT` are the two patterns, and `PURPOSES` and `TYPES` are the lists.
- `format_title` joins the host and the project in square brackets, `clean_what`, who, `client_label`, `model_label`, the type and the date with a middle dot between spaces.
- `project_of` asks Git for the common folder, so a worktree gives its main repository, and reads the path when the folder is gone.
- `clean_what` takes the middle part of a full title, replaces a match of `_SECRET` with `[redacted]`, adds a purpose and an area when the text has none, and cuts to `WHAT_MAX` with three ASCII dots (`ELLIPSIS`), because the desktop app stores the one-character ellipsis as three dots.
- `default_who`, `client_label`, `model_label` and the type read the `RASPY_SESSION_*` variables when the caller gives no value.

#### SDD-10.11 The title command and its checks
<!-- id: SDD-10.11 | implements: SRS-SE-35, SRS-SE-38, SRS-SE-40, SRS-SE-41 | code: bin/ai-title, lib/raspy_sessions/naming.py#main, lib/raspy_sessions/naming.py#parse, lib/raspy_sessions/naming.py#problems, lib/raspy_sessions/naming.py#short_title, lib/raspy_sessions/naming.py#infer_purpose, lib/raspy_sessions/naming.py#CLIENTS | tests: tests/test_naming.py -->

- `bin/ai-title` starts `naming.main`, which has the commands `format`, `guess`, `short`, `check` and `parse`.
- `parse` returns the fields of a title, or nothing.
- `problems` returns one line for each fault of a full title; `check` prints the lines and exits with 1.
- `short_title` returns `project:purpose(area)`.
- `infer_purpose` takes the purpose from the kind of the branch, or from the first rule of `_PURPOSE_RULES` that matches, and the area from the first content word.
- `CLIENTS` lists the client names; no function reads it.

#### SDD-10.12 The middle part of a model
<!-- id: SDD-10.12 | implements: SRS-SE-44, SRS-SE-46, SRS-SE-51 | code: lib/raspy_sessions/naming.py#contextual_part, lib/raspy_sessions/naming.py#style_problems, lib/raspy_sessions/naming.py#STYLE, lib/raspy_sessions/naming.py#describe_prompt | tests: tests/test_session_title_hook.py -->

- `contextual_part` takes the middle part and an optional who from a bare middle part, from a middle part with a who field after it, or from a full or damaged title.
- `style_problems` returns why a middle part is not standard: the purpose, the area, the first letter, the verb form, the count of words, the length, the end mark and a text like a credential.
- `STYLE` is the text of the standard that a hook shows to a model.
- `describe_prompt` returns the first line of a prompt that describes the task: it removes tagged blocks, tags and addresses, masks credentials, does not take a line that matches `_INJECTED`, and cuts at a word.

#### SDD-10.13 The Claude Code title hook
<!-- id: SDD-10.13 | implements: SRS-SE-42, SRS-SE-43, SRS-SE-44, SRS-SE-45, SRS-SE-46, SRS-SE-47, SRS-SE-37, SRS-SE-35 | code: hooks/session-title.py#build, hooks/session-title.py#full_title, hooks/session-title.py#client_and_kind, hooks/session-title.py#is_subagent, hooks/session-title.py#model_of, hooks/session-title.py#branch_of, hooks/session-title.py#marker, hooks/session-title.py#main, hooks/session-title.py#role_of, hooks/session-title.py#ROLES | tests: tests/test_session_title_hook.py -->

- `hooks/session-title.py` reads the hook input from standard input for the events SessionStart and UserPromptSubmit and prints `hookSpecificOutput.sessionTitle`.
- `build` returns nothing for a title that passes `naming.problems`; for each other title it takes the middle part from `contextual_part`, or the present title, or `describe_prompt` of the prompt, and calls `full_title`.
- `full_title` takes the who of a main session from `role_of` when the launcher sets no `RASPY_SESSION_WHO`: `role_of` returns `agent_type` of the hook input when it is a role of `ROLES` and the input has no `agent_id`.
- `full_title` finds the client and the type with `client_and_kind` (the entry point and `is_subagent`), the branch with `branch_of` and the model with `model_of` (the hook input, the environment, the command line, the transcript, the settings).
- `marker` names one file for each session below the state folder; `main` makes it when the hook set a title with no part from a model, and `build` then leaves such a title.
- `main` catches each exception and returns 0.
- The installer of `bin/ai-title-bundle` adds this hook to the settings of a home; the settings fragment of the platform does not.

#### SDD-10.14 The rename steps of the desktop app
<!-- id: SDD-10.14 | implements: SRS-SE-50, SRS-SE-51, SRS-SE-52 | code: hooks/session-title.py#rename_check, hooks/session-title.py#stop_check, hooks/session-title.py#last_rename, hooks/session-title.py#saved_rename, hooks/session-title.py#frame, hooks/session-title.py#state_file, hooks/session-title.py#STOP_LIMIT, hooks/session-title.py#RENAME_TOOL | tests: tests/test_session_title_hook.py -->

- On the first prompt of a desktop session `build` returns a note with the title of `frame` and the text `naming.STYLE`.
- `rename_check` runs on PostToolUse of the rename tool `RENAME_TOOL` for the own session: it saves the middle part in a state file, and returns a note with the exact title when the sent title has no middle part, breaks `style_problems` or differs from `full_title`.
- `stop_check` runs on Stop: for a desktop session that is no subagent it returns a block decision while `saved_rename` or `last_rename` gives no standard middle part, and counts the blocks in a state file up to `STOP_LIMIT`.
- `last_rename` reads the last `custom-title` record with a bare middle part from the transcript; when the present title has a different middle part, `build` sets the rename again.

#### SDD-10.15 The Codex control client
<!-- id: SDD-10.15 | implements: SRS-SE-48, SRS-SE-47, SRS-SE-62 | code: lib/raspy_sessions/codex_control.py#Control, lib/raspy_sessions/codex_control.py#set_thread_name, lib/raspy_sessions/codex_control.py#thread_row, lib/raspy_sessions/codex_control.py#client_of, lib/raspy_sessions/codex_control.py#type_of, lib/raspy_sessions/codex_control.py#spawn_of, lib/raspy_sessions/codex_control.py#subagent_part, lib/raspy_sessions/codex_control.py#title_for, lib/raspy_sessions/codex_control.py#trust_hooks, lib/raspy_sessions/codex_control.py#socket_path, lib/raspy_sessions/codex_control.py#codex_home | tests: tests/test_codex_title.py -->

- `codex_control.Control` opens the control socket of the app server (`socket_path`), does the WebSocket upgrade, sends `initialize` and then JSON-RPC requests.
- `set_thread_name` sends `thread/name/set`.
- `thread_row` reads one row of the thread table read-only.
- `client_of`, `type_of` and `spawn_of` classify the thread from its source and its originator; `subagent_part` makes the middle part and the who of a spawned thread from the agent path, the nickname and the name of the parent thread; `title_for` calls `naming.format_title` with these facts.
- `trust_hooks` lists the hooks and writes the present hash of each hook with the given command text through `config/batchWrite`.

#### SDD-10.16 The Codex title hook
<!-- id: SDD-10.16 | implements: SRS-SE-42, SRS-SE-43, SRS-SE-44, SRS-SE-45, SRS-SE-47, SRS-SE-48, SRS-SE-49 | code: hooks/codex-session-title.py#run, hooks/codex-session-title.py#choose_what, hooks/codex-session-title.py#main, hooks/codex-session-title.py#EVENTS | tests: tests/test_codex_title.py -->

- `hooks/codex-session-title.py` runs for the events of `EVENTS`: SessionStart, UserPromptSubmit, PostToolUse and Stop.
- `run` returns for a session start with the source `resume` or `clear`, reads the thread row and calls `choose_what`.
- `choose_what` gives nothing for a name that conforms; if not, it gives the middle part of a model, the part of a spawned thread, the present plain name, the first line of the prompt, or at Stop the first user message of the row.
- PostToolUse only adds the fields to a middle part.
- `run` makes the title with `codex_control.title_for` and calls `set_thread_name` when the title has no problem and differs from the present name.
- `main` catches each exception, writes it to `session-title.log` in the Codex home and returns 0.

#### SDD-10.17 The Pi title extension
<!-- id: SDD-10.17 | implements: SRS-SE-42, SRS-SE-43, SRS-SE-44, SRS-SE-49, SRS-SE-37 | code: pi/session-title.mjs#sessionTitle, pi/session-title.mjs#formatTitle, pi/session-title.mjs#conforms, pi/session-title.mjs#aiTitle | tests: pi/check-session-title.mjs -->

- `pi/session-title.mjs` exports `sessionTitle`; the role loader and the extension folder of plain Pi load it.
- `aiTitle` finds the `ai-title` command (the checkout, the installed release, the folder of the bundle); `conforms` runs `ai-title check`, and `formatTitle` runs `ai-title format --client pi` with the provider, the model, who and the branch.
- On `session_start` with the reason `startup` or `new` the extension names a session whose name does not conform; on the first input it names a session with no name or with the placeholder, from the first 70 characters of the first line of the input, with no other cleaning.
- It sets the terminal title and registers the tool `session_title`, which takes a middle part.
- `check-session-title.mjs` is the offline check of these cases with a stub of the Pi interface, and `bin/check` of the repository runs it.

#### SDD-10.22 The installer bundle
<!-- id: SDD-10.22 | implements: SRS-SE-61, SRS-SE-62, SRS-SE-63, SRS-SE-64, SRS-SE-65, SRS-SE-71 | code: bin/ai-title-bundle, lib/raspy_sessions/codex_control.py#trust_hooks | tests: tests/test_title_bundle.py -->

- `bin/ai-title-bundle` writes the text of `INSTALLER` with the files of `FILES` as base64 data and with the rule text from `guardrails.naming_rule` and `owner-words.md` of the session entry.
- The rule names the naming document in words (`guardrails.NAMING_IN_WORDS`), with no path of the machine that makes the bundle, and `status` of the installer looks for `guardrails.NAMING_CORE` in the block of a platform home.
- `entry_text` reads a file of the session entry from the folder that `RASPY_SESSION_ENTRY` names; without the variable or the file, it gives no text and writes a note to stderr.
- With `--client` it adds the files of `CLIENT_FILES`, the commit rule, the remote rule and the writing standard from `ste100.md` of the session entry.
- `CLIENT_FILES` holds the wrapper, the hook entry and the deny entries of Antigravity. Where the home has `~/.gemini`, `add_antigravity` of the installer writes the key `raspy-guard` into `~/.gemini/config/hooks.json` and the deny entries into `~/.gemini/antigravity-cli/settings.json`; `antigravity_files` gives the problem of each file to `status`.
- The remote rule names the host of `raspy_rules.paths.server_host`: `RASPY_SERVER_HOST`, else `server`. Without that file, the installer adds no writing standard and `status` does not ask for it.
- The installer writes the files below `~/.local/share/raspy-naming`.
- `add_hooks` removes an older copy of a hook from each event and adds one group; `add_rule` puts the rule between two marks and adds none where the block of the platform is present; `write` copies a file to the backup folder and then replaces it.
- `trust_codex` calls `codex_control.trust_hooks`, and `status` lists each absent part.
- With the client option, `add_ste` and `set_git_hooks` add the writing standard and the Git hooks path, and leave a different text or a path of the owner.

#### SDD-10.26 The import of old conversation homes
<!-- id: SDD-10.26 | implements: SRS-SE-18, SRS-SE-28 | code: lib/raspy_sessions/sessions.py#import_old, lib/raspy_sessions/adapters.py#pi_roots, lib/raspy_sessions/adapters.py#read_pi, lib/raspy_sessions/sessions.py#resume_plan | tests: tests/test_session_text.py -->

- `import_old` reads the record of each `conversation-*` folder of the source and copies the folder to `DEST/AGENT/conversations` with `shutil.copytree`, with no writer lock file; it counts a folder that is at the target and does not copy it.
- The command `import-old` prints the counts; a script of the machine repository runs it in its bootstrap and puts the result in the home of each agent.
- `pi_roots` names `memory/old/conversations` of a home as the root `pi:old` with the archived flag, `read_pi` puts the flag in the native fields, and `resume_plan` refuses a record with the flag.

## 11. Roles

#### SDD-11.12 The history command
<!-- id: SDD-11.12 | implements: SRS-RO-25, SRS-RO-26, SRS-RO-27, SRS-RO-22, SRS-RO-28 | code: lib/raspy_sessions/transcript.py#mask, lib/raspy_sessions/transcript.py#render | tests: none -->

- `history.main` takes one or more `--archive` folders, a role and one of `find`, `windows` and `read`.
- `store_path` finds the SQLite store of the role in the two layouts, and `connect` opens it read-only with `query_only`.
- `search` matches the labels with `instr`, so the text is literal; `windows` and `messages` page by offset and by sequence.
- `pi_conversations` reads the conversation folders whose manifest names the role, and `pi_search`, `pi_windows` and `pi_messages` give the same three reads for their native session files through `transcript.render`.
- `main` joins the rows of each archive, masks each label and each text with `transcript.mask`, and prints one JSON object with the notice and the cursor.
- Each error becomes one fixed line and the exit status 2.

## 13. Skills and method

#### SDD-13.13 The count of the prompt verbs
<!-- id: SDD-13.13 | implements: SRS-SK-34, SRS-SK-35, SRS-SK-36 | code: bin/ai-prompt-verbs, lib/raspy_sessions/prompt_verbs.py#claude_rows, lib/raspy_sessions/prompt_verbs.py#codex_rows, lib/raspy_sessions/prompt_verbs.py#pi_rows, lib/raspy_sessions/prompt_verbs.py#collect, lib/raspy_sessions/prompt_verbs.py#prompts, lib/raspy_sessions/prompt_verbs.py#count, lib/raspy_sessions/prompt_verbs.py#clean, lib/raspy_sessions/prompt_verbs.py#table, lib/raspy_sessions/prompt_verbs.py#main, lib/raspy_sessions/prompt_verbs.py#VAGUE, lib/raspy_sessions/prompt_verbs.py#SPECIFIC_RE, lib/raspy_sessions/prompt_verbs.py#LONG | tests: tests/test_prompt_verbs.py -->

- `bin/ai-prompt-verbs` starts `prompt_verbs.main`.
- `claude_rows`, `codex_rows` and `pi_rows` read the JSON lines of the transcripts below the home and give one row for each prompt: Claude rows of the type `user` with a human origin or a slash command, Codex threads whose first `session_meta` has the thread source `user`, and Pi messages with the role `user`.
- `collect` drops a row whose `uuid` came earlier, applies the time window, sorts by time and sets `dup` on a repeated text.
- `prompts` drops the repeats, cuts the name of a slash command and counts the texts longer than `LONG` as removed.
- `count` runs `clean` on each text and matches the patterns of `VAGUE`, `OTHER` and `SPECIFIC_RE`; a prompt is only vague when it has a vague verb and no specific verb.
- `table` prints the shares, and `--save` and `--rows` write and read the rows as JSON lines.

## 14. Release and machine

#### SDD-14.5 How a command runs from the release
<!-- id: SDD-14.5 | implements: SRS-PJ-08 | code: bin/ai#tool, bin/ai#upgrade_if_released | tests: tests/test_menu.py -->

- Each command file of `bin` that loads the library resolves the links of its own path (`resolve` in Python, `readlink -f` in shell) and takes the library from that platform folder, so a link on the command path to `current/bin/<command>` runs the code of one release.
- The hook settings of Claude Code and of Codex name each hook below the raspy tree as `${RASPY_HOME:-/opt/raspy/current}/plugins/rules/hooks/<file>`; the session start hook of Claude Code names `plugins/rules/bin/raspy-project` of the same tree.
- The menu starts each tool with `tool`, from its own platform folder, and `upgrade_if_released` moves an open menu to the active release (T13).
- `stale_release` of the diagnostic command finds a skill link that points into a different release or into the checkout.
- This repository makes no link on the command path; the setup of the machine makes them.

#### SDD-14.11 The lists and the keys of the menu
<!-- id: SDD-14.11 | implements: SRS-RL-32, SRS-RL-33, SRS-RL-34 | code: bin/ai#choose, bin/ai#choose_numbered, bin/ai#read_key, bin/ai#keyboard, bin/ai#KEYS, bin/ai#ask, bin/ai#Quit | tests: tests/test_menu.py -->

- `choose` draws one list: the title, the hint, the filter and the entries that fit the height of the terminal.
- `read_key` puts the terminal into the mode that gives one key at a time, reads one byte and, for an escape sequence, the bytes that follow in 50 milliseconds, and `KEYS` gives the name of the key.
- `keyboard` is true only for a terminal on input and output and with no dry run; else `choose` calls `choose_numbered`, which prints numbers and reads lines through `ask`.
- `Quit` ends the menu from each depth.

#### SDD-14.12 The start, the home screen and the hand-off
<!-- id: SDD-14.12 | implements: SRS-RL-30, SRS-RL-31, SRS-RL-35, SRS-RL-36, SRS-RL-38 | code: bin/ai#main, bin/ai#home, bin/ai#group, bin/ai#clean_environment, bin/ai#projects_menu, bin/ai#project_menu, bin/ai#touched, bin/ai#run, bin/ai#tool, bin/ai#DRY, bin/ai#accounts_menu, bin/ai#sessions_menu, bin/ai#open_session, bin/ai#resumable, bin/ai#role_launcher, bin/ai#machine | tests: tests/test_menu.py -->

- `main` prints the help text for `-h`, calls `clean_environment` and opens `projects_menu` with the given text or `home`.
- `home` builds the home screen from sets of entries: the journal, the projects, the sessions, the roles and teams, the machine and the setup.
- `group` makes the entry of one set: no entry for an empty set, the entry itself for a set of one, else one entry that opens the set as a list. `project_menu` uses it for the role entry and the team entry.
- It keeps a journal or machine entry only when `machine` finds its command, keeps the inbox entry only where the inbox folder is present, keeps the role entries only when `role_launcher` finds the program `agent`, and adds the hint with the result of `accounts.conflicts`.
- `projects_menu` sorts the catalog by `touched`, puts the entry for a new project first when no text is given, and opens `project_menu` directly for one match; `project_menu` builds its entries from the fields of the project.
- `run` is the one way to start a command: with `DRY` it prints the `RUN` line, else it clears the screen, runs the command with the terminal and waits for a key after a failure.
- `tool` returns the path of a command of the same platform folder; `accounts_menu` and `sessions_menu` are lists of such commands.
- `open_session` resumes a session, or shows its text when `resumable` finds that `resume_plan` refuses it.

#### SDD-14.13 The restart of an open menu
<!-- id: SDD-14.13 | implements: SRS-RL-37, SRS-PJ-08 | code: bin/ai#upgrade_if_released, bin/ai#CURRENT, bin/ai#ROOT | tests: tests/test_menu.py -->

- `CURRENT` is the place of the active release from `paths.install`, and `ROOT` is the platform folder of the menu file.
- `home` calls `upgrade_if_released` before each draw of the home screen.
- When the resolved `CURRENT` differs from `ROOT` and holds a menu file, the function replaces the process with that file through `os.execv`.
- With `DRY` it does nothing.

#### SDD-14.14 The client, role and new project entries
<!-- id: SDD-14.14 | implements: SRS-RL-39, SRS-RL-40, SRS-RL-49, SRS-RL-50, SRS-RL-31 | code: bin/ai#pick_account, bin/ai#usage_rows, bin/ai#headroom, bin/ai#account_label, bin/ai#open_client, bin/ai#role_launcher, bin/ai#start_role, bin/ai#engineer_menu, bin/ai#new_project, bin/ai#spec_session, bin/ai#SPEC_PROMPT | tests: tests/test_menu.py -->

- `pick_account` sorts the rows of `usage_rows` by `headroom`, labels each row with `account_label` and marks the first row.
- `open_client` runs `ai-account run --client <client> --account <account> --cwd <folder>`, and puts the role (`--agent` and its name) and a first request after `--`.
- `role_launcher` asks `shutil.which` for the program `agent`, and `start_role` runs `agent assistant` for Assistant and, for Engineer and Ops, `open_client` for Claude Code with the role, in the project folder for Engineer and the home folder for Ops; `engineer_menu` lists the registered projects first.
- `new_project` asks for the name and the goal, runs `new-repo`, finds the project in the catalog and opens a client with `SPEC_PROMPT` through `open_client`; `spec_session` does the same for a project that exists.

#### SDD-14.15 The team entries and the health gates
<!-- id: SDD-14.15 | implements: SRS-RL-41, SRS-RL-42, SRS-RL-43, SRS-RL-45, SRS-RL-46, SRS-RL-47 | code: bin/ai#ecosystem_report, bin/ai#bad_state, bin/ai#ensure_team_contract, bin/ai#ensure_panel_contract, bin/ai#project_team, bin/ai#team_for, bin/ai#team_project, bin/ai#team_name, bin/ai#TEAMS, bin/ai#pick_shape, bin/ai#teams_menu, bin/ai#team_menu, bin/ai#seat_state, bin/ai#exited_to_shell, bin/ai#relaunch, bin/ai#confirm | tests: tests/test_menu.py -->

- `ecosystem_report` reads `ai-env doctor --json`, and `bad_state` returns each named part whose state is not `ok` or `unavailable`.
- `ensure_team_contract` stops `project_team` before a start; `ensure_panel_contract` stops `show_in_herdr`, and `team_menu` then opens the seat in tmux.
- `team_for` and `team_project` join a project and a team through the file `project` of the team folder (`TEAMS`), else through `team_name`.
- `project_team` asks for the shape (`pick_shape`), writes the record, runs `rig-shape write` and `ol-workspace start`.
- `seat_state` gives the text of a seat and uses `exited_to_shell`, which compares the foreground processes of the terminal with the process of the `tmux` pane; `relaunch` closes such a session, takes a snapshot and launches the seat.

#### SDD-14.16 The team space in herdr
<!-- id: SDD-14.16 | implements: SRS-RL-44, SRS-RL-45 | code: bin/ai#herdr, bin/ai#HERDR_SOCKET, bin/ai#team_space, bin/ai#team_layout, bin/ai#grid, bin/ai#openrig_views, bin/ai#show_in_herdr, bin/ai#close_team_spaces | tests: tests/test_menu.py -->

- `herdr` sends one JSON request on the socket of herdr and returns the result, or prints a `HERDR` line in a dry run.
- `team_space` closes the spaces of `openrig_views`, looks for a space with the label of the team that has one tab `team` with the dashboard and each running seat, and closes each other space of that label.
- With no such space it creates one, applies `team_layout` and closes the first empty tab.
- `team_layout` puts `rig tui` in a loop in the left column and one pane with `tmux attach` for each running seat in `grid`.
- `show_in_herdr` puts the focus on the tab, zooms the tile of the named agent and starts `herdr` when the menu is not inside it; `close_team_spaces` closes the spaces after a stop of the team.

#### SDD-14.17 The loop entries of the menu
<!-- id: SDD-14.17 | implements: SRS-RL-31, SRS-RL-47, SRS-RL-48 | code: bin/ai#loop_menu, bin/ai#loop_state, bin/ai#dev_loop, bin/ai#team_running, bin/ai#worker_menu, bin/ai#worker_seat, bin/ai#worktrees, bin/ai#tasks_menu | tests: tests/test_menu.py -->

- `loop_menu` reads the state of the goal with `loop_state` and builds the entries: each worker, the dispatch, the pause, the diff, the editor, the land, and the entries for status, plan, report, tasks and tidy.
- `dev_loop` returns the command of the loop script (`raspy-implement` of the plugin implement, by its name on the command path) for the verbs of the owner; the other verbs go through `ai-work`.
- `team_running` gates the dispatch as seats, and `confirm` gates the land, the tidy with `--apply` and the drop of a worker.
- `worker_menu` shows the diff and the report of one worker and runs the fold, the drop, the resume or the seat commands; `worker_seat` and `worktrees` seat a worker folder in the team, and `tasks_menu` runs the task verbs in the project folder.

#### SDD-14.42 The machine entries of the menu
<!-- id: SDD-14.42 | implements: SRS-RL-51, SRS-RL-52, SRS-RL-54, SRS-RL-55, SRS-RL-56, SRS-RL-57, SRS-RL-58, SRS-RL-30 | code: bin/ai#machine, bin/ai#JOURNAL, bin/ai#INBOX, bin/ai#HOLD, bin/ai#page_through, bin/ai#pages, bin/ai#page_day, bin/ai#write_menu, bin/ai#inbox_items, bin/ai#proposal, bin/ai#file_away, bin/ai#take_line, bin/ai#inbox_menu, bin/ai#search_everything, bin/ai#terminals, bin/ai#terminals_menu, bin/ai#hold_state, bin/ai#hold_menu, bin/ai#failed_units, bin/ai#services_menu, bin/ai#SNAPSHOTS, bin/ai#machine_menu, bin/ai#home, bin/ai#sessions_menu, bin/ai#worker_menu | tests: tests/test_menu.py -->

- `home` builds the journal entries and the machine entries from a list of labels, commands and actions, and keeps an entry only where `machine` finds its command with `shutil.which`; it keeps the inbox entry only where the folder `INBOX` is present.
- `write_menu` and `search_everything` give the terminal to `note` and `recall` through `run`, and `page_through` shows long output in `less`.
- `inbox_menu` lists the files of the inbox, and `proposal` reads the kind of a proposal of a role from the file name.
- `take_line` adds a proposed journal line with `note` and calls `file_away`, which moves the file to `archive/inbox` beside the inbox.
- `machine_menu` checks the command of each part again; `hold_menu` and `hold_state` read the hold files and switch through `sudo -n /usr/local/bin/ol-hold`.
- `HOLD` is the folder of `OL_HOLD`; the default is `/var/lib/raspy/hold`.
- `sessions_menu` with `pi` lists the Pi sessions of the roles, and `worker_menu` runs the drop verb of the loop after `confirm`.
