# Software Requirements Specification

What the loop plugin must do, stated as requirements a reader can verify.

## Document control

| Field               | Value |
| ------------------- | ----- |
| Product             | loop, a plugin of raspy |
| Scope               | The loop of one goal on one branch with workers, the goal forge, the task files, the command that makes a new repository and the skill that adopts an existing repository. The chapter SY holds the system requirements. Each other section holds the requirements of one area that the plugin carries and names one system requirement as its owner. |
| Authority           | This document decides what the plugin does in its areas. Where code and this document disagree, one is wrong; say which. |
| Companion documents | [SDD.md](SDD.md) states how each requirement is met; `sdd: none` marks an item with no SDD item. |
| Change control      | A change edits the exact lines. Git records the change. |

## Normative language

- "must" states a requirement.
- "must not" states a prohibition.

## Conventions

- Each requirement is one sentence on a `**XX-nn.**` line.
- A trace comment follows it: `<!-- id: SRS-XX-nn | sdd: SDD-x.y or none -->`.
- The items keep the identifiers and the text that they had before the loop became a plugin. A number that is absent is an item of a part that is not in this plugin.
- In an item, "the platform" is the plugin together with the machine that installs it and the other tools of that machine.
- A `gap: #N` field cites a task of the repository where the item was written. The task files are not in this repository.

## SY. System requirements

Each requirement of this chapter says one thing that the platform is for. Each section below names one of them as its owner.

**PL-01.** The platform MUST keep Git as the one record of the work of each project.
<!-- id: SYS-PL-01 -->

**PL-02.** The platform MUST give each agent one bounded place of work: one task, one worktree and one check.
<!-- id: SYS-PL-02 -->

**PL-03.** The platform MUST let only the owner land a goal on the base branch of a shared repository.
<!-- id: SYS-PL-03 -->

**PL-04.** The platform MUST refuse an agent command that changes a protected ref or the work of a different session.
<!-- id: SYS-PL-04 -->

**PL-08.** The platform MUST let the owner run a team of agents on one goal of one project.
<!-- id: SYS-PL-08 -->

**PL-10.** The platform MUST keep the settings of each project in one record outside its repository.
<!-- id: SYS-PL-10 -->

## SC. Source control
<!-- section: SRS-SC | sys: SYS-PL-01 -->

This area gives each repository one source control tier and one line of settings in the registry of the machine. The tier sets the refs, the checkouts, the land and the forge use for each agent and each interface, because an inventory of 2026-11-06 found six kinds of repository, seven worktree and branch schemes and four paths from an idea to code on one machine. The loop then moves one goal on one branch: workers commit in a fixed pool of detached slots, a fold adds one squash commit for each task, and the land follows the tier. Few refs and few checkouts make agent work faster, and they keep Git as the one record of the work. The area also holds the commands around the loop: the tidy, the command that makes a new repository from the templates, the project catalog and the workspace command. The owner uses these commands in a terminal, and agents and the team use them on the word of the owner.

The reasons:

- SC-37: Two repositories with one folder name stay distinct, and a linked worktree belongs to its real repository.
- SC-38: The identity is selected for one repository only, and two identities never share a shell.
- SC-41: Tiers 1 and 2 use `main` and release tags; a tier 3 repository keeps its own rules.
- SC-44: One goal is one branch and one logical change.
- SC-45: One open goal for each repository gives one dispatcher.
- SC-48: Tasks that run at the same time have scopes that do not overlap, so two workers do not change one file.
- SC-50: The steer is the gate of the dispatch, and a missing steer means pause.
- SC-51: A worker costs money, so a worker starts only on the word of the owner.
- SC-52: A worker never runs with no account bound to it.
- SC-53: A lock that was left fails closed, so the loop never starts one worker two times.
- SC-59: A process number can belong to a different process; a number alone is no evidence of a worker that runs.
- SC-60: The cleanup of a tool can end the process group of the starter, and a lost supervisor leaves a worker with no limit.
- SC-66: The specification changes only through a spec task; a worker that finds the specification wrong writes a blocker.
- SC-67: A tier 2 goal lands only through the owner; the loop itself never merges into a base, marks ready, approves or deploys for an agent.
- SC-68: At tier 1, a solo trunk, an agent can fast-forward and push `main` with no act of the owner.
- SC-69: No server rule protects a personal repository now, so tier 2 lands only through the owner.
- SC-70: The company repository sees only what its policy asks for: one branch and one pull request, merged by the owner.
- SC-72: A fork never pushes to its upstream repository.
- SC-74: A pull request of a company repository names no tool and no model.
- SC-79: A branch that the tidy deleted can be restored from the bundle.
- SC-80: A delete of a trunk that the host protects is refused or does harm; on 2026-11-06 the tidy listed such a trunk.
- SC-82: On 2026-11-06 four merged branches on a bare remote had to be deleted by hand.
- SC-83: One command makes a repository to the standard, and a repository is local unless the owner asks for GitHub.
- SC-85: Tiers 1 and 2 use `main` and release tags and no `develop` branch; a tier 3 repository keeps its own rules.
- SC-89: Each branch and each commit has one derived version, and the release tags are the only versions that a person writes.
- SC-95: The bridge runs no shell text and no free argument, and no bridge command merges, folds, pushes or cleans.
- SC-01: The tier sets the refs, the checkouts, the landing and the forge use for each agent and each interface; an inventory found six kinds of repository on one machine.
- SC-29: Tier 3 is the safe default for the push rules and the forge rules.
- SC-02: The tier sets the refs, the checkouts, the landing and the forge use, so an agent that does not know the tier can make a wrong ref or a wrong push.
- SC-03: An inventory found that one goal with N tasks made up to 3 + N branch refs; few refs make agent work faster.
- SC-30: Tier 1 is a solo trunk: the work is on `main`, with no ref.
- SC-04: A slot has no branch, so a task makes no ref; the fold takes the commits by their commit ID.
- SC-31: Before the tiers, one goal with N tasks made N + 2 new worktrees; few checkouts make agent work faster.
- SC-07: One goal is one branch and one logical change, and each task is one commit that a person can read and revert.
- SC-09: The kind of the repository decides who can move its base: an agent on a solo trunk, the owner on a shared repository, the host on a company repository.
- SC-13: Merged refs and old worktrees collect on the machine when no person removes them.
- SC-15: A cloud agent has no checkout on the machine; its result comes through GitHub, where server rules apply.

**SC-01.** Each registered repository MUST have one tier from 0 to 4.
<!-- id: SRS-SC-01 | sdd: SDD-4.1 -->

- Behavior: The tier names the kind of the repository: 0 no Git, 1 solo trunk, 2 personal shared, 3 protected company, 4 fork. The registry line states it in the setting `tier`.
- Observable: `raspy-implement tier` with a path or a repository name prints the tier and each other setting with its value.
- Verified by: A loop test that reads the tier of a registered line, and the tests of the loop, the hooks and the wrapper at each tier.
- Limits: A registered line with no tier gets tier 3.

**SC-02.** Each agent MUST read the tier of the repository before its first change to a file.
<!-- id: SRS-SC-02 | sdd: SDD-4.2 -->

- Behavior: The session entry skill states the rule and the table of the tiers. The agent instructions of a repository from the templates hold the tier of that repository.
- Observable: `raspy-implement tier` prints the tier for the agent.
- Verified by: A test that finds the tier line in the agent instructions of a new repository, and a read of the session entry skill for the rule.

**SC-03.** A goal MUST make at most one branch ref.
<!-- id: SRS-SC-03 | sdd: SDD-4.5 | gap: #13 -->

- Behavior: The goal branch holds the specification commits, each fold and the land. A worker commits on a detached head and makes no branch.
- Observable: `git for-each-ref` shows one new ref for each open goal.
- Verified by: A loop test that starts a goal, runs workers in slots and finds no branch of a worker.

**SC-04.** A worker MUST run in a detached slot from a fixed pool of the repository.
<!-- id: SRS-SC-04 | sdd: SDD-4.6 -->

- Behavior: The slots are numbered worktrees of the home repository. Before a task, the loop sets the slot to the tip of the goal branch and removes each file that Git does not track.
- Observable: A slot has no current branch. The loop prints that all slots are busy when each slot holds a task.
- Verified by: A loop test that gives three tasks to two slots.
- Limits: The setting `slots` of the registry line gives the size of the pool; the default is 2. A task with no free slot waits for the next dispatch.

**SC-07.** A fold MUST add one squash commit for each task.
<!-- id: SRS-SC-07 | sdd: SDD-4.12 -->

- Behavior: The fold joins each commit of the worker into one commit on the goal branch. The message has the type, the title and the number of the task, the text of the worker and the trailers of the task.
- Observable: The log of the goal branch has one commit for each folded task.
- On failure: A goal worktree with uncommitted changes stops the fold.
- Verified by: A loop test that folds a task with two commits and reads one commit on the goal branch.

**SC-09.** The land MUST follow the tier of the repository.
<!-- id: SRS-SC-09 | sdd: SDD-4.16 | sys: SYS-PL-03 -->

- Behavior: The land first closes the goal: it writes the description and runs the check of the repository one time on the head of the goal branch. Then it acts as the tier says.
- On failure: A failed check, a goal with no folded task, and tier 0 stop the land with no change of the base.
- Verified by: A loop test of the land for each tier. Tests exist for tier 1 and tier 2 today.

**SC-10.** The distill skill MUST write its candidates to an incoming file that no repository tracks.
<!-- id: SRS-SC-10 | sdd: SDD-6.9 -->

- Behavior: The skill adds each batch of candidates to one HTML file for each repository. Where the file is in the project folder, the skill makes sure that Git ignores it and stops when Git tracks it.
- Observable: `raspy-implement tier` prints the place of the file.
- Verified by: The test of the tier record for the place of the file; the text of the distill skill for the write.

**SC-13.** A daily timer MUST remove each merged ref of each registered repository.
<!-- id: SRS-SC-13 | sdd: SDD-4.18 | gap: #14 -->

- Behavior: A user timer of the machine runs the tidy with the apply option for each line of the registry, one time each day. The tidy writes each ref to a bundle first.
- Observable: `systemctl --user list-timers` shows the timer.
- Verified by: A read of the list of the user timers on the machine, and a test that runs the timer script with no terminal for each line of the registry.
- Limits: The owner installs the timer one time. The timer run needs no terminal.

**SC-15.** A cloud agent MUST work only on a tier 2 or tier 3 repository with a GitHub forge.
<!-- id: SRS-SC-15 | sdd: SDD-4.13 | gap: #22 -->

- Behavior: The fold of a cloud branch is the gate: it refuses each other tier and each other forge.
- On failure: The fold stops with one line and exit code 2.
- Verified by: A loop test that folds a cloud branch into a repository with file tasks and is refused.

**SC-19.** Where a repository has `decisions=none` or `decisions=frozen`, an agent or a terminal MUST NOT change a decision record.
<!-- id: SRS-SC-19 | sdd: SDD-6.7 -->

- Behavior: A change of a decision record is each addition, edit or rename of a file in the decisions folder of the repository. With `decisions=frozen`, a deletion is a change also. With `decisions=none`, a deletion is allowed: the owner can remove the old records.
- Behavior: The commit hook of the platform refuses such a commit for each local interface. The fold refuses a task that holds such a change, a spec task also.
- Observable: The refusal names each path and the value of the setting.
- Verified by: The commit hook tests of the two values, with the deletion of a record for each value, and the loop tests of the two values.
- Limits: Where the Git rules are off for the project, the commit hook does not apply this rule. A repository with `decisions=open` keeps its decision records.

**SC-28.** Where a repository has `decisions=none` or `decisions=frozen`, an agent or a terminal MUST NOT add an amendment log.
<!-- id: SRS-SC-28 | sdd: SDD-6.7 -->

- Behavior: An amendment log is a file that lists the changes of the specification.
- Behavior: The commit hook and the fold refuse a new log in each folder of the repository. A log that exists stays open to a change.
- Verified by: The commit hook tests of a new log with each value and of a log that exists, and the loop tests of the two values.

**SC-29.** If a Git repository has no registry line, then the platform MUST apply the push rules and the forge rules of tier 3.
<!-- id: SRS-SC-29 | sdd: SDD-4.1 -->

- Behavior: The tier record of such a path has tier 3, no forge, file tasks and 2 slots, and it says that the path is not registered.
- Verified by: A hook test and a guard test with an empty registry, and a launcher test with a new repository.

**SC-30.** Where a repository has tier 1, a goal MUST NOT make a branch ref.
<!-- id: SRS-SC-30 | sdd: SDD-4.5 -->

- Behavior: The work of a tier 1 goal is on the base branch.
- Verified by: A loop test that counts the refs of a tier 1 goal from the start to the land. No test does this today.

**SC-31.** The loop MUST NOT make or remove a worktree for each task.
<!-- id: SRS-SC-31 | sdd: SDD-4.6 -->

- Behavior: The loop makes a slot the first time that it needs the slot. A fold or a drop frees the slot, and the next task uses it again.
- Observable: The count of worktrees is the same before and after the second task of a slot.
- Verified by: A loop test that folds one task and gives the freed slot to the next task.

**SC-32.** If a worker result changes a file outside the task scope, then the fold MUST refuse the result.
<!-- id: SRS-SC-32 | sdd: SDD-4.12 -->

- Behavior: The scope is the list of path prefixes of the task. A file of the specification, the decision records and the tasks is examined by the specification rule and not by the scope.
- On failure: The fold names each file outside the scope and continues with the next task.
- Verified by: A loop test with a result that changes one file outside its scope and then a result inside its scope.
- Limits: A task with no scope line is not examined.

**SC-33.** A daily timer MUST remove each clean worktree that the tidy rule permits.
<!-- id: SRS-SC-33 | sdd: SDD-4.18 -->

- Behavior: The timer run removes a worktree through the tidy, and the rule of the tidy decides. A clean worktree with no unmerged branch and no live session leaves at the next run. A worktree with an unmerged branch stays at each age.
- Verified by: The tidy tests of the timer script with no terminal: a clean merged worktree leaves, and a repository whose tidy fails does not stop the others.
- Limits: The tidy has no rule for the age of a worktree.

**SC-34.** The fold MUST take the result of a cloud agent by its commit ID.
<!-- id: SRS-SC-34 | sdd: SDD-4.13 -->

- Behavior: The fold fetches the named branch of the remote, folds its commit as one squash commit, and then deletes the branch on the remote.
- On failure: A remote with no such branch stops the fold. A branch that the remote does not delete is named for the owner.
- Verified by: A loop test with a remote branch in a fixture. No test does this today.

**SC-35.** If a folder is no Git checkout, then the platform MUST report tier 0 for the folder.
<!-- id: SRS-SC-35 | sdd: SDD-4.1 -->

- Behavior: Tier 0 is the kind with no Git: it has no ref, no fold and no land. The land refuses a repository of tier 0.
- Behavior: A folder with no Git has no common Git folder. The platform finds its registry line by the resolved path of the line: the folder of the line or a folder in it.
- Observable: `raspy-implement tier` prints tier 0 for the folder. For a registered folder it also prints the repository and the settings of the line.
- Verified by: A loop test that reads the tier of a folder outside each repository, and a test that reads the tier of a registered folder with no Git.

**SC-36.** If a registry line breaks its form, then each reader of the registry MUST stop and name the file and the line.
<!-- id: SRS-SC-36 | sdd: SDD-4.1 -->

- Behavior: A line has the repository name, the checkout folder, the mode, an optional base, and then the settings as pairs of key and value. An unknown key, and a value outside the list of its key, break the form.
- Observable: `raspy-implement tier` and each other loop verb exit with code 2.
- Verified by: A test with a wrong value of one setting, and a tidy test with a wrong list of kept branches.
- Limits: The project catalog reads the registry with the same reader, so a line that breaks its form also stops the catalog.

**SC-37.** The platform MUST treat each linked worktree and each symbolic link of a checkout as the same repository.
<!-- id: SRS-SC-37 | sdd: SDD-4.1 -->

- Behavior: The identity of a repository is its common Git folder, with each link resolved. A folder name and a remote address do not identify a repository.
- Observable: The tier record, the loop and the catalog give the same repository for each such path.
- Verified by: Tests with a linked worktree and a symbolic link in the registry line, and a catalog test with two repositories of one folder name.

**SC-38.** The GitHub wrapper MUST run each command under the identity that the mode of the repository names.
<!-- id: SRS-SC-38 | sdd: SDD-4.3 -->

- Behavior: The mode is the third column of the registry line. With `owner` the wrapper uses the login of the owner, with `bot` the token of the machine user, and with `local` it refuses each command.
- Observable: The wrapper is the command ghx: it takes the repository name and the arguments of one GitHub command.
- On failure: A repository with no registry line is refused. An argument that names a second repository or a second host is refused.
- Verified by: A wrapper test for each mode with a recorded GitHub command. No test runs the local mode today.

**SC-39.** Where the mode is `bot`, the GitHub wrapper MUST use the token of the machine user only at tier 0, 1 or 2.
<!-- id: SRS-SC-39 | sdd: SDD-4.3 -->

- Behavior: At tier 3 and tier 4 the wrapper refuses before it reads a credential. A tier that the wrapper cannot read counts as tier 3.
- On failure: With no token in the secret store the wrapper exits with code 4. It does not use the login of the owner in its place.
- Verified by: A wrapper test at each tier from 1 to 4 with no token in the fixture.

**SC-40.** The GitHub wrapper MUST refuse each GitHub act that belongs to the owner.
<!-- id: SRS-SC-40 | sdd: SDD-4.3 -->

- Behavior: The acts are: merge a pull request, mark it ready, review it, create a release, delete a repository, and a direct call of the API.
- On failure: The wrapper exits with code 3 and makes no call.
- Verified by: A wrapper test of the acts for the modes `owner` and `bot`.

**SC-41.** The loop MUST cut each goal branch from the base of the repository.
<!-- id: SRS-SC-41 | sdd: SDD-4.4 -->

- Behavior: The base is the fourth column or the setting `base` of the registry line. With no stated base, a tier 1 or tier 2 repository uses the default branch of its remote, and each other repository uses `develop`.
- On failure: A base that is no valid branch name stops each loop verb with exit code 2.
- Verified by: Loop tests for a stated base, for the default of a personal repository and for the default of a company repository.
- Limits: A tier 1 or tier 2 repository whose remote gives no default branch uses `develop`. Where the tasks are GitHub issues, the loop fetches the base and cuts from the base of the remote.

**SC-42.** While a goal is open, the loop MUST keep the base that the goal started from.
<!-- id: SRS-SC-42 | sdd: SDD-4.4 -->

- Behavior: The loop records the base at the start of the goal. A later change of the registry line changes the base of the next goal only.
- Observable: The status measures the goal against the recorded base.
- Verified by: A loop test that changes the base in the registry while a goal is open.

**SC-43.** Where a registry line states no forge, the platform MUST derive the forge from the mode and the remote.
<!-- id: SRS-SC-43 | sdd: SDD-4.1 -->

- Behavior: The forge is the kind of the remote host: `github`, `bare` or `none`. The modes `owner` and `bot` give `github`; the mode `local` gives `bare` where the checkout has the remote `origin`, else `none`.
- Observable: `raspy-implement tier` prints the forge.
- Verified by: A test that reads the forge of a line of each mode, with a remote and with no remote. No test does this today.

**SC-44.** When a user starts a goal, the loop MUST cut one goal branch with a type and slug name from the base.
<!-- id: SRS-SC-44 | sdd: SDD-4.5 -->

- Behavior: The name has a commit type, a slash and a slug in small letters, for example feat/snake-game. The goal branch gets its own worktree in the worktree folder of the repository.
- Observable: The loop prints the goal branch, the commit of the base and the plan.
- On failure: A name of a different form, and a local branch that has the name, stop the start with no change.
- Verified by: A loop test that starts a goal and compares the goal branch with the base, and a workspace test with a name of a wrong form.

**SC-45.** While a goal is open in a repository, the loop MUST refuse the start of a second goal.
<!-- id: SRS-SC-45 | sdd: SDD-4.5 -->

- Behavior: One repository has one open goal, and so one dispatcher.
- On failure: The start exits with code 3 and names the open goal.
- Verified by: A loop test that starts a goal two times.

**SC-46.** Where a repository is large, the loop MUST limit the files of a slot to the folders of the task scope.
<!-- id: SRS-SC-46 | sdd: SDD-4.6 -->

- Behavior: The setting `large` of the registry line turns this on. The slot gets a sparse checkout: the folders of the scope and the files of the top folder.
- Verified by: A loop test that reads a slot of a large repository for a file inside and a file outside the scope.
- Limits: A task with no folder in its scope gets the full tree. A slot of a repository that is not large gets the full tree again.

**SC-47.** The loop MUST select a task only when each task that it depends on is closed or folded.
<!-- id: SRS-SC-47 | sdd: SDD-4.7 -->

- Behavior: A task states its dependencies in one line, or the word none. A dependency that is folded into the open goal branch counts, because its code is on that branch.
- Observable: The plan lists the task as skipped, with the open dependencies.
- Verified by: A loop test with a task that depends on an open task.

**SC-48.** The loop MUST NOT select two tasks with overlapping scope paths in one plan.
<!-- id: SRS-SC-48 | sdd: SDD-4.7 -->

- Behavior: Two scopes overlap when a path of one is a prefix of a path of the other. The first task in the order of the list is selected.
- Observable: The plan lists the later task as skipped, with the path that overlaps.
- Verified by: A plan test with two ready tasks that share a path prefix. No test does this today.

**SC-49.** When a user asks for a plan, the loop MUST list each selected task and each skipped task with its reason.
<!-- id: SRS-SC-49 | sdd: SDD-4.7 -->

- Behavior: The loop selects a ready task that has a scope line and a dependency line, up to the worker limit. The reasons to skip are: in review, folded, held by a worker, a missing line, an open dependency, an overlap, over the limit.
- Observable: The loop prints the plan and keeps it in the ledger of the goal; it posts nothing.
- Verified by: A loop test that reads the plan of a repository with a ready task, a task that waits and a draft task.

**SC-50.** While the steer of a repository is not `go`, the scheduled tick MUST NOT start a worker.
<!-- id: SRS-SC-50 | sdd: SDD-4.8 -->

- Behavior: The steer is one word of the ledger: go or pause. A missing steer means pause, the pause verb writes pause, and the end of a goal writes pause.
- Observable: The tick prints one fixed word and starts nothing. The status prints the steer.
- Verified by: A test that pauses a repository and reads the steer. No test runs the tick with the steer pause today.
- Limits: A pause stops the next dispatch only; it does not stop a worker that runs.

**SC-51.** If the owner is not present, then the loop MUST NOT start a worker.
<!-- id: SRS-SC-51 | sdd: SDD-4.8 -->

- Behavior: The owner is present in a terminal, or in a session that the owner started through one of the portals term, desk and phone. A worker then runs as a run of the owner, and a service unit is no sign of the owner.
- On failure: The go verb exits with code 2 and leaves the steer unchanged; the tick starts nothing.
- Verified by: A loop test that runs the go verb and the tick with no sign of the owner.

**SC-52.** If no account can take a worker, then the loop MUST stop before it changes the steer or a slot.
<!-- id: SRS-SC-52 | sdd: SDD-4.8 -->

- Behavior: The loop asks the account service for one account before each dispatch. A named account is used or refused; no second account takes its place.
- On failure: The go verb exits with code 2.
- Verified by: A loop test with an account that is not signed in, and a loop test with an account registry that cannot be read.

**SC-53.** While one dispatch runs for a repository, the loop MUST refuse a second dispatch.
<!-- id: SRS-SC-53 | sdd: SDD-4.8 -->

- Behavior: The go verb, the resume verb and the tick hold one lock of the repository.
- On failure: The second dispatch exits with code 3 and changes nothing. A lock that a stopped dispatch left stays until a person removes it.
- Verified by: A workspace test that holds the lock and runs the go verb.

**SC-54.** The loop MUST run at most the configured number of workers of one repository at one time.
<!-- id: SRS-SC-54 | sdd: SDD-4.8 -->

- Behavior: The limit is a variable of the loop; the default is 3. The dispatch and the resume count the live workers before each start.
- Observable: The loop prints that the worker limit is reached.
- On failure: A limit that is no positive number stops each loop verb with exit code 2.
- Verified by: A loop test that resumes a task while one worker runs and the limit is 1.

**SC-55.** When the loop gives a task to a slot, the loop MUST write a brief with the task, the scope and the worker rules.
<!-- id: SRS-SC-55 | sdd: SDD-4.8 -->

- Behavior: The brief tells the worker to commit on the detached head, to stay in the scope, to run the check or the short proof one time, and to write its report or its blocker and stop. It names the task file or the issue as the request.
- Observable: The brief is a file of the slot that Git does not track.
- Verified by: A loop test that reads the brief of a file task for the task file and for the rules.

**SC-56.** If a worker passes its time limit, then the loop MUST stop the worker and each process that the worker started.
<!-- id: SRS-SC-56 | sdd: SDD-4.9 -->

- Behavior: A supervisor process starts the worker in its own process group. At the limit it ends the group, and after 5 seconds it ends each process that is left.
- Observable: The exit record has the code 124 and the time limit as the reason.
- Verified by: A supervisor test with a process that sleeps past a limit of 1 second.
- Limits: The default limit is 1800 seconds. A turn limit of the worker command also applies; its default is 60 turns.

**SC-57.** The loop MUST give a worker only the environment variables on the allow list.
<!-- id: SRS-SC-57 | sdd: SDD-4.9 -->

- Behavior: The list holds the home folder, the path, the user, the language, the session naming variables and the names that the owner lists for the repository. The loop refuses the name of a credential in the list of the owner.
- Verified by: A supervisor test with one listed variable and one variable that is not listed.
- Limits: A Pi worker also gets the metered key of the model gateway and its limits by name.

**SC-58.** When a worker run ends, the loop MUST record the exit code, the reason and the run time.
<!-- id: SRS-SC-58 | sdd: SDD-4.9 -->

- Behavior: The reasons are: exited, time limit, interrupted, failed to start. The output of the worker goes to a log in the ledger.
- Observable: The record is one JSON file for each task in the ledger of the goal.
- Verified by: A loop test that reads the record of a worker that exits with code 7.

**SC-59.** The loop MUST count a worker as running only while a live supervisor of the same repository holds its record.
<!-- id: SRS-SC-59 | sdd: SDD-4.9 -->

- Behavior: The loop compares the process, its start time, its folder and its command with the record that the supervisor wrote. A process number alone is no evidence.
- On failure: A live supervisor whose identity differs from its record stops the dispatch for inspection.
- Verified by: A loop test that counts one live supervisor against a limit of 1.

**SC-60.** A worker MUST continue to run when the session that started it ends.
<!-- id: SRS-SC-60 | sdd: SDD-4.9 -->

- Behavior: The supervisor runs in its own session, apart from the process group of the starter.
- Observable: The supervisor and the worker are alive after the group of the starter gets the end signal.
- Verified by: A loop test that ends the process group of the starter and then reads the exit record of the worker.

**SC-61.** When a user resumes a task, the loop MUST start a new worker run in the slot that holds the task.
<!-- id: SRS-SC-61 | sdd: SDD-4.10 -->

- Behavior: The new run gets the brief with the present scope line of the task. It is a new conversation, not a continued one.
- On failure: The loop skips a task that still runs, that is ready for review, that is blocked, or that has no brief or no slot.
- Verified by: A loop test that resumes a task in its worktree and reads the command of the new run.

**SC-62.** When a user drops a task, the loop MUST free the slot of the task and discard its work.
<!-- id: SRS-SC-62 | sdd: SDD-4.10 -->

- Behavior: The slot loses its task mark, and the next task sets the slot to the goal branch again.
- On failure: The loop refuses a task whose worker still runs or whose seat is not released.
- Verified by: A loop test that drops a task and then drops it a second time.

**SC-63.** When a user asks for the state of a repository, the loop MUST report the goal, each worker and each folded task.
<!-- id: SRS-SC-63 | sdd: SDD-4.11 -->

- Behavior: The report has the steer, the goal branch with its commits ahead of the base, the live workers, the state of each slot, the folded tasks and the pull request or the local merge. One verb prints text, and one verb prints the same facts as JSON.
- Observable: A worker state is one of: working, running, blocked, ready for review, no commits.
- Verified by: A loop test that reads the text and the JSON for a goal with one worker in a slot.
- Limits: With no open goal the report names the last goal that landed.

**SC-64.** When a user collects a cycle, the loop MUST write one report with the count of each task state.
<!-- id: SRS-SC-64 | sdd: SDD-4.11 -->

- Behavior: The report lists the tasks that are ready for review, that wait, that are blocked and that are folded, and the pull request of the goal. Its last line has the counts: planned, dispatched, running, ready, folded, blocked, decisions.
- Observable: The loop prints the report and keeps it in the ledger of the goal.
- Verified by: A loop test that collects a cycle of a repository with file tasks.
- Limits: The collect reads no transcript and no log. For a repository with file tasks it calls no forge.

**SC-65.** If a worker result is not ready, then the fold MUST refuse the result and leave the goal branch unchanged.
<!-- id: SRS-SC-65 | sdd: SDD-4.12 -->

- Behavior: A result is not ready when the worker still runs, is blocked, has uncommitted changes or no commit, commits a worker file or the managed context of a team seat, or conflicts with the goal branch.
- Observable: One line for each task says that it is folded, or gives the reason.
- Verified by: A loop test with a seat that is still attached and with a commit of the managed context. No test has a live worker, a blocked worker or a conflict today.

**SC-66.** If a task has no `spec` label and its result changes specification text, then the fold MUST refuse the result.
<!-- id: SRS-SC-66 | sdd: SDD-4.12 -->

- Behavior: A build task can change only the trace comment and the lock line of an item. The rule covers the specification, the decision records and the task files.
- On failure: The fold prints the first changed lines.
- Verified by: A loop test where a build task changes a requirement sentence and then only a trace comment.
- Limits: Where the registry line sets the domains layout or frozen decisions, the specification guard of the loop examines the result first (SC-19).

**SC-67.** If an owner act runs with no terminal of the owner and no approval record of the owner, then the loop MUST refuse the act.
<!-- id: SRS-SC-67 | sdd: SDD-4.14 -->

- Behavior: The owner acts are: the land at tier 2, 3 and 4, a push or a local merge of the close, the ready option, the finish, and the tidy with the apply option.
- On failure: The loop exits with code 4 and calls no forge.
- Behavior: An approval record is the record that the command guard writes when the owner says yes in the window of the client (GD-44 of the plugin rules). The act takes one record that names its verb, its repository and the tip commit of the goal. A land that runs the close takes one record for the two. The act takes a record only when Claude Code started the command (the variable `CLAUDECODE` is 1): no other client can ask the owner, so a record that the owner refused does not pass there.
- Verified by: A loop test of the finish, of the tidy with the apply option, and of the close with a push, with no terminal. A loop test of the finish and of the land at tier 2 with no terminal: refused with no record, with a record of a different verb and with a record of a different tip, and done with the record of the act. The land test also proves the refusal with a record and with no variable of Claude Code.
- Limits: Two cases need no terminal: a draft push of the close at tier 1 or tier 2, and the tidy of the daily timer.

**SC-68.** Where a repository has tier 1, the loop MUST permit an agent to land the goal on the base and push the base.
<!-- id: SRS-SC-68 | sdd: SDD-4.16 -->

- Behavior: The land moves the local base to the goal branch, as a fast-forward when it can be one, and pushes the base to the remote where one exists.
- Observable: The base and the base of the remote are the same commit, and the log has no merge commit.
- Verified by: A loop test that lands a tier 1 goal with no terminal.
- Limits: With no remote the land is on the machine only.

**SC-69.** Where a repository has tier 2, the land MUST move the local base to the goal and push the base.
<!-- id: SRS-SC-69 | sdd: SDD-4.16 | sys: SYS-PL-03 -->

- Actor: The owner, in a terminal.
- Behavior: The move is a fast-forward when it can be one, else one merge commit with the description of the goal. The push tells the push hook that it is the land.
- On failure: A base worktree with uncommitted changes, a conflict, and a moved base that no worktree holds stop the land with no change. A failed push is reported, and the base stays landed on the machine.
- Verified by: A loop test that is refused with no terminal and lands in a terminal.

**SC-70.** Where a repository has tier 3 and a GitHub forge, the land MUST make one push and one draft pull request.
<!-- id: SRS-SC-70 | sdd: SDD-4.16 -->

- Actor: The owner, in a terminal.
- Behavior: The land pushes the goal branch under its own name and opens the pull request against the base, with the description of the goal. A second land after more folds pushes to the same pull request and writes its title and body again.
- Observable: The ledger keeps the address of the pull request. The owner merges it.
- Verified by: A loop test of a tier 3 land with a recorded GitHub command. No test does this today.

**SC-71.** Where a repository has tier 3 and no GitHub forge, the land MUST push only the goal branch to the remote.
<!-- id: SRS-SC-71 | sdd: SDD-4.16 -->

- Actor: The owner, in a terminal.
- Behavior: The merge into the base is the act of the owner on the host. The finish closes the goal when the local base holds it.
- On failure: A repository with no remote stops the land.
- Verified by: A loop test of a tier 3 land to a bare remote. No test does this today.

**SC-72.** Where a repository has tier 4, the land MUST push only the goal branch to the remote `origin`.
<!-- id: SRS-SC-72 | sdd: SDD-4.16 -->

- Actor: The owner, in a terminal.
- Behavior: Tier 4 is a fork. The land never pushes to the upstream repository, and it changes no base.
- Verified by: A loop test of a tier 4 land with two remotes. No test does this today.

**SC-73.** When the loop closes a goal, the loop MUST write one description with one closing line for each folded task.
<!-- id: SRS-SC-73 | sdd: SDD-4.15 -->

- Behavior: The description has the four sections of the pull request template: what changed and why for each task, the last lines of the check, the deploy impact and the review notes. The title comes from the name of the goal branch and the task numbers.
- Observable: The loop prints the place of the description, the title and the next command.
- On failure: A goal with no folded task, and a goal worktree with uncommitted changes, stop the close.
- Verified by: A loop test that closes a goal with one folded task and reads the description.

**SC-74.** Where a repository is not tier 1 or tier 2, the loop MUST refuse a goal description that gives a tool as an author.
<!-- id: SRS-SC-74 | sdd: SDD-4.15 -->

- Behavior: The loop looks in the text of each folded task and in the description for a co-author trailer that names a tool and for a generated-with line.
- On failure: The close prints each such line, exits with code 1 and writes no description.
- Verified by: A loop test that closes a goal whose folded text has a generated-with line.

**SC-75.** Where the tasks of a repository are files, the close MUST merge the goal branch into the local base with one merge commit.
<!-- id: SRS-SC-75 | sdd: SDD-4.15 -->

- Actor: The owner, in a terminal, with the merge option.
- Behavior: The merge message is the title and the description of the goal. The close then moves the files of the folded tasks to the done folder and ends the goal.
- On failure: A checkout that is not on the base, uncommitted changes and a conflict stop the merge with no change. The push option is refused for such a repository.
- Verified by: A loop test that runs a goal from task files to the local merge.
- Limits: The close calls no forge.

**SC-76.** When a goal lands on the machine, the loop MUST remove the goal branch and the goal worktree.
<!-- id: SRS-SC-76 | sdd: SDD-4.15 -->

- Behavior: The loop also removes the check folder and the stop marker of a goal forge, records the goal as the last goal, and writes the steer pause.
- Observable: The status shows no open goal and names the last goal.
- Verified by: A loop test that reads the ledger and the branches after a land and after a local merge.

**SC-77.** If the pull request of a goal is not merged into the base, then the finish MUST refuse to close the goal.
<!-- id: SRS-SC-77 | sdd: SDD-4.15 -->

- Actor: The owner, in a terminal.
- Behavior: For a merged pull request the finish closes each folded issue, deletes the pushed branch on the remote, removes the goal branch and the goal worktree, and writes the steer pause. For a repository with file tasks the finish needs the goal branch in the local base.
- Verified by: A loop test of the finish with a recorded GitHub command for an open and for a merged pull request. No test does this today.

**SC-78.** Where the user does not apply the tidy, the tidy MUST only list the refs and the worktrees that it can remove.
<!-- id: SRS-SC-78 | sdd: SDD-4.17 -->

- Behavior: The list has three groups: merged branches of the remote, worktrees, and local branches.
- Observable: The last line says that the run is read-only and gives the command that applies it.
- Verified by: A loop test that runs the tidy with no option and finds each branch in place.

**SC-79.** The tidy MUST write each ref to a bundle before it deletes the ref.
<!-- id: SRS-SC-79 | sdd: SDD-4.17 -->

- Behavior: The bundle and a list of the refs are in a dated folder of the ledger. The tidy verifies the bundle.
- Observable: The tidy prints the command that restores a branch from the bundle.
- On failure: A bundle that fails its verification stops the tidy, and nothing is deleted.
- Verified by: A tidy test that applies the tidy and lists the heads of the bundle.

**SC-80.** The tidy MUST NOT list or delete the base, a kept trunk, the open goal branch or the head of an open pull request.
<!-- id: SRS-SC-80 | sdd: SDD-4.17 -->

- Behavior: A kept trunk is a branch in the setting `keep` of the registry line: a branch that the host protects or checks. The names `main` and `develop` are kept in each repository.
- Verified by: A tidy test with two kept trunks and one old branch, on the machine and on the remote.

**SC-81.** The tidy MUST remove a worktree only when it is clean, has no live session and has no unmerged branch.
<!-- id: SRS-SC-81 | sdd: SDD-4.17 -->

- Behavior: A worktree with a detached head counts as merged. The tidy never removes the main checkout, the goal worktree, a worker slot or the check folder of a goal forge.
- Verified by: A tidy test with a clean merged worktree, a worktree with changes and a worker slot. No test does this today.
- Limits: A live session is a Claude Code process with the worktree as its folder. The tidy does not see a session of a different runtime.

**SC-82.** Where the forge of a repository is `bare`, the tidy MUST also remove the merged branches of the remote.
<!-- id: SRS-SC-82 | sdd: SDD-4.17 -->

- Behavior: The tidy fetches the remote, lists each branch that is merged into the base of the remote, and deletes it on the remote after the bundle. For a repository with GitHub issues the tidy reads the remote also, and it keeps the head of each open pull request.
- Verified by: A tidy test with a bare remote that holds a merged branch, a kept trunk and an open branch.

**SC-83.** The new repository command MUST make each repository from the templates of the platform release.
<!-- id: SRS-SC-83 | sdd: SDD-4.19 -->

- Behavior: The templates give the agent instructions, the contribution policy, the pull request template, the code owners file, the workflows, the check scripts, the version script, the empty specification and the task folder. The command adds an ignore file, a first README and one hygiene test, and it writes no language skeleton.
- On failure: A target folder that is not empty, and a tier outside 1 to 4, stop the command with exit code 2.
- Verified by: A test that runs the command through a link, as the installed command, and finds the template files.
- Limits: With no GitHub name the command makes no remote and pushes nothing.

**SC-84.** A new repository MUST start with one commit on `main` and the tag `v0.1.0`.
<!-- id: SRS-SC-84 | sdd: SDD-4.19 -->

- Behavior: The tag makes the version derivable from the first commit.
- Observable: The version script prints 0.1.0 in the new repository.
- Verified by: A test that reads the version of a new repository.

**SC-85.** A new repository MUST have a `develop` branch only at tier 3.
<!-- id: SRS-SC-85 | sdd: SDD-4.19 -->

- Behavior: At tier 3 the checkout stays on `develop`, and that branch is the base. At tiers 1, 2 and 4 the command takes the name `develop` out of the instructions, the workflows and the hygiene check, and the base is `main`.
- Verified by: A test that lists the branches of a new tier 1, tier 2 and tier 3 repository.

**SC-86.** The new repository command MUST write the tier into the agent instructions of the new repository.
<!-- id: SRS-SC-86 | sdd: SDD-4.2, SDD-4.19 -->

- Behavior: The tier is an option of the command; the default is 2 for a personal repository and 3 for each other repository. The instructions tell the agent to find the tier before it changes a file.
- Verified by: A test that reads the tier line of a new tier 1, tier 2 and tier 3 repository.

**SC-87.** Where the user asks for registration, the new repository command MUST add one registry line with the tier, the base and the tracker.
<!-- id: SRS-SC-87 | sdd: SDD-4.19 -->

- Behavior: The line has the mode `local` and file tasks, or the mode `owner` and GitHub issues where the user names a GitHub repository. The task form of the line follows TK-10.
- On failure: A repository that the registry holds stays unchanged. With no registration the command prints the line for the owner.
- Verified by: A test that compares the registry line of a new personal repository and of a new company repository.

**SC-88.** Where the user names a GitHub repository, the new repository command MUST create it, push each branch and apply the branch rules.
<!-- id: SRS-SC-88 | sdd: SDD-4.19 -->

- Behavior: The rules protect `main`, and `develop` at tier 3: no deletion, no forced push, a pull request with one approval of a code owner, and two status checks. The command sets the base as the default branch and permits merge commits only.
- On failure: Where GitHub refuses a rule set, the command says so and prints the command that applies it later.
- Verified by: A test that runs the command with a recorded GitHub command. No test does this today.

**SC-89.** A new repository MUST derive its version from its Git tags and its branch.
<!-- id: SRS-SC-89 | sdd: SDD-4.20 -->

- Behavior: On a release tag the version is the tag. After a tag it is the next patch number with the branch slug, the distance to the tag and the short commit ID.
- Observable: No file of the project holds the version.
- Verified by: A test that reads the version on the tag and after one commit on a branch.

**SC-90.** The check of a new repository MUST refuse a commit message that gives a tool as an author.
<!-- id: SRS-SC-90 | sdd: SDD-4.20 -->

- Behavior: The hygiene check reads each commit after the base. It refuses a co-author trailer that names a tool, a generated-with line, a subject that is not in the form of type, scope and summary, and an added line of source or documents that names a tool.
- On failure: The check prints each finding with its commit or its file and line, and exits with code 1.
- Verified by: A test of the template check on a history with a tool trailer, a generated-with line and a plain message.

**SC-95.** The workspace command MUST pass only a listed verb and validated arguments to the loop.
<!-- id: SRS-SC-95 | sdd: SDD-4.23 -->

- Behavior: The verbs are status, plan, start, go, pause and collect. The start takes one goal branch name, and only the go verb takes the words only or skip with task numbers.
- Observable: With the dry run option the command prints the loop command and the registry, and it starts nothing.
- On failure: A different verb, a different argument and a project with no registry line are refused with exit code 2.
- Verified by: A workspace test with a fold verb, with an argument that holds a shell command, and with a dry run.

## GD. Guards and checks
<!-- section: SRS-GD | sys: SYS-PL-04 -->

This part of the platform refuses a command or a Git operation that changes a protected ref or the work of a different session, and it runs the full check of a tree one time for one state of that tree. The agents in Claude Code, Codex and Pi meet the command guard before each shell command, and each person and each tool that runs Git on the machine meets the Git hooks. The harness guards reach Claude Code fully, Codex and Pi in part and Zed not at all, so the Git hooks carry the push rules and the commit rules to each local interface. The stop check keeps a session from a stop on a tree whose check fails, and the pass record keeps the cost to one run. The format hook and the notify hook are two small helpers of a Claude Code session: one formats a file after an edit, and one calls the owner when a session waits or fails.

The reasons:

- GD-24: No tool or model attribution reaches the record of a professional repository.
- GD-25: Tier 2 lands only through the owner, and the Git hooks cover each local push.
- GD-26: A global hooks path does not turn the hooks of a repository off.
- GD-33: A tree that passed before costs nothing, and a session does not stop on changes that no check saw.
- GD-34: The agent reports the failure and does not stop on a tree whose check fails.
- GD-35: Without this rule a check that fails would block each stop of the session.
- GD-36: One orchestrator and its workers share the tree, and the orchestrator runs the full check one time for each batch.
- SC-11: The harness guards reach Claude Code fully, Codex and Pi in part and Zed not at all, so Git hooks carry the rules to each local interface.
- GD-01: Nothing that was pushed for review is written again.
- GD-02: A branch of a desktop session is work in progress and is never pushed.
- SC-14: A branch of a desktop session is work in progress and is never pushed.
- SC-16: Zed has no platform guard, so a write of its built-in agent would pass each harness guard.

**SC-11.** If a push changes a protected ref, then the Git hooks MUST refuse the push for each local interface.
<!-- id: SRS-SC-11 | sdd: SDD-5.12 -->

- Actor: A person or an agent that runs Git on the machine: Claude Code, Codex, Pi, Zed or a terminal.
- Behavior: The protected refs are the branches main, master and develop. A push to one of them and a delete of one of them are refused, and an unregistered repository gets the rules of tier 3.
- Observable: Git stops the push with one line that starts with `raspy pre-push:` and names the ref and the tier. The remote ref does not change.
- Verified by: The pre-push tests push to a local bare remote with plain Git and no agent tool, at each tier and from a linked worktree. The installer tests prove the global hooks path.
- Limits: At tier 1 a fast-forward push of main or master passes, and at tier 0 the hooks apply no push rule. The land verb has its own rule in this section.

**GD-01.** If a push is a force update of a ref, then the Git hooks MUST refuse the push at each tier.
<!-- id: SRS-GD-01 | sdd: SDD-5.12 -->

- Behavior: A force update is a push where the old commit of the remote ref is not an ancestor of the new commit. An old commit that the local repository does not hold also counts, and the reason tells the user to fetch first.
- Observable: The remote ref keeps its old commit.
- Verified by: The pre-push tests of a rewritten branch at tiers 1 to 4, with the force option and with a plus refspec, and with the land variable set.
- Limits: The land verb does not lift this rule.

**GD-02.** If a push sends a branch whose name starts with wip/, then the Git hooks MUST refuse the push at each tier.
<!-- id: SRS-GD-02 | sdd: SDD-5.12 -->

- Behavior: The reason tells the user to rename the branch to a type and a short description first.
- Observable: The remote gets no ref with that name.
- Verified by: The pre-push test of a wip branch at tiers 1 to 4.

**SC-14.** Each desktop session MUST work on a branch whose name starts with wip/.
<!-- id: SRS-SC-14 | sdd: SDD-5.20 -->

- Behavior: The session entry gives the rule to each agent. The agent renames the branch to a type and a short description before a push.
- Verified by: The session entry holds the rule. No test proves the name of the branch.
- Limits: No part of the platform makes or checks the name of the branch. The Git hooks and the command guard refuse the push of such a branch.

**SC-16.** The Zed agent MUST NOT write code in a registered repository.
<!-- id: SRS-SC-16 | sdd: SDD-5.20 | gap: #23 -->

- Behavior: A write in Zed goes through Claude Code or Codex over the agent client protocol, so the guards of that agent apply. The built-in agent of Zed uses a read profile and asks before each tool.
- Verified by: The check steps of the Zed setup document, which the owner does by hand on the Mac. No test in the repository proves the rule.
- Limits: Zed has no command guard. The Git hooks and the server rules still apply to a push from Zed.

**SC-17.** Each agent MUST write commit text, pull request text and issue text in ASD-STE100.
<!-- id: SRS-SC-17 | sdd: SDD-5.20 -->

- Behavior: The session entry, the guidance of the worker seat and of the control seat and the brief of a loop worker give the rule. The type prefix of a title stays.
- Verified by: A test reads the rule in the session entry, in the guidance of the worker seat and of the control seat, and in the brief of a loop worker.
- Limits: No hook and no check reads the text of a commit, a pull request or an issue for this rule.

**GD-24.** Where a repository has tier 3, the Git hooks MUST refuse the push of a branch whose name starts with a tool name.
<!-- id: SRS-GD-24 | sdd: SDD-5.12 -->

- Behavior: The tool names are those of the three coding agents, each with a slash after it.
- Verified by: The pre-push tests of three tool-named branches at tier 3 and of one at tier 2.
- Limits: An unregistered repository gets the rule of tier 3. At tiers 1, 2 and 4 such a branch passes.

**GD-25.** When the land verb pushes, the Git hooks MUST allow a fast-forward of a protected ref at tier 1 and tier 2.
<!-- id: SRS-GD-25 | sdd: SDD-5.12 -->

- Actor: A person or an agent that runs `raspy-implement land`.
- Behavior: The land verb sets the land variable for its own push. At tier 3 and tier 4 the variable changes nothing.
- Verified by: The pre-push tests of the land variable at tiers 1 and 2, with a force update and at tier 3.
- Limits: A force update stays refused with the variable set. The command guard refuses an agent command that sets the variable.

**GD-26.** The Git hooks MUST run the hook of the repository that has the same name, with the same input.
<!-- id: SRS-GD-26 | sdd: SDD-5.12 -->

- Behavior: A global hooks path turns the hooks of a repository off in Git. Each platform hook starts the hook of the repository when its own rules pass, and the result of that hook decides.
- Observable: A hook of the repository that exits with a fault still stops the commit or the push.
- Verified by: The tests of a repository hook for the push, for the commit message and for the commit.

**GD-33.** When a session stops in a tree with changes, the stop check MUST run the check-once command on that tree.
<!-- id: SRS-GD-33 | sdd: SDD-5.17 -->

- Actor: A Claude Code session.
- Behavior: Changes are uncommitted changes of tracked files, or commits that the upstream branch does not hold. The tree is the folder of the session that the harness names, so a session in a linked worktree gets the check of its own worktree.
- Observable: The session gets one line that starts with `raspy:` and gives the result.
- Verified by: The stop check tests of a changed tree, a second stop on the same state, a linked worktree, commits ahead of the upstream, a clean tree at its upstream, and a repository whose only check is the check file of the scripts folder.
- Limits: A clean tree at its upstream gets no check, and a project whose record turns the full check off gets none. The stop check and the check-once command find the check by one rule, so a repository with no check gets none.

**GD-34.** If the full check fails at a stop, then the stop check MUST block the stop.
<!-- id: SRS-GD-34 | sdd: SDD-5.17 -->

- Actor: A Claude Code session.
- Observable: The agent gets the folder of the tree and the last 30 lines of the check output.
- Verified by: The stop check tests of a check that fails and of a lock that a live process holds.
- Limits: A check that cannot start because a different check runs on the tree is no failure: the stop passes with one line.

**GD-35.** When a stop follows a block of the stop check, the stop check MUST let the stop through.
<!-- id: SRS-GD-35 | sdd: SDD-5.17 -->

- Behavior: The harness marks such a stop in the hook input. The stop check then runs no check.
- Verified by: The stop check test with the mark set, in spaced and in compact JSON.

**GD-36.** While a tree has the orchestrated marker, the stop check MUST NOT run the full check.
<!-- id: SRS-GD-36 | sdd: SDD-5.17 -->

- Behavior: The orchestrator of a forge writes the marker when it gives work to its workers and removes it at the end of the goal. The marker counts for each worktree of the repository.
- Observable: The session gets one line that says that the orchestrator runs the check.
- Verified by: The stop check test of a marked tree and its linked worktree, and the forge test that sets and removes the marker.
- Limits: An agent can still run the check-once command directly.

## LP. Loop and forge
<!-- section: SRS-LP | sys: SYS-PL-02 -->

This section says how a goal becomes tasks and how each task reaches one worker. A task is one file or one issue with a state, a scope and its dependencies, so that a worker gets one bounded request and needs no second source. The loop gives each ready task to one worker with one brief, and the goal forge lets many workers commit while one orchestrator runs one full check for a batch of results. The owner, the orchestrator and the workers use these parts through the loop commands, the forge commands and the task files, in a repository of each kind. The incoming file keeps candidate requirements out of each repository until the owner takes one in. A registered repository keeps no decision record by default, so the specification is the one record of a requirement.

The reasons:

- LP-01: For 24 tasks in batches of 6, the full check runs 4 times and not 25 times (docs/forge.md).
- LP-02: Git records that a JSON task is done, so the task needs no done field (decision 0002).
- LP-04: Each repository keeps its tracker as it is: task files, GitHub issues or none (decision 0002).
- LP-06: The history of a task is the file and the merge that closed it (docs/tasks/README.md).
- LP-07: The number joins the task with its slot, its ledger line and its closing trailer (skills/implement/scripts/implement-tasks.py).
- LP-09: Intake writes the tasks on the goal branch, not in the main checkout (skills/intake/SKILL.md).
- LP-12: The acceptance of the owner is the gate: intake drafts a decision as proposed and stops (skills/intake/SKILL.md).
- LP-14: An old decision does not override the present specification (skills/intake/SKILL.md).
- LP-15: No new decision can be written in this mode, so the word of the owner is the gate (skills/implement/scripts/implement-tasks.py).
- LP-19: The steer is the gate of the loop (skills/implement/SKILL.md).
- LP-22: A task is the whole request: the worker reads it and the specification that it cites, and nothing else (docs/tasks/README.md).
- LP-23: The specification is decided before it is built, so a change of it never rides inside a build task (skills/intake/SKILL.md).
- LP-25: One profile holds each value of the project, so that a rig of each runtime uses the same tools (docs/forge.md).
- LP-27: The profile does not state a value of the project record a second time (docs/forge.md; area PJ).
- LP-28: A runtime gives only the start of a one-task worker; each other part of the rig is files, Git and shell commands (docs/forge.md).
- LP-30: The owner reads each value before the rig uses it (docs/forge.md).
- LP-31: The control folder of the first rig had no history when it was lost (lib/raspy_implement/forge.py).
- LP-32: Reports go up as small files, and a wait in the background wakes the reader (docs/forge.md).
- LP-34: Heavy checks and short proofs take places of the machine in one fair line (docs/forge.md).
- LP-35: A wait costs less than a stop by the kernel (lib/raspy_implement/forge.py).
- LP-37: A task with no scope can change each file, so it runs alone (docs/forge.md).
- LP-41: A worker writes code and tests and runs only a short proof (docs/forge.md).
- LP-42: The orchestrator runs the full check one time on the batch (docs/forge.md).
- LP-44: One warm check folder keeps the dependencies and the build output between batches (docs/forge.md).
- LP-47: The orchestrator gives a failed task to the next free worker (lib/raspy_implement/forge.py, the culture text).
- LP-52: One orchestrator and its workers share the tree, and the orchestrator runs the full check for each batch (docs/source-control.md).
- LP-62: A worker runs with no person and cannot start a skill that only a person starts, so the brief names the file to read.
- LP-63: A repository that the loop makes works on a machine with no install of raspy, when a person opens it there.
- SC-08: One goal made 2N + 1 runs of the full check before; the design brings it to N + 1 (decision 0001).
- SC-10: The candidates make no commit and no branch (decision 0001, point 4; docs/source-control.md).
- SC-19: The specification is the only record of a requirement, and Git records each change of it (skills/intake/SKILL.md; docs/source-control.md).
- SC-22: One failed batch adds about three runs of the full check and loses no good task (docs/forge.md).
- SC-23: No check, no automatic fold (docs/forge.md).
- SC-24: A new context for each task is one of the mechanisms that make the forge fast (docs/forge.md).
- SC-25: The places are for the whole machine, so that two rigs stand in one line (docs/forge.md).
- SC-27: The rig is files, Git and shell commands, so that each runtime uses the same tools (docs/forge.md).
- SC-28: Git records each change of the specification, so a second ledger is not necessary (docs/source-control.md).
- TK-01: An audit of 1584 Markdown task files found free prose, acceptance mixed into the prose and stale status lines (decision 0002).
- TK-02: One strict schema keeps the tasks of each owned repository in the same form (decision 0002).
- TK-04: No task of the old form named a goal (decision 0002).
- TK-05: One repository already had 891 commits with the work trailer, so three open tasks read as closed; no repository used the closing trailer (decision 0002).
- TK-07: The loop stays one tool for each kind of repository (decision 0002).
- TK-10: The owner asked for typed tasks in each owned repository from now on, with no pilot in a company repository (decision 0002).
- TK-11: A first conversion compressed the task text to fit the typed fields; the typed fields index the task and do not replace its meaning (decision 0002, point 7).
- TK-12: The platform stays able to work with each kind of repository, and the move of a repository is a separate decision (decision 0002).
- TK-15: A task that needs more than eight checks is two tasks (skills/intake/SKILL.md).
- TK-16: Acceptance was mixed into the prose of the old tasks (decision 0002).
- TK-17: 1068 done task files still had the status ready; Git is the one record of done (decision 0002).
- TK-20: A repository does not depend on the platform to validate its tasks (decision 0002; area PJ).
- TK-21: The system does not lose the meaning and the language of a task (decision 0002, point 7).

**SC-08.** The full check MUST run one time on each worker result where the goal is not a forge.
<!-- id: SRS-SC-08 | sdd: SDD-6.6 | gap: #16 -->

- Behavior: The worker runs the full check on its last commit, and the check records the tree that passed. The fold examines only the conflicts, the scope and the specification.
- Observable: A second run on a tree that passed starts no check.
- Verified by: The loop test that reads the check step of a worker brief, and the tests of a tree that passed before.
- Limits: The close of the goal runs the full check one more time, on the goal branch.

**LP-01.** Where a goal runs as a forge, the forge MUST run the full check one time on each batch of results.
<!-- id: SRS-LP-01 | sdd: SDD-6.18 -->

- Behavior: The batch command stacks the results and runs the full check on the last commit of the stack. A worker runs only the short proof. When the folded goal tip is the tree that passed, the batch records the pass for the goal worktree, so the close of the goal starts no second check on that tree.
- Observable: The batch command prints the count of full checks, and the batch ledger keeps it.
- Verified by: The batch test that folds three tasks with one full check, and the land test that counts one run of the full check for a batch and its land.
- Limits: A batch that fails adds runs to find the first bad task. The close of the goal runs the full check again when the check of the repository is not the full check of the profile, or when the tree or the environment changed after the batch.

**SC-22.** If the full check fails on a batch, then the forge MUST fold only the tasks before the first task that fails.
<!-- id: SRS-SC-22 | sdd: SDD-6.18 -->

- Behavior: The forge searches the first task that fails in halves of the stack. The tasks behind it stay in their slots for the next batch.
- Observable: The batch command names the failed task and exits with 1.
- Verified by: The batch test with a bad task in the middle.

**SC-23.** Where the profile of a forge names no full check, the forge MUST NOT fold a task.
<!-- id: SRS-SC-23 | sdd: SDD-3.9, SDD-6.18 -->

- Behavior: The forge stacks the batch in the check folder and stops for the owner. The full check is the command that the profile states, or the check command of the project record that the profile names.
- Observable: The batch command says that nothing is folded and exits with 3.
- Verified by: The batch test of a profile with no full check, and the test of a profile that names a project record.

**SC-24.** A forge MUST give each task to a worker with a new context.
<!-- id: SRS-SC-24 | sdd: SDD-6.6, SDD-6.17 -->

- Behavior: The slot and the seat live for the goal, and the context lives for one task. All state is in files, so a new context loses nothing.
- Verified by: The brief tests and the test of a start by hand.

**SC-25.** The machine MUST run at most the configured number of heavy commands of all forges at one time.
<!-- id: SRS-SC-25 | sdd: SDD-6.15 -->

- Behavior: A command takes one place of the machine, and the waiters stand in one line where a later waiter does not pass an earlier one. The forge returns the exit code of the command that it runs.
- Observable: The command prints the place that it takes.
- Verified by: The test that starts three commands on one heavy place.

**SC-26.** While a running task shares a scope path with a ready task, the forge MUST NOT list the ready task as free.
<!-- id: SRS-SC-26 | sdd: SDD-6.16 -->

- Behavior: Two scope paths are shared when they are equal or one is a folder above the other. The list names the running task and the path that hold the ready task.
- Verified by: The tests of the ready list.

**SC-27.** When a session posts a report, the forge MUST write the report as one file in the inbox of the reader.
<!-- id: SRS-SC-27 | sdd: SDD-6.14 -->

- Behavior: The file holds the sender, the reader, the time and the text. A reader never sees half of a report, because the file gets its final name in one step.
- On failure: A name with a character that is not a lowercase letter, a digit or a hyphen stops the post, and so does an empty text.
- Verified by: The channel tests.
- Limits: A report is a request of a teammate. It gives no permission and is never the word of the owner.

**LP-02.** When the loop folds a task, the fold commit MUST carry the work trailer and the closing trailer of that task.
<!-- id: SRS-LP-02 | sdd: SDD-6.2 -->

- Behavior: The fold moves a Markdown task file to the done folder in the same commit. A JSON task file stays in its place.
- Verified by: The loop test that reads the trailer text of the fold, and the test that only a Markdown task moves.

**LP-03.** The tier record of each repository MUST give the place of the incoming file as the incoming setting states.
<!-- id: SRS-LP-03 | sdd: SDD-6.9 -->

- Behavior: With the value `state`, the default, the file is in the state folder of the platform and has the name of the repository. With the value `project`, the file is in the docs folder of the main checkout.
- On failure: A different value makes the registry line invalid, and the command exits with a failure.
- Verified by: The test of the tier record with each value and with a wrong value.

**LP-04.** The loop MUST read the tasks of a project from the place that its tracker setting names.
<!-- id: SRS-LP-04 | sdd: SDD-6.1, SDD-6.5 -->

- Behavior: With the value `files`, the tasks are files in the task folder on the base branch; with `github`, they are the open issues of the repository. With `side`, they are files in the side folder of the project.
- Observable: `raspy-implement tier` prints the tracker.
- Verified by: The loop tests of a local repository, which calls no GitHub command, and the tests of the side folder.
- Limits: A registry line with no tracker gets files in the local mode and GitHub issues in each other mode.

**LP-05.** If the tracker of a project is GitHub, then the task commands of the loop MUST refuse the project.
<!-- id: SRS-LP-05 | sdd: SDD-6.1 -->

- Behavior: The task commands list, number, write, examine and show task files.
- Observable: The command says that the project keeps its tasks as GitHub issues and exits with 2.
- Verified by: The loop test of the task commands on a GitHub project.

**LP-06.** When a Markdown task file moves to the done folder, the loop MUST read that task as closed.
<!-- id: SRS-LP-06 | sdd: SDD-6.1, SDD-6.2 -->

- Behavior: A Markdown task is one file with the number of the task and a short name. Its first heading is the title, and its lines give the status, the labels, the scope and the dependencies.
- Verified by: The loop test that runs from task files to a local merge.

**LP-07.** If two task files have one number, then the loop MUST refuse to read the tasks.
<!-- id: SRS-LP-07 | sdd: SDD-6.1 -->

- Observable: The command names each such number and exits with a failure.
- Verified by: The loop test where two branches take the same number.

**LP-08.** The loop MUST NOT give a new task a number that a task of the base or of the checkout holds.
<!-- id: SRS-LP-08 | sdd: SDD-6.3 -->

- Behavior: The next number is one more than the highest number of an open task or a done task.
- Verified by: The loop test of the next number with a done task.
- Limits: Two branches that do not see each other can take the same number; the task check and the merge show it.

**LP-09.** When a user makes a new task, the loop MUST write the task file in the worktree where the command runs.
<!-- id: SRS-LP-09 | sdd: SDD-6.3 -->

- Behavior: The new task is a draft unless the user asks for a ready task. The command needs a title of one line and a scope, and it prints the path of the file.
- On failure: A title of more than one line, an empty title and a missing scope stop the command, and no file is written.
- Verified by: The loop test that writes a task in a second worktree.

**LP-10.** Where the task form of a project is JSON, the loop MUST write each new task as a JSON draft.
<!-- id: SRS-LP-10 | sdd: SDD-6.3 -->

- Behavior: The draft holds a marked place for the brief and for the first acceptance check. The command writes only a task of the kind code or spec.
- On failure: A new JSON task with no goal stops the command.
- Verified by: The loop tests of a new task with the JSON form, with no goal and with the default form.

**LP-11.** If an open task file is one that the loop cannot read correctly, then the task check MUST name the file and fail.
<!-- id: SRS-LP-11 | sdd: SDD-6.3 -->

- Behavior: The causes are: no title, a status that is not ready or draft, no scope line, no dependency line, and a dependency on itself or on a number with no task file. A ready JSON task that still holds a marked place of the draft is a cause also.
- Observable: With no problem, the check prints the count of open tasks.
- Verified by: The loop tests of a bad Markdown task and of a ready JSON task with a marked place.

**LP-12.** Where a repository has `decisions=open`, the loop MUST NOT give a worker a ready task that cites a decision record that is not accepted.
<!-- id: SRS-LP-12 | sdd: SDD-6.4 -->

- Behavior: A citation is the path of a decision record or a decision line with its number. The task list shows the task as waiting, with the decision and its status.
- Verified by: The loop test where a task waits for the decision of the owner, in a repository with `decisions=open`.

**LP-13.** Where a repository has `decisions=open`, the loop MUST NOT give a worker a ready task with a governed label that cites no accepted decision record.
<!-- id: SRS-LP-13 | sdd: SDD-6.4 -->

- Behavior: The owner lists the governed labels, for example legal, in the environment of the loop. With no list, a label holds no task.
- Verified by: The loop test where a task with a legal label waits, in a repository with `decisions=open`.

**LP-14.** Where a repository has `decisions=none` or `decisions=frozen`, a decision record that a task cites MUST NOT hold the task.
<!-- id: SRS-LP-14 | sdd: SDD-6.4 -->

- Behavior: A cited decision record is history with these values. The value `none` is the default of a registered repository.
- Verified by: The loop tests of the two values: a task that cites a proposed decision is ready, and a task that cites an absent decision is ready.

**LP-15.** Where a repository has `decisions=none` or `decisions=frozen`, the loop MUST hold each ready task with a governed label for the owner.
<!-- id: SRS-LP-15 | sdd: SDD-6.4 -->

- Behavior: The task waits until the owner removes the label or gives the task to a person. The task list says that the task needs the word of the owner.
- Verified by: The loop test of the default value, where a task with a legal label waits for the word of the owner.

**LP-16.** While a dependency of a ready task is not closed and not folded, the loop MUST NOT select the task.
<!-- id: SRS-LP-16 | sdd: SDD-6.5 -->

- Behavior: The plan lists the task as skipped, with each dependency that it waits for.
- Verified by: The loop test where the second task waits for the first.

**LP-17.** The loop MUST NOT select two tasks with overlapping scope paths for one dispatch.
<!-- id: SRS-LP-17 | sdd: SDD-6.5 -->

- Behavior: Two paths overlap when one starts with the other. The plan lists the later task as skipped, with the path.
- Verified by: A plan test with two overlapping tasks, which is not written.

**LP-18.** While the count of running workers is at the worker limit, the loop MUST NOT start a worker.
<!-- id: SRS-LP-18 | sdd: SDD-6.5, SDD-6.17 -->

- Behavior: The limit is 3 unless the environment of the loop states a different number. A forge gives the worker limit of its profile to the loop.
- Observable: The loop says that the worker cap is reached.
- Verified by: The loop test of a resume at the limit.

**LP-19.** While the steer of a repository is pause, the scheduled dispatch MUST NOT start a worker.
<!-- id: SRS-LP-19 | sdd: SDD-6.5 -->

- Behavior: The steer is go or pause, and a missing steer is pause. The end of a goal writes pause.
- Verified by: The loop tests that read the steer; a test of a scheduled dispatch at pause is not written.

**LP-20.** If the owner is not present, then the loop MUST NOT start a paid worker.
<!-- id: SRS-LP-20 | sdd: SDD-6.5 -->

- Behavior: The owner is present at a terminal, or in a session that the owner started through one of the portals term, desk and phone. A service unit and a scheduled dispatch alone start no paid worker.
- Observable: The loop says that nothing is dispatched, and the steer does not change.
- Verified by: The loop test that paid workers start only on the word of the owner.

**LP-21.** While a worker holds a task, the loop MUST NOT start a second worker for that task.
<!-- id: SRS-LP-21 | sdd: SDD-6.5 -->

- Behavior: One dispatch runs at one time for a repository. A second dispatch is refused while the first holds the lock.
- Verified by: The tests of the dispatch lock.

**LP-22.** When the loop gives a task to a worker, the loop MUST write one brief in the slot of the worker.
<!-- id: SRS-LP-22 | sdd: SDD-6.6 -->

- Behavior: The brief names the task, its scope, the limits of the worker and the check to run, and it says where to read the task. The worker reports with a result file or a blocked file in the same slot and stops.
- Verified by: The loop tests that read the brief of a slot.

**LP-23.** If a task with no spec label changes the text of the specification, then the fold MUST refuse the task.
<!-- id: SRS-LP-23 | sdd: SDD-6.7 -->

- Behavior: Such a task can change only the trace comment and the lock line of an item; in the domains layout, only the status, tests and code lines. The refusal shows the changed lines.
- Verified by: The loop tests of a build task that changes a requirement, one for each layout.

**LP-24.** Where the specification layout is domains, the fold MUST refuse a marker change of an item that the task does not cite.
<!-- id: SRS-LP-24 | sdd: SDD-6.7 -->

- Behavior: The marker lines are the status, tests and code lines of an item. The generated index of the specification is free.
- Verified by: The loop test of the frozen mode with a marker of a second item.

**LP-25.** Each forge command MUST read one profile from the rig folder.
<!-- id: SRS-LP-25 | sdd: SDD-6.12 -->

- Behavior: The rig folder is the folder of the option, else of the environment, else the folder of the command or a folder above it that holds a profile. `raspy-forge profile` prints the profile with its defaults and the values of the project record.
- On failure: With no rig folder or no profile, the command says how to make one and exits with 2.
- Verified by: The forge tests, which each read a profile from a rig folder.

**LP-26.** If the profile holds an unknown field or a value outside its range, then the forge MUST refuse the profile.
<!-- id: SRS-LP-26 | sdd: SDD-6.12 -->

- Behavior: The count of places of each kind is from 1 to 16, and the worker limit is from 1 to 99. The schema name of the profile is fixed. A field that an older profile held and that nothing read (the build command, the wait time of a batch and the review kinds) is refused as a removed field.
- Observable: The command names the field and exits with 2.
- Verified by: The forge tests of an unknown field and of each removed field.

**LP-27.** Where the profile names a project record, the forge MUST take each value that the profile leaves empty from that record.
<!-- id: SRS-LP-27 | sdd: SDD-6.12 -->

- Behavior: The values are the repository, the worker limit from the slots of the record, and the full check from the check command of the record. With no project record, the profile names the repository itself, and the worker limit is the slots of its registry line.
- On failure: A project with no such name, a project with more than one fitting repository, and a repository that differs from the record are refused.
- Verified by: The forge test of a profile that names a project record.

**LP-28.** Where the profile states the kind of a rig, the forge MUST start each worker in the way of that kind.
<!-- id: SRS-LP-28 | sdd: SDD-6.12, SDD-6.17 -->

- Behavior: The kinds are: forge, one headless run for each task; openrig, one seat of a running rig; harness, a start by hand; api, one headless run on the metered key. With a start by hand, the loop prepares the slot and the brief and starts no process.
- On failure: An unknown kind, a worker runtime that differs from the kind, and a seat runtime with no rig are refused.
- Verified by: The forge tests of the kind and of a start by hand.

**LP-29.** Where the profile names a worker model, the loop MUST start each worker of the forge with that model.
<!-- id: SRS-LP-29 | sdd: SDD-6.17 -->

- Behavior: The name is a model, a tier of the model file or a role.
- Verified by: The loop test of a model name; a forge test of the profile field is not written.

**LP-30.** When the owner asks for the profile of a repository, the forge MUST print a proposal and write no file.
<!-- id: SRS-LP-30 | sdd: SDD-6.13 -->

- Behavior: The proposal comes from the files of the checkout: the package manager, the scripts, and a check script as the full check. Where a project record holds the checkout, the proposal names the project and repeats no value of the record.
- Observable: The notes say what the forge found and that nothing is written.
- Verified by: The forge tests of the proposal and of each project type.

**LP-31.** When the owner confirms the proposal, the forge MUST make the rig folder as a Git repository of its own.
<!-- id: SRS-LP-31 | sdd: SDD-6.13 -->

- Behavior: The folder gets the profile, the culture text and the rig file of the team tool, and Git ignores the inbox, the failure logs and the two ledgers. The repository of the project gets no tracked file of the forge.
- On failure: A rig folder that already holds a profile is refused, and the owner changes that profile by hand.
- Verified by: A test of the write option, which is not written.

**LP-32.** When a reader waits on its inbox, the forge MUST print each new report and move it to the read folder.
<!-- id: SRS-LP-32 | sdd: SDD-6.14 -->

- Behavior: The read folder is the record of the channel. A wait with no report ends at its time limit with one line, and only the newest wait of an inbox reads it.
- Verified by: The channel test where a post is read one time.
- Limits: With the memory option, the wait also ends when the free memory of the machine stays low.

**LP-33.** When a user asks for the stale reports, the forge MUST list each report that no reader read in the given time.
<!-- id: SRS-LP-33 | sdd: SDD-6.14 -->

- Behavior: The default time is five minutes.
- Verified by: The channel test of a stale report.

**LP-34.** The machine MUST run at most the configured number of light commands of all forges at one time.
<!-- id: SRS-LP-34 | sdd: SDD-6.15 -->

- Behavior: The short proof of a worker takes a light place. The default is three light places and one heavy place.
- Verified by: The place tests use one heavy place; a test that fills the light places is not written.

**LP-35.** While the free memory of the machine is below the minimum of the profile, a forge command MUST NOT start in a place.
<!-- id: SRS-LP-35 | sdd: SDD-6.15 -->

- Behavior: A heavy command needs the full minimum, and a light command needs half of it. The command keeps its place while it waits, and the kernel stops this command first if memory runs out.
- Verified by: A test with a high minimum, which is not written.

**LP-36.** Where the profile states a load limit, a forge command MUST NOT start while the load of the machine is at that limit or above.
<!-- id: SRS-LP-36 | sdd: SDD-6.15 -->

- Behavior: The load is the average of the last minute. The default profile states no load limit.
- Verified by: A test with a load limit, which is not written.

**LP-37.** While a task runs, the forge MUST NOT list a ready task with no scope as free.
<!-- id: SRS-LP-37 | sdd: SDD-6.16 -->

- Behavior: The list shows such a task as alone, with the tasks that it waits for.
- Verified by: The ready list test of a task with no scope.

**LP-38.** The forge MUST NOT hold a ready task for a shared path that the profile lists as wide.
<!-- id: SRS-LP-38 | sdd: SDD-6.16 -->

- Behavior: A wide path is a file or a folder that many tasks change, for example a registry of contracts.
- Verified by: The ready list test of a wide path.

**LP-39.** If the tracker of the project is GitHub, then the forge MUST refuse each command that reads tasks.
<!-- id: SRS-LP-39 | sdd: SDD-6.16 -->

- Behavior: The commands are the ready list, the brief of a task and the batch. This version reads task files only, in the repository or in the side folder.
- Verified by: A forge test with a GitHub tracker, which is not written.

**LP-40.** When a user asks for the ready list, the forge MUST show each ready task as free, in work or held.
<!-- id: SRS-LP-40 | sdd: SDD-6.16 -->

- Behavior: The list holds only a task that the loop can give to a worker and whose dependencies are closed. The last line gives the counts and the worker limit.
- Verified by: The tests of the ready list.

**LP-41.** Where a goal runs as a forge, the worker brief MUST name the short proof of the profile.
<!-- id: SRS-LP-41 | sdd: SDD-6.6, SDD-6.17 -->

- Behavior: The short proof is the cheap command of the profile, then the proof command through a light place. The proof command can hold a mark for the tests: the output of the command for affected tests, or the test files of the change.
- Verified by: The forge test that reads the brief of a slot.
- Limits: With no proof in the profile, the brief tells the worker to run no check.

**LP-42.** Where a goal runs as a forge, the worker brief MUST forbid the full check and the build.
<!-- id: SRS-LP-42 | sdd: SDD-6.6, SDD-6.17 -->

- Verified by: The forge test that reads the brief of a slot, and the test that a worker of a plain loop still runs the full check.

**LP-43.** When a user asks for the brief of a task, the forge MUST print its scope, the worker rules and the report command.
<!-- id: SRS-LP-43 | sdd: SDD-6.17 -->

- Behavior: The default rules tell the worker to write code and tests only, to keep inside the scope, to start no agent and to stop when the acceptance holds. The brief also names the short proof and the trailer of the commit.
- On failure: A number that is no open task is refused.
- Verified by: The forge test of the brief of a task.
- Limits: The brief file that the loop writes in a slot does not hold the worker rules of the profile.

**LP-44.** The forge MUST run the full check of each batch in one check folder that keeps its build output.
<!-- id: SRS-LP-44 | sdd: SDD-6.18 -->

- Behavior: The check folder is a detached worktree of the repository at the goal tip. The forge stacks one commit for each task there, in the order of the batch.
- Verified by: The batch tests, and the test that the tidy does not list the check folder.

**LP-45.** If a result conflicts with the results before it in the batch, then the forge MUST leave that task out.
<!-- id: SRS-LP-45 | sdd: SDD-6.18 -->

- Behavior: A result that adds nothing to the goal branch is left out also. The command names each such task and its reason.
- On failure: A batch with no task left is refused.
- Verified by: A batch test with a conflict, which is not written.

**LP-46.** If a batch names more tasks than the profile permits, then the forge MUST refuse the batch.
<!-- id: SRS-LP-46 | sdd: SDD-6.18 -->

- Behavior: The default is six tasks.
- Verified by: A batch test over the limit, which is not written.

**LP-47.** If the full check fails on a batch, then the forge MUST post the failed task and the end of its log to the orchestrator.
<!-- id: SRS-LP-47 | sdd: SDD-6.18 -->

- Behavior: The rig folder keeps the full log of each check, with the number of the task as its name.
- Verified by: The batch test with a bad task in the middle.

**LP-48.** Where the profile names an install command, the forge MUST run that command in the check folder before each full check.
<!-- id: SRS-LP-48 | sdd: SDD-6.18 -->

- On failure: An install command that fails stops the batch and names its log.
- Verified by: A batch test with an install command, which is not written.

**LP-49.** If the folded goal tip differs from the tree that passed the full check, then the forge MUST report the difference and fail.
<!-- id: SRS-LP-49 | sdd: SDD-6.18 -->

- Behavior: The forge compares the two trees when each good task of the batch folded. The task folder is not compared, because a Markdown task file moves at the fold.
- Verified by: A batch test with a fold that differs, which is not written.
- Limits: With the option for no fold, the batch only runs the check.

**LP-50.** The forge MUST add one line to the batch ledger for each batch that ends with a result of the full check.
<!-- id: SRS-LP-50 | sdd: SDD-6.19 -->

- Behavior: The line holds the time, the count of stacked tasks, of folded tasks and of full checks, the result, the failed task and the seconds.
- Verified by: The batch test that reads the ledger.

**LP-51.** When a user asks for the measure, the forge MUST print the folds, the checks and the checks for each fold of the ledger.
<!-- id: SRS-LP-51 | sdd: SDD-6.19 -->

- Behavior: The output also gives the batches, the failed batches, the hours and the folds for each hour. Each call adds one line to a trend ledger in the rig folder.
- On failure: With no ledger, the command says that no batch ran.
- Verified by: The batch test that reads the checks for each fold.

**LP-52.** While a goal runs as a forge, a session stop in the repository MUST NOT start the full check.
<!-- id: SRS-LP-52 | sdd: SDD-6.17 -->

- Behavior: The forge marks the repository when a start, a dispatch or a resume passes through its door to the loop. An agent can still run the check directly.
- Observable: The stop hook says that the tree is orchestrated.
- Verified by: The forge test of the mark, and the stop hook test of an orchestrated tree.
- Limits: The forge removes the mark when a close command of the loop passes through its door, also where the goal stays open.

**LP-53.** When a goal lands on the local base, the platform MUST remove the check folder and the mark of the forge.
<!-- id: SRS-LP-53 | sdd: SDD-6.17 -->

- Behavior: This is the land at the tiers 1 and 2, the local merge, and the finish of a local project. `raspy-forge end` removes only the mark, so that a stop runs the check again.
- Verified by: The forge test of the end command; a test of the check folder at the land is not written.
- Limits: The finish of a pushed goal does not remove the check folder.

**LP-60.** The platform MUST give `decisions=none` to each registered repository that names no value for that field.
<!-- id: SRS-LP-60 | sdd: SDD-7.4 -->

- Behavior: With `decisions=none` the repository keeps no decision record and no amendment log. The specification is the one record of a requirement, and Git records each change of it.
- Behavior: A repository that the registry does not name gets `decisions=open`. The platform sets no rule for the decision files of a repository that it does not know.
- Behavior: A new repository from the platform template holds no decision template and no amendment log.
- Observable: `raspy-implement tier` prints the value.
- On failure: A value that is not `none`, `frozen` or `open` makes the registry line invalid, and the command exits with a failure.
- Verified by: A test that reads the tier record of a line with no field, of a line with each value and of a path that no line names.

**LP-62.** Where the plugin method is installed, the worker brief MUST name the file of the method that fits the labels of the task.
<!-- id: SRS-LP-62 | sdd: SDD-6.6 -->

- Behavior: A worker runs with no person, so it cannot start a skill that only a person starts. The brief names the playbook file of the skill raspy for a bug, a feature, a refactoring or a performance task, the writing standard for a documentation task, and three playbooks to choose from for a task with no such label. A specification task gets no playbook. The brief says that the worker reads a skill by its file and that the brief and the rules of the repository win over a playbook.
- Observable: `raspy-implement method <labels>` prints the lines that a brief gets for those labels.
- Verified by: Tests of the lines for each kind of label, with no plugin method, and of each file that the lines name.
- Limits: The labels choose only the file. The worker decides how to follow it inside the brief.

**LP-63.** When the loop makes a new repository, the repository MUST name the marketplace raspy and its plugins spec, rules and implement in its project settings.
<!-- id: SRS-LP-63 | sdd: SDD-7.4 -->

- Behavior: The template holds the project settings file of Claude Code. It names the marketplace on GitHub and turns the three plugins on. Claude Code downloads no plugin for a project file: a person who opens the repository on a new machine installs each plugin one time, after the trust dialog (`claude plugin install spec@raspy --scope project`, and the same for rules and implement).
- Verified by: A test that makes a repository and reads its project settings file and the tracked files of its settings folder.
- Limits: The plugin method is not in the list: on a machine that links the skills, its descriptions would be in the list of a session two times. On a machine whose settings own the hooks, the hooks of the three plugins do nothing (the item SK-50 of the plugin rules).

## TK. Task items
<!-- section: SRS-TK | sys: SYS-PL-02 -->

Decision: 0002.

**TK-01.** Where the task form of a project is JSON, the project MUST keep each task as one JSON file.
<!-- id: SRS-TK-01 | sdd: SDD-7.4 -->

- Behavior: The task form is Markdown or JSON, and Markdown is the default. The file has the number of the task as its name, in the task folder of the repository.
- Observable: `raspy-implement tier` prints the task form.
- Verified by: The tests that read the tier record of a personal repository, of a company repository and of a folder with no registry line.

**TK-02.** Each JSON task MUST be valid against the one task schema of the platform.
<!-- id: SRS-TK-02 | sdd: SDD-7.2 -->

- Behavior: The schema is closed: it permits no unknown field, and it requires each necessary field and each type. An existing validator runs it, not platform code.
- Verified by: The schema test with one valid example of each kind.

**TK-03.** Each JSON task MUST have one kind from this list: code, spec, research, ops, decision, writing, data.
<!-- id: SRS-TK-03 | sdd: SDD-7.2 -->

- Verified by: The schema test finds one example of each kind and refuses an unknown kind.

**TK-04.** Each JSON task MUST name one goal.
<!-- id: SRS-TK-04 | sdd: SDD-7.2 -->

- Behavior: The goal is a short identifier of capital letters and a number, for example `G-2`.
- Verified by: The schema test of a task with no goal.
- Limits: No file of goals exists, so no check examines that the goal exists.

**TK-05.** When a commit on the base has the closing trailer of a JSON task, the loop MUST read that task as done.
<!-- id: SRS-TK-05 | sdd: SDD-6.2 -->

- Behavior: The closing trailer is `Closes: #N` with the number of the task. The trailer `Task: #N` means work on the task and closes nothing, and no trailer closes a Markdown task.
- Verified by: The loop tests of the closing trailer, of the work trailer alone and of a Markdown task.

**TK-06.** The loop MUST give a task to a worker only when the state of the task is ready.
<!-- id: SRS-TK-06 | sdd: SDD-7.1, SDD-6.5 -->

- Behavior: A ready task also needs a scope line and a dependency line; the plan lists a task without them as skipped. A draft task stays for its writer.
- Verified by: The loop tests where a draft task is not in the plan and not in the ready list.

**TK-07.** The loop MUST read the Markdown tasks and the JSON tasks of one repository in one shape.
<!-- id: SRS-TK-07 | sdd: SDD-6.1, SDD-7.1 -->

- Behavior: The shape is the one that a list of GitHub issues has: number, title, body and labels. The body of a JSON task has the same scope line and dependency line as a Markdown task, so the plan, the dispatch and the fold read both.
- Verified by: The loop test with one task of each form.

**TK-08.** When a user asks for the task view, the loop MUST write the open tasks as one HTML table with no styles.
<!-- id: SRS-TK-08 | sdd: SDD-7.3 -->

- Behavior: The table has one row for each open task: number, title, kind, goal, state, dependencies, labels, checks and file. The page has no style, no class and no script.
- Observable: `raspy-implement tasks` with the verb `view` prints the page.
- Verified by: The loop test that parses the page and finds no style.

**TK-09.** A repository MUST add its own fields of a JSON task only below the extension field, with keys that start with `x-`.
<!-- id: SRS-TK-09 | sdd: SDD-7.2 -->

- Behavior: The schema refuses an unknown field at the top of a task. The extension field has the name `ext`.
- Verified by: The schema tests of an unknown field at the top and of an extension key with no prefix.

**TK-10.** When the owner makes a personal repository, the platform MUST register the repository with the JSON task form.
<!-- id: SRS-TK-10 | sdd: SDD-7.4 -->

- Behavior: `new-repo` with the options `--register` and `--personal` writes the registry line. A repository that is not personal gets the Markdown form.
- Verified by: The `new-repo` tests of the registry line.

**TK-11.** Each JSON task MUST carry a brief that states the task in prose.
<!-- id: SRS-TK-11 | sdd: SDD-7.2 -->

- Behavior: The brief has from 1 to 12000 characters, in the language in which the repository writes tasks. The title is one line of 3 to 140 characters.
- Verified by: The schema tests of a task with no brief, with an empty brief and with a long title.

**TK-12.** The platform MUST NOT change the tracker of a project that does not use JSON tasks.
<!-- id: SRS-TK-12 | sdd: SDD-7.4 -->

- Behavior: Markdown task files, GitHub issues and a repository with no tracker work as before.
- Verified by: The loop tests with Markdown task files, and the tier test of a folder with no registry line.

**TK-13.** If a JSON task breaks the task schema, then the task check MUST name the task and fail.
<!-- id: SRS-TK-13 | sdd: SDD-7.2, SDD-6.3 -->

- Behavior: The check also fails a task whose identifier differs from the number in its file name. The task commands of the loop run it, and so does the check script of a repository from the template.
- On failure: With no validator on the machine, the check stops and names the package to install.
- Verified by: The schema test with each broken shape, and the loop test of an invalid JSON task.

**TK-14.** Each JSON task MUST hold the work fields that its kind requires.
<!-- id: SRS-TK-14 | sdd: SDD-7.2 -->

- Behavior: Code and spec need a scope; research needs questions and a deliverable; ops needs a host, steps and a rollback. Decision needs a question, two options or more and the path of its record; writing needs a destination and a form; data needs a source, a target and a transform.
- Verified by: The schema test with one broken example for each kind.
- Limits: The scope of a spec task is below the docs folder.

**TK-15.** Each JSON task MUST have from one to eight acceptance checks.
<!-- id: SRS-TK-15 | sdd: SDD-7.2 -->

- Verified by: The schema tests of a task with no check and with nine checks.

**TK-16.** Each acceptance check of a JSON task MUST state how it is verified.
<!-- id: SRS-TK-16 | sdd: SDD-7.2 -->

- Behavior: The ways are test, command, eval, review, artifact and host. Each way has its own necessary fields, for example the command of a command check, or the metric, the operator and the value of an eval.
- Verified by: The schema tests of an eval check with no metric and of a command check with a field of a different way.

**TK-17.** A JSON task MUST NOT have a field or a state that marks it as done.
<!-- id: SRS-TK-17 | sdd: SDD-7.2 -->

- Behavior: The states are draft, ready, blocked and cancelled. A blocked task states its reason and what it needs, and a cancelled task states its reason.
- Verified by: The schema test of a task with the state done.

**TK-18.** If the kind of a ready JSON task is not code or spec, then the loop MUST NOT give the task to a worker.
<!-- id: SRS-TK-18 | sdd: SDD-7.1 -->

- Behavior: The task gets the label `not-for-workers` and stays for a person. The task list shows it with the word person.
- Verified by: The loop test with a ready decision task.

**TK-19.** If the assignee of a ready JSON task is a person, then the loop MUST NOT give the task to a worker.
<!-- id: SRS-TK-19 | sdd: SDD-7.1 -->

- Behavior: The task gets the label `not-for-workers` and stays for that person.
- Verified by: The loop test with a ready code task for a person.

**TK-20.** When the owner makes a personal repository, the platform MUST copy the task schema and its check into the repository.
<!-- id: SRS-TK-20 | sdd: SDD-7.4 -->

- Behavior: The copy of the schema is equal to the schema of the platform. The check script of the new repository validates each JSON task file.
- Verified by: The `new-repo` test of the schema and its check, and the test that the template schema is the platform schema.

**TK-21.** The task body that the loop makes from a JSON task MUST end with the full brief.
<!-- id: SRS-TK-21 | sdd: SDD-7.1 -->

- Behavior: The worker reads the task file, and each tool that reads the body gets the same text.
- Verified by: The loop test that the body of a task ends with the brief.

## TM. Teams
<!-- section: SRS-TM | sys: SYS-PL-08 -->

a team, called a rig, is a set of agent seats that work together on one goal of one project. the owner gives a project a team with a named shape, starts it from a team folder outside the repository, and adds or removes worker seats one worktree at a time. the seats run under OpenRig, which the platform pins and starts only through its own launcher, so that a seat starts on the word of the owner, on a permitted account, and writes no file of OpenRig into a shared repository. the area also holds the limits and the identity of a worker process, because they decide how many workers of a team run and when one stops.

The reasons:

- TM-14: OpenRig writes a status line and a guidance block into the folder of a seat; in a shared repository these files show in the Git status of other people.
- TM-22: Only a worker seat writes inside a project, in its own worktree.
- TM-23: The client of OpenRig stops after five seconds while the daemon completes the start, so a blind second request can make a second seat.
- TM-24: The removal of one seat by OpenRig leaves its blocks in files that the worktree tracks.
- TM-25: Pi has no hooks, so without the guard a seat can push to a protected branch, rewrite history or restart a service.
- TM-26: Each request on a key is paid for, and a run that does not converge ends early so that the retry takes the task on a stronger model.

**TM-14.** The launcher MUST NOT start a new seat in a checkout of tier 3 or higher.
<!-- id: SRS-TM-14 | sdd: SDD-8.9 -->

- Behavior: A repository that is not registered counts as tier 3. The rule holds for a control seat and for a worker seat. A plan in such a checkout is permitted.
- On failure: The command exits with status 2 and says that OpenRig writes managed context into the folder.
- Verified by: Tests that a start and a worker seat in an unregistered checkout are refused and that a plan runs.
- Limits: A folder that is no Git checkout is not refused by this rule.

**TM-20.** When a seat starts on a named account, the launcher MUST record the account of that seat for the usage report.
<!-- id: SRS-TM-20 | sdd: SDD-8.9 -->

- Behavior: The record is one entry for each seat session. A Pi worker seat is recorded on the OpenRouter key.
- Observable: The usage command adds a newer quota reading of a Claude seat to the reading of that account (AC-61).
- On failure: When the record cannot be written, the launcher prints one line and the seat stays.
- Verified by: Tests that add a worker seat with an account and a Pi worker seat and read the record.
- Limits: The usage command adds no reading of a seat on a different client.

**TM-22.** When the owner adds a worker seat, the launcher MUST put one seat for that worktree in the workers pod of the running rig.
<!-- id: SRS-TM-22 | sdd: SDD-8.9 -->

- Actor: The owner or the loop, with `ol-workspace add-worker`.
- Behavior: The seat works in the worktree and takes its name from the task number of the worktree. One worktree has one seat. A worktree on a branch gives the task number in its folder name, and a slot of the loop gives it in its task mark.
- Observable: The command prints the seat, the branch or the slot, the account and the command that attaches the terminal of the seat.
- On failure: A folder that is not a linked worktree on a branch or a slot with a task, a rig that is not one running rig and a second seat for the worktree each stop the command with status 2.
- Verified by: Tests that add a seat from a worktree and from a slot, add it a second time, and try the checkout itself, a free slot, a detached worktree outside the slots and a stopped rig.
- Limits: The launcher accepts a detached worktree only when it is a slot of the repository that holds a task mark of the loop.

**TM-23.** If the rig does not show a new worker seat in the wait time, then the launcher MUST NOT repeat the add request.
<!-- id: SRS-TM-23 | sdd: SDD-8.9 -->

- Behavior: The launcher reads the result of an add request from the rig and not from the exit status of the request.
- On failure: The command exits with status 1 and tells the owner to examine the rig before a new try.
- Verified by: A test where the request fails but the seat shows, and a test where the seat does not show and one request is recorded.

**TM-24.** When the owner removes a worker seat, the launcher MUST remove each managed block of OpenRig from the guidance files of the worktree.
<!-- id: SRS-TM-24 | sdd: SDD-8.9 -->

- Actor: The owner or the loop, with the remove-worker action of the launcher.
- Behavior: The launcher removes the seat from the rig where the seat exists. A guidance file that holds only managed blocks is deleted.
- Observable: The command prints the files that it restored, and the Git status of the tracked files of the worktree is empty.
- Verified by: A test that adds a seat, writes managed blocks into two guidance files, removes the seat and reads the files and the status.

**TM-25.** Each Pi seat and each Pi worker of a team MUST start with the platform guard and the advice tool loaded.
<!-- id: SRS-TM-25 | sdd: SDD-8.3, SDD-8.9 -->

- Behavior: The platform writes the two extensions into the settings of the agent folder of the seat before the seat starts, and keeps each other setting. A headless worker also loads its limits. Where the environment of the launcher names a Pi model list, each seat and worker gets a copy.
- Verified by: Tests that read the extension list of a Pi worker seat and of a headless Pi worker of the loop, and the offline check of the extensions.
- Limits: A Pi worker seat takes no account: it runs on the key that the daemon of its rig holds.

**TM-26.** If a Pi worker reaches one of its limits, then the worker MUST stop with a blocked note in its worktree.
<!-- id: SRS-TM-26 | sdd: SDD-8.3 -->

- Behavior: The limits are the cost in dollars, the turns, the turn by which the worktree shows a first change, and the billed tokens. The token limit applies only while the provider reports no cost.
- Observable: The note gives the limit and the value. The worker runs no more tool calls and Pi ends.
- Verified by: The offline check of the extensions, with a cost over the cap, no change by the first-change turn and a turn cap.
- Limits: The defaults are 2 dollars, 60 turns, a first change by turn 20 and 20,000,000 tokens. The loop can set other values.

**TM-27.** The loop MUST count as a running worker only a live supervisor process of the same repository.
<!-- id: SRS-TM-27 | sdd: SDD-8.11 -->

- Behavior: A process record alone is no proof. The process is alive, is the supervisor of that task, and runs in a checkout of the repository. A worker with an exit record is not counted.
- Observable: `raspy-implement status` lists each counted worker with its task and its process number, and the worker cap uses the count.
- Verified by: Tests with a live supervisor, a completed one, a process of a different program, a stale record, a different repository and a different checkout.
- Limits: A live supervisor that has no identity receipt is counted.

**TM-28.** If the identity receipt of a live supervisor differs from its process, then the loop MUST NOT dispatch a worker.
<!-- id: SRS-TM-28 | sdd: SDD-8.11 -->

- Behavior: The supervisor writes the receipt before the work starts.
- On failure: The status, the dispatch verbs and the resume verb of the loop exit with a failure and say that the identity changed. No dispatch lock stays.
- Verified by: A test that changes the receipt of a live supervisor and runs each of the four verbs.

**TM-29.** The supervisor MUST mark each worker process as a loop worker in the environment of that process.
<!-- id: SRS-TM-29 | sdd: SDD-8.11 -->

- Behavior: The session length limit of the platform reads the mark and applies to the worker.
- Verified by: A test that starts a command through the supervisor and reads the environment of that command.

## PJ. Project record
<!-- section: SRS-PJ | sys: SYS-PL-10 -->

A repository does not depend on the platform, and the platform needs no file inside a repository. Each part of the platform is optional for a project. The owner approved this area on 2026-11-17.

**PJ-01.** The platform MUST keep each setting of a project in one project record outside each repository.
<!-- id: SRS-PJ-01 | sdd: SDD-3.9 -->

- Behavior: the record holds the Git settings (tier, mode, base, forge, kept branches, slots), the work settings (tracker, task form, decisions, incoming), the check command with its environment, the specification settings and the place of the page. A project is one repository or a group of repositories.
- Behavior: the registry file and the check environment files stay, because the hooks, the loop and the menu read them. A command makes them from the records. A person changes the record and not the file. The layout of the specification in the record gives the layout field of the registry.
- Observable: the command shows each file that differs from the records, and it can exit with a failure for that.
- Verified by: a test that makes the registry from the records and reads the same settings as before; a test that runs the check command of a record.

**PJ-06.** The platform MUST hide each file that it writes in a checkout with no change of a tracked file.
<!-- id: SRS-PJ-06 | sdd: SDD-8.9 -->

- Behavior: the means are the local exclude file of the repository, for each worktree of the platform, and an own ignore file inside a folder of the platform, for a page folder in a working tree (ST-11). The default page folder is inside the Git folder and needs neither.
- Verified by: a test that shows a clean status after a compile.

**PJ-10.** Where a record names a side folder, the platform MUST read and write the specification of the project in that folder only.
<!-- id: SRS-PJ-10 | sdd: SDD-3.10 -->

- Behavior: this is for a repository that is not ours, a ghost project. The SDD and the TDD are in the side folder, which is the rig folder of the project. The code paths and the test paths of the SDD items are in the checkout. The repository gets no file of the specification.
- Behavior: a command works on the side folder when it runs in the checkout or in the side folder. The control of the specification holds in the side folder. The side folder is the top folder of its own Git repository.
- Behavior: with the tracker `side`, the task files of the project are in the side folder also. The loop and the forge read them there, a fold marks a task done there with one commit of that folder, and the repository gets no task file. The landing of such a project is local: this version opens no pull request for it.
- On failure: a side folder that does not exist, or that is a folder below the top of a repository, stops the command with one line.
- Verified by: a test that compiles a tree from a side folder and a checkout, a test that writes through a command in the checkout, a test of the control in the side folder, and a test that folds a task of the side folder.

**PJ-15.** The adoption skill MUST take each setting of a project from the examination of the record command.
<!-- id: SRS-PJ-15 | sdd: SDD-3.17 -->

- Actor: an agent in a session, on the word of the owner, for a repository that no record holds or that a wrong record holds.
- Behavior: the skill runs the examination first (the item PJ-11 of the plugin rules), and it finds by hand no setting that the examination gives. For an open setting it adds each candidate that a document of the repository states, with the file and the line.
- Behavior: the settings are the record and the registry line, the settings of the specification and, where the owner asks for a team on the project, the rig profile from the proposal of the forge (LP-30).
- Verified by: a read of the skill; the proof of the skill on one repository that the platform did not know.

**PJ-16.** While a different session works in the project, the adoption skill MUST change no tracked file and no record of it.
<!-- id: SRS-PJ-16 | sdd: SDD-3.17 -->

- Behavior: the examination names each worktree where a live agent process works. The skill then gives its page with the proposal and stops.
- Behavior: the record waits also, because a new record changes the tier and the parts that the hooks and the guard apply to the live session.
- Limits: the owner can still write the record with the record command in a terminal.
- Verified by: a read of the skill; the examination test with a live process.

**PJ-17.** The adoption skill MUST write the record, the specification and the instruction file as three steps, each after the owner accepts its proposal.
<!-- id: SRS-PJ-17 | sdd: SDD-3.17 -->

- Behavior: the first step writes or corrects the record through the record command, with the reason of each value, and then runs the sync. It changes no tracked file of the repository (PJ-05).
- Behavior: the second step and the third step change tracked files. They run on the goal branch that the tier of the record gives, and the owner lands that branch.
- Behavior: a repository is not ours where its tier is 4 or where the owner says so. For such a repository the specification goes to the side folder (PJ-10), the instruction file is not written, and the repository gets no file.
- Behavior: the owner can stop after each step. A later run starts with the examination and continues with the first step that is not done.
- Verified by: a read of the skill; the proof of the skill on one repository.

**PJ-18.** The adoption skill MUST write each requirement of the first specification from a behavior that the code or a document of the project shows.
<!-- id: SRS-PJ-18 | sdd: SDD-3.17 -->

- Behavior: the skill makes the documents, each system requirement, each section and each item with the write commands of the specification (the items SW-02, SW-16 and SW-17 of the plugin spec). Each SDD item names code paths and test paths that exist.
- Behavior: the skill proposes the specification one section at a time, and for each item it shows the code and the tests that show the behavior. The owner accepts, changes or removes each item of a section before the skill writes the section.
- Behavior: a behavior that a document states and the code does not show is a question for the owner, not a requirement. Where the code and a document disagree, the skill asks which one is correct and writes no requirement before the answer. A plan or a wish in a document is a source for the intake skill, not for this specification.
- Behavior: a behavior with no test keeps the status that the compiler gives it. The skill writes no gap and no task for it.
- Observable: the check of the tree reports no fault, and the page of the tree lists each code file that no SDD item names.
- Verified by: the check of the tree in the proof of the skill; a read of the skill.

**PJ-19.** The adoption skill MUST write one instruction file for agents with the commands, the boundaries and the facts that no other file states.
<!-- id: SRS-PJ-19 | sdd: SDD-3.17 -->

- Behavior: the commands are the install, the run, the tests and the check. The boundaries are the folders that an agent does not change, the commands that cost money or call a service, and the data that Git ignores and the code needs. The facts are the answers of the owner in the adoption that no file of the repository states.
- Behavior: the file is the one that each client reads, and the file of a client that reads a different name only imports it. Where the repository has an instruction file, the skill keeps its text and proposes each change as a difference.
- Behavior: the file copies no setting of the record. It names the command that prints the brief of the project (PJ-07).
- Verified by: a read of the skill; the instruction file in the proof of the skill.

**PJ-20.** When an adoption stops, the adoption skill MUST give the owner one page with each setting, each reason and each open question.
<!-- id: SRS-PJ-20 | sdd: SDD-3.17 -->

- Behavior: the page is one file with no styles outside the repository. One table has a row for each setting: the value, the source, the reason and the answer of the owner. After the first step the reasons on the page are the reasons of the record. One list has the open questions. The page gives the state of each of the three steps.
- Behavior: a value that the skill did not find is a question on the page. The skill writes no guess into the record, the specification or the instruction file.
- Verified by: a read of the skill; the page of the proof of the skill.
