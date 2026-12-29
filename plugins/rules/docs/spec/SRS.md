# Software Requirements Specification

What the rules of each agent session must do, stated as requirements a reader can verify.

## Document control

| Field               | Value |
| ------------------- | ----- |
| Product             | rules, a plugin of raspy |
| Scope               | The source control tiers, the guards and the checks of an agent session, the project record, the Git hooks, the installer of a home and the classifier for closed questions. The chapter SY holds the system requirements. Each other section holds the requirements of one area and names one system requirement as its owner. |
| Authority           | This document decides what the plugin does in its areas. Where code and this document disagree, one is wrong; say which. |
| Companion documents | [SDD.md](SDD.md) states how each requirement is met; `sdd: none` marks an item with no SDD item. |
| Change control      | A change edits the exact lines. Git records the change. |

## Normative language

- "must" states a requirement.
- "must not" states a prohibition.

## Conventions

- Each requirement is one sentence on a `**XX-nn.**` line.
- A trace comment follows it: `<!-- id: SRS-XX-nn | sdd: SDD-x.y or none -->`.
- The items keep the identifiers and the text that they had before the rules became a plugin. A number that is absent is an item of a different part. A text can name a part that is not in this plugin: the item describes the whole platform, and this plugin holds the part that its SDD items name.
- In an item, "the platform" is the plugins of raspy together with the machine that installs them.

## SY. System requirements

The plugin keeps the work of each agent session bounded and open to review. Each requirement of this chapter says one thing that the plugin is for. Each section below names one of them as its owner.

**PL-01.** The platform MUST keep Git as the one record of the work of each project.
<!-- id: SYS-PL-01 -->

**PL-02.** The platform MUST give each agent one bounded place of work: one task, one worktree and one check.
<!-- id: SYS-PL-02 -->

**PL-04.** The platform MUST refuse an agent command that changes a protected ref or the work of a different session.
<!-- id: SYS-PL-04 -->

**PL-05.** The platform MUST start each agent session with one account that the owner permits.
<!-- id: SYS-PL-05 -->

**PL-06.** The platform MUST make each session of each client findable through one index and one title format.
<!-- id: SYS-PL-06 -->

**PL-08.** The platform MUST let the owner run a team of agents on one goal of one project.
<!-- id: SYS-PL-08 -->

**PL-09.** The platform MUST show the design, the code and the tests that prove each requirement of a project.
<!-- id: SYS-PL-09 -->

**PL-10.** The platform MUST keep the settings of each project in one record outside its repository.
<!-- id: SYS-PL-10 -->

**PL-11.** The platform MUST give each agent the same working method in each client.
<!-- id: SYS-PL-11 -->

**PL-12.** The platform MUST run each command from one release that the owner activated.
<!-- id: SYS-PL-12 -->

**PL-14.** The platform MUST build the server from a fresh install with one command.
<!-- id: SYS-PL-14 -->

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
- SC-91: The catalog adds no task database and no second source: its projects are the repositories that the loop uses.
- SC-94: The project of a session is not guessed from an old folder name.
- SC-95: The bridge runs no shell text and no free argument, and no bridge command merges, folds, pushes or cleans.
- SC-96: The projection gives the team tool a view of the projects; it puts no file of the team tool into a company repository, and the receipt is no permission to remove data of the user.
- SC-97: The start writes managed context into the folder, and a company checkout never gets such a file.
- SC-01: The tier sets the refs, the checkouts, the landing and the forge use for each agent and each interface; an inventory found six kinds of repository on one machine.
- SC-29: Tier 3 is the safe default for the push rules and the forge rules.
- SC-02: The tier sets the refs, the checkouts, the landing and the forge use, so an agent that does not know the tier can make a wrong ref or a wrong push.
- SC-03: An inventory found that one goal with N tasks made up to 3 + N branch refs; few refs make agent work faster.
- SC-30: Tier 1 is a solo trunk: the work is on `main`, with no ref.
- SC-04: A slot has no branch, so a task makes no ref; the fold takes the commits by their commit ID.
- SC-31: Before the tiers, one goal with N tasks made N + 2 new worktrees; few checkouts make agent work faster.
- SC-05: Few checkouts make agent work faster, and a reader does not change a file.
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

**SC-05.** A reader MUST NOT get a checkout.
<!-- id: SRS-SC-05 | sdd: SDD-4.25, SDD-8.6 | gap: #11 -->

- Behavior: A reader is a reviewer, an overseer, a control seat or a planner. A reader reads the home repository with `git show`, `git diff` and `git grep`.
- Observable: The start of a team makes no worktree for a reader seat.
- Verified by: A launcher test that starts the control team in a folder outside the repository and is refused inside a repository.

**SC-10.** The distill skill MUST write its candidates to an incoming file that no repository tracks.
<!-- id: SRS-SC-10 | sdd: SDD-6.9 -->

- Behavior: The skill adds each batch of candidates to one HTML file for each repository. Where the file is in the project folder, the skill makes sure that Git ignores it and stops when Git tracks it.
- Observable: `raspy-implement tier` prints the place of the file.
- Verified by: The test of the tier record for the place of the file; the text of the distill skill for the write.

**SC-19.** Where a repository has `decisions=none` or `decisions=frozen`, an agent or a terminal MUST NOT change a decision record.
<!-- id: SRS-SC-19 | sdd: SDD-5.14, SDD-6.8 -->

- Behavior: A change of a decision record is each addition, edit or rename of a file in the decisions folder of the repository. With `decisions=frozen`, a deletion is a change also. With `decisions=none`, a deletion is allowed: the owner can remove the old records.
- Behavior: The commit hook of the platform refuses such a commit for each local interface. The fold refuses a task that holds such a change, a spec task also.
- Observable: The refusal names each path and the value of the setting.
- Verified by: The commit hook tests of the two values, with the deletion of a record for each value, and the loop tests of the two values.
- Limits: Where the Git rules are off for the project, the commit hook does not apply this rule. A repository with `decisions=open` keeps its decision records.

**SC-28.** Where a repository has `decisions=none` or `decisions=frozen`, an agent or a terminal MUST NOT add an amendment log.
<!-- id: SRS-SC-28 | sdd: SDD-6.8 -->

- Behavior: An amendment log is a file that lists the changes of the specification.
- Behavior: The commit hook and the fold refuse a new log in each folder of the repository. A log that exists stays open to a change.
- Verified by: The commit hook tests of a new log with each value and of a log that exists, and the loop tests of the two values.

**SC-29.** If a Git repository has no registry line, then the platform MUST apply the push rules and the forge rules of tier 3.
<!-- id: SRS-SC-29 | sdd: SDD-4.1 -->

- Behavior: The tier record of such a path has tier 3, no forge, file tasks and 2 slots, and it says that the path is not registered.
- Verified by: A hook test and a guard test with an empty registry, and a launcher test with a new repository.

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
<!-- id: SRS-SC-37 | sdd: SDD-4.1, SDD-4.21 -->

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

**SC-43.** Where a registry line states no forge, the platform MUST derive the forge from the mode and the remote.
<!-- id: SRS-SC-43 | sdd: SDD-4.1 -->

- Behavior: The forge is the kind of the remote host: `github`, `bare` or `none`. The modes `owner` and `bot` give `github`; the mode `local` gives `bare` where the checkout has the remote `origin`, else `none`.
- Observable: `raspy-implement tier` prints the forge.
- Verified by: A test that reads the forge of a line of each mode, with a remote and with no remote. No test does this today.

**SC-91.** The catalog MUST list each repository of the registry as one project with a stable identifier.
<!-- id: SRS-SC-91 | sdd: SDD-4.21 -->

- Behavior: A project has the identifier, the repository name, the checkout, a display group, the mode and a mark that the loop can run for it. The identifier comes from the repository name and is the same in each run.
- Observable: `ai-work projects` prints the catalog as JSON.
- On failure: Two lines for one repository stop the catalog with one line of text. A checkout that is gone is listed as not available, with a caution.
- Verified by: Catalog tests with a local repository, with two lines for one repository and with a long name.
- Limits: The group is for display only and gives no permission.

**SC-92.** Where the user names a development root, the catalog MUST also list each Git repository at most one folder below the root.
<!-- id: SRS-SC-92 | sdd: SDD-4.21 -->

- Behavior: Such a project is shown, and the loop cannot run for it until the registry has a line for it. The catalog does not look inside a worktree folder or a deeper folder.
- Verified by: A catalog test with a repository below the root, one in a group folder and one in a worktree folder.

**SC-93.** If the checkout of a registry line is gone, then the catalog MUST look for the moved checkout below the development root.
<!-- id: SRS-SC-93 | sdd: SDD-4.21 -->

- Behavior: The catalog takes the one repository whose folder name is the old folder name or the repository name. More than one match is no match.
- Observable: The catalog gives the new folder and a caution that the checkout moved.
- Verified by: A catalog test that moves a checkout into a group folder.

**SC-97.** If a checkout is tier 3, tier 4 or not registered, then the seat launcher MUST refuse to start a new seat in it.
<!-- id: SRS-SC-97 | sdd: SDD-4.25 -->

- Behavior: The start of a seat writes managed context of the team tool into the folder of the seat. A plan of a seat writes nothing and is permitted.
- On failure: The launcher exits with code 2 and starts no seat.
- Verified by: A launcher test that starts and plans a seat in a repository with no registry line.
- Limits: A team folder with its own team file is no product checkout, and the rule does not apply to it.

## GD. Guards and checks
<!-- section: SRS-GD | sys: SYS-PL-04 -->

This part of the platform refuses a command or a Git operation that changes a protected ref or the work of a different session, and it runs the full check of a tree one time for one state of that tree. The agents in Claude Code, Codex and Pi meet the command guard before each shell command, and each person and each tool that runs Git on the machine meets the Git hooks. The harness guards reach Claude Code fully, Codex and Pi in part and Zed not at all, so the Git hooks carry the push rules and the commit rules to each local interface. The stop check keeps a session from a stop on a tree whose check fails, and the pass record keeps the cost to one run. The format hook and the notify hook are two small helpers of a Claude Code session: one formats a file after an edit, and one calls the owner when a session waits or fails.

The reasons:

- GD-08: Pi has no hooks of its own, and a guard that fails open is no guard.
- GD-09: A read-only search for a refused phrase is no refused command.
- GD-10: Nothing that was pushed for review is written again.
- GD-11: A branch of a desktop session is work in progress and is never pushed.
- GD-13: No tool or model attribution reaches the record of a professional repository.
- GD-14: Only the land verb sets the variable, so that an agent cannot pass the push rule of the Git hooks.
- GD-15: An agent commits small and often and does not amend or rebase; the fold and the land join the commits.
- GD-16: The hooks path carries the Git hooks of the platform.
- GD-17: A checkout or a merge in a shared worktree makes the check of a different session there fail.
- GD-18: A memory folder takes memory from the machine and the system sweeps it, so a checkout there can stop other programs and lose work that is not committed.
- GD-19: Engineering scripts belong in the worktree of the project.
- GD-20: A deploy and a restart are the owner's, in a terminal.
- GD-21: An agent does read-only diagnostics on a remote host; a change there is the owner's.
- GD-39: A delete of a home folder or of a system folder has no undo, and one wrong folder or one empty variable causes it.
- GD-40: A secret that enters the history stays readable there after a revert.
- GD-41: A secret file is not in the history, so a write to it destroys the only copy.
- GD-44: The owner approves an owner act in the window of the client, so the act needs no terminal.
- GD-45: A question that the client cannot show, or that does not show the whole command, proves no approval.
- GD-46: A record that an agent writes is no approval of the owner.
- GD-23: The rules are the second layer for Codex, which cannot state a rule for one repository; the hook entry covers the forms that a prefix cannot match.
- GD-24: No tool or model attribution reaches the record of a professional repository.
- GD-25: Tier 2 lands only through the owner, and the Git hooks cover each local push.
- GD-26: A global hooks path does not turn the hooks of a repository off.
- GD-27: A tree that passed before costs nothing.
- GD-28: One dirty worktree of a second session would make the stop check of each session in the checkout fail.
- GD-31: Two checks in one tree share the build output and the log, and they collide.
- GD-32: The time limit of the stop hook sends the signal; a lock that stays behind would refuse each later run.
- GD-33: A tree that passed before costs nothing, and a session does not stop on changes that no check saw.
- GD-34: The agent reports the failure and does not stop on a tree whose check fails.
- GD-35: Without this rule a check that fails would block each stop of the session.
- GD-36: One orchestrator and its workers share the tree, and the orchestrator runs the full check one time for each batch.
- SC-11: The harness guards reach Claude Code fully, Codex and Pi in part and Zed not at all, so Git hooks carry the rules to each local interface.
- GD-01: Nothing that was pushed for review is written again.
- GD-02: A branch of a desktop session is work in progress and is never pushed.
- GD-03: No tool or model attribution reaches the record of a professional repository.
- SC-12: The owner merges into a protected ref; an agent does not.
- GD-04: At tiers 2 to 4 a protected ref changes only through the land of the owner or a pull request.
- GD-05: The owner reviews, marks ready and merges.
- GD-06: A branch that a different worktree holds is the work of a different session.
- GD-07: A different worktree and its untracked files are the work of a different session.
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

**GD-03.** Where a repository has tier 3, the Git hooks MUST refuse a commit whose message holds a tool attribution.
<!-- id: SRS-GD-03 | sdd: SDD-5.13 -->

- Behavior: A tool attribution is a co-author line that names an AI vendor, an AI tool or a no-reply address, or a line with the words generated with. A co-author line of a person passes.
- Observable: Git makes no commit and prints two lines that start with `raspy commit-msg:`.
- Verified by: The commit message tests with six attribution lines at tier 3, with a human co-author, at the other tiers and in an unregistered repository.
- Limits: An unregistered repository gets the rule of tier 3. At tiers 1, 2 and 4 the message passes.

**SC-12.** If an agent command merges into a protected ref, then the command guard MUST refuse the command.
<!-- id: SRS-SC-12 | sdd: SDD-5.4 -->

- Actor: An agent in Claude Code, in Codex or in a Pi seat.
- Behavior: The rule applies while main, master or develop is the current branch of the repository that the command names. A change of branch earlier in the same command line counts.
- Verified by: The guard tests of a merge on a protected branch, through a folder option, after a change of branch, and of the fast-forward at tier 1 and tier 2.
- Limits: At tier 1 a merge that permits only a fast-forward passes for main and master. The options that end a merge in progress pass.

**GD-04.** If an agent command pushes to a protected ref, then the command guard MUST refuse the command.
<!-- id: SRS-GD-04 | sdd: SDD-5.3 -->

- Actor: An agent in Claude Code, in Codex or in a Pi seat.
- Behavior: Each spelling counts: a branch name, a refspec with a protected target, a full ref name, a delete, and the word `HEAD` while a protected branch is current.
- Verified by: The guard tests of twelve spellings at tiers 2 to 4, of the word `HEAD` on two branches, and of tier 1.
- Limits: At tier 1 a push of main or master with no force passes, and develop stays refused.

**GD-05.** If an agent command does an owner action on a pull request, then the command guard MUST refuse the command.
<!-- id: SRS-GD-05 | sdd: SDD-5.4 -->

- Actor: An agent in Claude Code, in Codex or in a Pi seat.
- Behavior: The owner actions are merge, mark ready and approve. They count as `gh pr merge`, `gh pr ready` and `gh pr review --approve`, and as a `gh api` call that merges.
- Verified by: The guard test of eight merge forms and four permitted forge commands.
- Limits: A read of a pull request and the creation of a draft pull request pass.

**GD-06.** If an agent command force-deletes a branch that a different worktree has checked out, then the command guard MUST refuse the command.
<!-- id: SRS-GD-06 | sdd: SDD-5.5 -->

- Actor: An agent in Claude Code, in Codex or in a Pi seat.
- Behavior: The reason names the worktree that holds the branch.
- Verified by: The guard test of five delete forms and four permitted forms.
- Limits: A branch that no worktree holds, the branch of the own worktree and a delete with no force pass.

**GD-07.** If an agent command removes or cleans a worktree that is not the worktree of its session, then the command guard MUST refuse the command.
<!-- id: SRS-GD-07 | sdd: SDD-5.5 -->

- Actor: An agent in Claude Code, in Codex or in a Pi seat.
- Behavior: The worktree of a session is the worktree of the folder where the session works. A clean counts when its folder or one of its path arguments is in a different worktree.
- Verified by: The guard test of seven remove and clean forms and five permitted forms.
- Limits: A clean of the own worktree, a dry run of a clean and the addition of a worktree pass.

**GD-08.** The command guard MUST examine each shell command of an agent before the command runs.
<!-- id: SRS-GD-08 | sdd: SDD-5.1, SDD-5.2, SDD-5.10, SDD-5.11 -->

- Actor: An agent in Claude Code, in Codex or in a Pi seat.
- Behavior: The harness gives the guard the command and the folder of the session. The guard applies the tier and the current branch of the repository that the command names, through a folder option or a change of folder.
- Observable: A refused command does not run, and the agent gets one line that starts with `raspy guard:` and gives the reason. A permitted command runs with no change.
- On failure: Where the guard cannot read its Git rules, it refuses the command. Where the guard cannot run in a Pi seat, the seat refuses the command.
- Verified by: The guard rule tests run the guard on real repositories with a main checkout and two linked worktrees. The check of the Pi seat extensions proves six refusals, four permitted commands and the refusal when the guard is absent. The offline check of the Pi guard proves a refusal with the reason of the guard, a permitted command and the refusal when the guard cannot run.
- Limits: The command guard reads shell commands only. The file guard of GD-41 reads the edit tools of Claude Code. Codex runs the guard only after the owner approves the hook entry in the hook review of Codex.

**GD-09.** The command guard MUST apply a Git rule or a forge rule only to a command word of the command line.
<!-- id: SRS-GD-09 | sdd: SDD-5.2 -->

- Behavior: A command word is the first word of a simple command, also inside a shell wrapper, an evaluated string or a command substitution. Quoted text, a comment, a search pattern and the body of a here-document are no command words.
- Observable: A search for the text of a refused command passes. The same refused command inside `bash -c`, `eval`, `sudo` or a substitution is refused.
- Verified by: The guard tests of seven read commands that quote a refused command, and of eight wrapped forms of a refused command.
- Limits: The text rules for services, remote hosts, the Desktop folder and the checkout folders do not read quotes: quoted text after a command separator can match them.

**GD-10.** If an agent command forces a push, then the command guard MUST refuse the command at each tier.
<!-- id: SRS-GD-10 | sdd: SDD-5.3 -->

- Actor: An agent in Claude Code, in Codex or in a Pi seat.
- Behavior: Each force option of the push command counts, and so does a refspec that starts with a plus sign.
- Verified by: The guard test of four force forms at tiers 1 to 4.

**GD-11.** If an agent command pushes a branch whose name starts with wip/, then the command guard MUST refuse the command at each tier.
<!-- id: SRS-GD-11 | sdd: SDD-5.3 -->

- Actor: An agent in Claude Code, in Codex or in a Pi seat.
- Behavior: The target of each refspec counts. The reason tells the agent to rename the branch to a type and a short description first.
- Verified by: The guard test of three wip forms at tiers 1 to 4.

**GD-12.** If an agent command pushes with no branch name, then the command guard MUST refuse the command.
<!-- id: SRS-GD-12 | sdd: SDD-5.3 -->

- Actor: An agent in Claude Code, in Codex or in a Pi seat.
- Behavior: A push with no refspec is refused. A push of all branches and a mirror push are refused at each tier.
- Observable: The reason tells the agent to name the branch.
- Verified by: The guard tests of a push with no refspec at tier 2 and at tier 1, and of the all and mirror options at tier 1.
- Limits: At tier 1 a push with no refspec passes.

**GD-13.** Where a repository has tier 3, the command guard MUST refuse a command that adds a tool attribution to the repository or its forge.
<!-- id: SRS-GD-13 | sdd: SDD-5.3, SDD-5.8 -->

- Actor: An agent in Claude Code, in Codex or in a Pi seat.
- Behavior: A tool attribution is a pushed branch whose name starts with a tool name, or a co-author line or a generated-with line in the text of a command. The commands are a commit, and a forge command that creates, edits or comments on a pull request or an issue.
- Verified by: The guard tests of three tool-named branches at each tier and of a commit command with an attribution. No test proves the rule for a forge command.
- Limits: An unregistered repository gets the rule of tier 3. At tiers 1, 2 and 4 such a command passes.

**GD-14.** If an agent command sets the land variable, then the command guard MUST refuse the command.
<!-- id: SRS-GD-14 | sdd: SDD-5.2 -->

- Actor: An agent in Claude Code, in Codex or in a Pi seat.
- Behavior: The land variable is `RASPY_LOOP_LAND`. An assignment before a command, an export, and an assignment inside a wrapper or an evaluated string count.
- Verified by: The guard test of four forms that set the variable and two read commands, at tier 1 and tier 2.
- Limits: The name of the variable as the text of a read command passes.

**GD-15.** If an agent command rewrites history, then the command guard MUST refuse the command.
<!-- id: SRS-GD-15 | sdd: SDD-5.6 -->

- Actor: An agent in Claude Code, in Codex or in a Pi seat.
- Behavior: A history rewrite is a rebase, a hard reset, an amend of a commit and a filter of a branch.
- Verified by: The guard tests of the four forms.

**GD-16.** If an agent command turns the Git hooks off, then the command guard MUST refuse the command.
<!-- id: SRS-GD-16 | sdd: SDD-5.6 -->

- Actor: An agent in Claude Code, in Codex or in a Pi seat.
- Behavior: The option that skips the hooks of a commit or a push counts, in its long and its short form. A change of the hooks path of Git counts, as a config command or as a one-command option.
- Verified by: The guard test of six forms and three permitted forms, and the test of the Git rules that are off.
- Limits: A read of the hooks path and the option as the text of a commit message pass. The rule for the hooks path stays where the record of a project turns the Git rules off.

**GD-17.** While a second live agent works in a worktree, the command guard MUST refuse a command that moves HEAD or the index there.
<!-- id: SRS-GD-17 | sdd: SDD-5.7 -->

- Actor: An agent in Claude Code, in Codex or in a Pi seat.
- Behavior: The commands are checkout, switch, merge, reset, pull, cherry-pick and revert, and the pop and the apply of a stash. A read, a commit and an option that aborts an operation pass.
- Observable: The reason names the second agent, its process and its folder. It tells the agent to commit where it is and to read a different ref with `git show`.
- Verified by: The guard tests with a live process named as an agent: ten refused commands, eight permitted commands, a nested worktree, and the agent that runs the guard.
- Limits: A second live agent is a Claude Code or Codex process whose working folder is in the worktree; the guard does not see a Pi process. A worktree inside the worktree is a different worktree, and the agent that runs the guard does not count.

**GD-18.** If an agent command makes a checkout in a refused folder, then the command guard MUST refuse the command.
<!-- id: SRS-GD-18 | sdd: SDD-5.8 -->

- Actor: An agent in Claude Code, in Codex or in a Pi seat.
- Behavior: A worktree and a clone are refused in the memory folders of the machine: /tmp, /dev/shm and /run/user. A worktree is also refused in the retired folder dev/wt of a home.
- Observable: The reason names the right place: the worktrees folder inside the repository.
- Verified by: The guard tests of five forms in a memory folder and three forms in the retired folder, with the permitted forms of each.

**GD-19.** If an agent command uses the Desktop folder as a place for scripts, then the command guard MUST refuse the command.
<!-- id: SRS-GD-19 | sdd: SDD-5.8 -->

- Actor: An agent in Claude Code, in Codex or in a Pi seat.
- Behavior: A command that writes, copies, moves or changes the mode of a file in the Desktop folder of the home counts. An interpreter that runs a script from that folder also counts.
- Verified by: The guard test of five forms and of a listing of the folder.
- Limits: A read of the folder passes.

**GD-20.** If an agent command changes the run state of a container or a system service, then the command guard MUST refuse the command.
<!-- id: SRS-GD-20 | sdd: SDD-5.8 -->

- Actor: An agent in Claude Code, in Codex or in a Pi seat.
- Behavior: The rule covers the compose commands and the container commands that start, stop, restart or remove a container. It also covers the service manager commands that start, stop, restart, reload, enable or disable a unit.
- Verified by: The guard tests of two compose commands, and the check of the Pi seat extensions for a service restart.
- Limits: The owner can lift this rule for one session with the variable `RASPY_ALLOW_MUTATIONS`; the push rules and the merge rules stay. No test proves the variable.

**GD-21.** If an agent command changes a remote host through a remote shell, then the command guard MUST refuse the command.
<!-- id: SRS-GD-21 | sdd: SDD-5.8 -->

- Actor: An agent in Claude Code, in Codex or in a Pi seat.
- Behavior: A remote shell as root always counts. For a different user, a remote command counts when it holds a word of restart, deploy, shutdown or removal, or the name of a container tool or a service tool.
- Verified by: The guard tests of a remote shell as root. No test proves the rule for a different user.
- Limits: A read-only remote command passes. The owner can lift this rule for one session with the variable `RASPY_ALLOW_MUTATIONS`.

**GD-39.** If an agent command deletes a home folder or a system folder, then the command guard MUST refuse the command.
<!-- id: SRS-GD-39 | sdd: SDD-5.21 -->

- Actor: An agent in Claude Code, in Codex or in a Pi seat.
- Behavior: The rule reads the targets of the `rm` command. A refused folder is the root folder, a system folder of the first level, the home folder of the user or the folder that holds the homes. A recursive delete of a refused folder counts. A delete of all the content of a refused folder through `*` counts with and without the recursive option. The guard resolves `~`, the home variable, `..` and a relative path from the folder of the command.
- Observable: The reason names the folder.
- Verified by: The file rule tests of the refused folders and of the folders below them, and the lines of the guard corpus for the delete rule.
- Limits: A folder below a refused folder passes. The guard does not see a delete through a different program, for example `find` with its delete option or a script. It does not see a target that a variable other than the home variable holds.

**GD-40.** If an agent command stages a file with a secret name, then the command guard MUST refuse the command.
<!-- id: SRS-GD-40 | sdd: SDD-5.21 -->

- Actor: An agent in Claude Code, in Codex or in a Pi seat.
- Behavior: The rule reads the paths of `git add` and of `git stage`. A secret name is the name of an environment file (`.env` and `.env.` with a suffix), of a private key of the remote shell, or of a key store (`*.pem`, `*.p12`, `*.pfx`). A template with the ending `.example`, `.sample`, `.template` or `.dist` has no secret name.
- Observable: The reason names the file and the pattern of the name.
- Verified by: The file rule tests of the secret names and of the templates, and the lines of the guard corpus for the staging rule.
- Limits: The rule sees only a path that the command names: `git add .`, `git add -A` and `git commit -a` pass. A public certificate with the ending `.pem` is refused also. The rule applies at each tier, and also where the record of the project turns the Git rules off.

**GD-41.** If an edit tool of an agent changes an existing file with a secret name, then the file guard MUST refuse the change.
<!-- id: SRS-GD-41 | sdd: SDD-5.22 -->

- Actor: A Claude Code session, before its Edit tool, its Write tool, its MultiEdit tool or its NotebookEdit tool.
- Behavior: The secret names are those of GD-40. A file that does not exist passes, so that an agent can make an environment file from its template.
- Observable: The tool call does not run, and the agent gets one line that starts with `raspy guard:` and names the file.
- On failure: With an input that it cannot read, the file guard permits the call.
- Verified by: The file rule tests run the guard with an existing file, a new file, a template and a public key, and they read the two hook settings files for the entry.
- Limits: The edit tools of Codex and of Pi have no file guard. A shell command that writes, moves or deletes such a file passes.

**GD-42.** The command guard MUST examine each shell command of an Antigravity agent before the command runs.
<!-- id: SRS-GD-42 | sdd: SDD-5.23 -->

- Actor: An agent in the app, the editor or the command of Antigravity.
- Behavior: `ai-guardrails install` keeps one named hook in the hook file of Antigravity, for the shell tool. The hook starts a wrapper, which gives the command and the folder to the command guard. Each other hook in the file stays.
- Observable: A refused command does not run, and the agent gets the line of the guard as the reason. For a permitted command the wrapper gives no decision, so the permission rules of Antigravity apply.
- On failure: Where the guard is absent or fails, the wrapper refuses the command. A hook file that is not valid JSON stays as it is, and the command prints one note.
- Verified by: Tests of the wrapper with a refused command, a permitted command, an absent guard and a guard that fails. Tests of the installer with a hook of the owner, a second run and a file that cannot be read.
- Limits: Antigravity ignores a hook that cannot start or that exceeds its time, and then runs the command. The Git hooks stay the second layer. The hook applies to the tool that runs a command, not to input into an open terminal. No test runs Antigravity itself.

**GD-43.** The equip command MUST add each listed command form to the deny list of the Antigravity command.
<!-- id: SRS-GD-43 | sdd: SDD-5.23 -->

- Actor: An agent in the command of Antigravity.
- Behavior: The list holds forms of a push to a protected ref, a force push, a hook skip and a pull request merge. `ai-guardrails install` adds each absent entry to the settings file of the command. Each other setting and each other entry stays.
- On failure: A settings file that is not valid JSON stays as it is, and the command prints one note.
- Verified by: Tests that read the file after an install, with a setting and an entry of the owner, after a second run and with a file that cannot be read.
- Limits: The list applies to the command only. The app keeps its rules in its own settings, and no file sets a deny list for the editor. An entry matches literal words from the start of a command, so a folder option and an unlisted form do not match. The list is the same in each repository, so the command cannot push main at tier 1.

**GD-44.** When an agent starts an owner act of the loop command in a Claude Code session that can ask, the command guard MUST make the client ask the owner and write one approval record.
<!-- id: SRS-GD-44 | sdd: SDD-5.24 -->

- Actor: An agent in Claude Code, through the Bash tool or the terminal tool of the desktop application.
- Behavior: The owner acts are the verbs `land` and `finish` of `raspy-implement`, and `close` with the option `--merge` or `--ready`. A session can ask when its permission mode is `default`, `acceptEdits` or `auto`.
- Behavior: The question names the act, the goal branch, the base, the number of commits and the tip commit. The record names the verb, the repository and the tip commit. It is good for one use and for 10 minutes.
- Observable: The guard prints one JSON line with the permission decision `ask` and exits with 0. The command of the act takes the record (SC-67 of the plugin implement).
- Verified by: The owner act tests run the guard in the three modes and for each owner verb, read the decision and the record, and test the record: one use, a match of the verb, the repository and the tip, and the end time.
- Limits: The land of a tier 1 repository and an act with no open goal get no question. The record is a file of the user, so the rule stops a mistake of an agent and not an agent that writes a record itself. No test starts a real client: that Claude Code shows the question in each mode, with an allow rule and on a phone, is not proved.

**GD-45.** If an agent starts an owner act where the client cannot ask the owner, or not as one plain command, then the command guard MUST refuse the command.
<!-- id: SRS-GD-45 | sdd: SDD-5.24 -->

- Behavior: The client cannot ask in the permission modes `bypassPermissions`, `dontAsk` and `plan`, with no permission mode in the hook input, with a tool that is not a shell tool of Claude Code, and with no project folder variable of Claude Code. Codex, Pi and Antigravity are such clients.
- Behavior: One plain command is the loop command with its verb and its arguments and nothing more. The guard refuses a pipe, a second command, an output redirect, a wrapper, a changed variable, a shell that runs the text, and a program that gives the command a pseudo terminal or runs a text as a program.
- Behavior: The guard also refuses an agent that sets the variable `RASPY_LOOP_APPROVED`.
- Observable: The command does not run, no record is written, and the agent gets one line that starts with `raspy guard:`.
- On failure: When the guard cannot read the state of the goal, it refuses the act.
- Verified by: The owner act tests of six cases that cannot ask and of eleven commands that are not plain.
- Limits: The rule reads command words. A program that this rule does not name can still give the command a pseudo terminal.

**GD-46.** If an agent command or an edit tool of an agent names the folder of the approval records, then the guard MUST refuse it.
<!-- id: SRS-GD-46 | sdd: SDD-5.24 -->

- Behavior: The folder is `approvals` in the state folder of the tools of the user. The command guard refuses a command whose text names it, and the file guard refuses an edit of a file in it.
- Verified by: The owner act test of one shell command and of one Write call.
- Limits: A command that builds the name of the folder from parts passes.

**GD-23.** The Codex rules MUST forbid each listed literal form of a command that the command guard refuses.
<!-- id: SRS-GD-23 | sdd: SDD-5.11 -->

- Actor: An agent in Codex.
- Behavior: The list holds forms of a push to a protected ref, a force push, a hook skip, a history rewrite, a pull request merge, a branch delete, a worktree removal, a clean, a service change and a root shell. The rules also permit a short list of read commands and build commands with no prompt.
- Verified by: The Codex rule tests ask the installed Codex for its decision on fifteen forbidden forms and three ordinary forms. The tests skip where Codex is not installed.
- Limits: A rule matches literal words from the start of a command, so a folder option and an unlisted refspec do not match. The rules are the same in each repository, so Codex cannot push main at tier 1.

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
<!-- id: SRS-GD-26 | sdd: SDD-5.12, SDD-5.13, SDD-5.14 -->

- Behavior: A global hooks path turns the hooks of a repository off in Git. Each platform hook starts the hook of the repository when its own rules pass, and the result of that hook decides.
- Observable: A hook of the repository that exits with a fault still stops the commit or the push.
- Verified by: The tests of a repository hook for the push, for the commit message and for the commit.

**GD-27.** If the full check passed on the present state of a tree, then the check-once command MUST NOT run the full check again.
<!-- id: SRS-GD-27 | sdd: SDD-5.16 -->

- Actor: An agent, the stop check, the loop or a forge.
- Observable: The command prints that the check already passed on this tree, with the hash of the state and the place of the log, and exits with 0.
- Verified by: The check tests count the runs of a check script: one run for two calls on the same state, and no run for the status option.
- Limits: With the status option the command runs no check: it exits with 0 for a recorded pass and with 1 for none. The record is for one worktree.

**GD-28.** When the commit, the index or a source file of a tree changes, the check-once command MUST treat the recorded pass as void.
<!-- id: SRS-GD-28 | sdd: SDD-5.16 -->

- Behavior: A source file is each tracked file and each untracked file that Git does not ignore, without the untracked notes of a worker. The environment file of the repository, the check command and the search path of commands also belong to the state.
- On failure: A submodule with uncommitted changes cannot be part of a state: the command stops and records no pass.
- Verified by: The check tests of an edited file, a new untracked file, a staged change that the file no longer shows, a tracked worker file, a changed environment file, a dirty submodule and a dirty linked worktree.
- Limits: A linked worktree inside the checkout is the tree of a different session and is no content of this tree.

**GD-29.** The check-once command MUST take the full check from the project record first and from the repository second.
<!-- id: SRS-GD-29 | sdd: SDD-5.15 -->

- Behavior: In the repository the order is the check file of the bin folder, the check script of the package file, then the check file of the scripts folder. A variable of the session cannot state the check.
- On failure: With no full check in any place, the command names the places, exits with 2 and records no pass.
- Verified by: The check tests of each source and of each pair of sources, the test of no source, and the project record test of the check of the record.

**GD-30.** The check-once command MUST record a pass only when the full check passed and the state of the tree did not change.
<!-- id: SRS-GD-30 | sdd: SDD-5.16 -->

- Observable: For a failed check the command prints the last 30 lines of the log and exits with 1. For a change during the run it says that the tree or the environment changed, and exits with 1.
- Verified by: The check tests of a check that fails, of a check that passes after a failure, and of a check that changes a source file during its run.
- Limits: The command removes the earlier record before it starts a run.

**GD-31.** While a check runs on a tree, the check-once command MUST NOT start a second check on that tree.
<!-- id: SRS-GD-31 | sdd: SDD-5.16 -->

- Behavior: A lock in the Git folder of the worktree names the process that holds it. A `next build` process that works in the tree also counts as a check that runs.
- Observable: The command says that another check runs or holds the lock, and exits with 3.
- On failure: A lock whose holder no longer runs is cleared with one line of notice. A lock with no note of its holder is kept.
- Verified by: The check tests of a lock with no holder note, with a live holder and with a holder that is gone, and of a build in the same tree and in a different tree.

**GD-32.** When a stop signal arrives, the check-once command MUST leave no process of the check and no lock.
<!-- id: SRS-GD-32 | sdd: SDD-5.16 -->

- Behavior: The check runs as a child of the command. The command ends each process below that child, waits for it, releases the lock and exits with 143.
- Observable: The next call is not refused for a lock, and the status option reports no pass.
- Verified by: The check test that sends the signal to a check with a child process.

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

**GD-37.** When an edit tool changes a file, the format hook MUST format that file with the formatter of its repository.
<!-- id: SRS-GD-37 | sdd: SDD-5.18 -->

- Actor: A Claude Code session, after its Edit tool or its Write tool.
- Behavior: The formatter is the Prettier program that the repository installed. The hook acts on the script, data, style, page and document files of the web, and Prettier reads the ignore file of the repository.
- On failure: With no formatter, a file of a different kind, a missing file or a fault of the formatter, the hook changes nothing and exits with 0. The tool call does not fail.
- Verified by: The formatter tests with a stand-in formatter, with no formatter, with a file of a different kind and with a missing file.

**GD-38.** When a Claude Code session needs a person or stops on an error, the notify hook MUST send one message to the owner.
<!-- id: SRS-GD-38 | sdd: SDD-5.19 -->

- Behavior: The message goes through the notify command of the machine. It holds the reason, the user, the host, the folder and the first eight characters of the session identifier, and a stop on an error has high priority.
- On failure: The hook always exits with 0, so a fault of the notify command does not fail the session.
- Verified by: A test runs the hook with a fake notify command for each event, reason, limit and switch, and reads the hook settings for the two events.
- Limits: The same session and reason send one message in 10 minutes, and an idle prompt, a successful sign-in and a completed question send none. With no notify command, or with the notify switch variable set to off, the hook sends nothing.

## LP. Loop and forge
<!-- section: SRS-LP | sys: SYS-PL-02 -->

This section says how a goal becomes tasks and how each task reaches one worker. A task is one file or one issue with a state, a scope and its dependencies, so that a worker gets one bounded request and needs no second source. The loop gives each ready task to one worker with one brief, and the goal forge lets many workers commit while one orchestrator runs one full check for a batch of results. The owner, the orchestrator and the workers use these parts through the loop commands, the forge commands and the task files, in a repository of each kind. The incoming file keeps candidate requirements out of each repository until the owner takes one in. A registered repository keeps no decision record by default, so the specification is the one record of a requirement.

The reasons:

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
- LP-31: The control folder of the first rig had no history when it was lost (lib/ai_ecosystem/forge.py).
- LP-32: Reports go up as small files, and a wait in the background wakes the reader (docs/forge.md).
- LP-34: Heavy checks and short proofs take places of the machine in one fair line (docs/forge.md).
- LP-35: A wait costs less than a stop by the kernel (lib/ai_ecosystem/forge.py).
- LP-37: A task with no scope can change each file, so it runs alone (docs/forge.md).
- LP-41: A worker writes code and tests and runs only a short proof (docs/forge.md).
- LP-42: The orchestrator runs the full check one time on the batch (docs/forge.md).
- LP-44: One warm check folder keeps the dependencies and the build output between batches (docs/forge.md).
- LP-47: The orchestrator gives a failed task to the next free worker (lib/ai_ecosystem/forge.py, the culture text).
- LP-52: One orchestrator and its workers share the tree, and the orchestrator runs the full check for each batch (docs/source-control.md).
- LP-54: People read, discuss and edit the candidates by hand, and the rank shows which candidate is an easy change (skills/distill/SKILL.md).
- LP-57: Raw records are never copied into a repository (skills/distill/SKILL.md).
- LP-58: The specification is decided before it is built (skills/intake/SKILL.md).
- LP-59: A worker can take a task without a question when the task cites the specification (skills/intake/SKILL.md).
- SC-08: One goal made 2N + 1 runs of the full check before; the design brings it to N + 1 (decision 0001).
- LP-01: For 24 tasks in batches of 6, the full check runs 4 times and not 25 times (docs/forge.md).
- SC-10: The candidates make no commit and no branch (decision 0001, point 4; docs/source-control.md).
- SC-19: The specification is the only record of a requirement, and Git records each change of it (skills/intake/SKILL.md; docs/source-control.md).
- SC-28: Git records each change of the specification, so a second ledger is not necessary (docs/source-control.md).
- SC-20: Only the owner changes a requirement: by hand, or through an agent that uses the write commands of the specification (skills/intake/SKILL.md).
- SC-22: One failed batch adds about three runs of the full check and loses no good task (docs/forge.md).
- SC-23: No check, no automatic fold (docs/forge.md).
- SC-24: A new context for each task is one of the mechanisms that make the forge fast (docs/forge.md).
- SC-25: The places are for the whole machine, so that two rigs stand in one line (docs/forge.md).
- SC-27: The rig is files, Git and shell commands, so that each runtime uses the same tools (docs/forge.md).
- TK-01: An audit of 1584 Markdown task files found free prose, acceptance mixed into the prose and stale status lines (decision 0002).
- TK-12: The platform stays able to work with each kind of repository, and the move of a repository is a separate decision (decision 0002).
- TK-02: One strict schema keeps the tasks of each owned repository in the same form (decision 0002).
- TK-04: No task of the old form named a goal (decision 0002).
- TK-15: A task that needs more than eight checks is two tasks (skills/intake/SKILL.md).
- TK-16: Acceptance was mixed into the prose of the old tasks (decision 0002).
- TK-05: One repository already had 891 commits with the work trailer, so three open tasks read as closed; no repository used the closing trailer (decision 0002).
- TK-17: 1068 done task files still had the status ready; Git is the one record of done (decision 0002).
- TK-07: The loop stays one tool for each kind of repository (decision 0002).
- TK-10: The owner asked for typed tasks in each owned repository from now on, with no pilot in a company repository (decision 0002).
- TK-20: A repository does not depend on the platform to validate its tasks (decision 0002; area PJ).
- TK-11: A first conversion compressed the task text to fit the typed fields; the typed fields index the task and do not replace its meaning (decision 0002, point 7).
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
<!-- id: SRS-SC-23 | sdd: SDD-6.18 -->

- Behavior: The forge stacks the batch in the check folder and stops for the owner. The full check is the command that the profile states, or the check command of the project record that the profile names.
- Observable: The batch command says that nothing is folded and exits with 3.
- Verified by: The batch test of a profile with no full check, and the test of a profile that names a project record.

**SC-24.** A forge MUST give each task to a worker with a new context.
<!-- id: SRS-SC-24 | sdd: SDD-6.6, SDD-6.17 -->

- Behavior: The slot and the seat live for the goal, and the context lives for one task. All state is in files, so a new context loses nothing.
- Verified by: The brief tests and the test of a start by hand.

**LP-03.** The tier record of each repository MUST give the place of the incoming file as the incoming setting states.
<!-- id: SRS-LP-03 | sdd: SDD-6.9 -->

- Behavior: With the value `state`, the default, the file is in the state folder of the platform and has the name of the repository. With the value `project`, the file is in the docs folder of the main checkout.
- On failure: A different value makes the registry line invalid, and the command exits with a failure.
- Verified by: The test of the tier record with each value and with a wrong value.

**LP-18.** While the count of running workers is at the worker limit, the loop MUST NOT start a worker.
<!-- id: SRS-LP-18 | sdd: SDD-6.17 -->

- Behavior: The limit is 3 unless the environment of the loop states a different number. A forge gives the worker limit of its profile to the loop.
- Observable: The loop says that the worker cap is reached.
- Verified by: The loop test of a resume at the limit.

**LP-22.** When the loop gives a task to a worker, the loop MUST write one brief in the slot of the worker.
<!-- id: SRS-LP-22 | sdd: SDD-6.6 -->

- Behavior: The brief names the task, its scope, the limits of the worker and the check to run, and it says where to read the task. The worker reports with a result file or a blocked file in the same slot and stops.
- Verified by: The loop tests that read the brief of a slot.

**LP-28.** Where the profile states the kind of a rig, the forge MUST start each worker in the way of that kind.
<!-- id: SRS-LP-28 | sdd: SDD-6.17 -->

- Behavior: The kinds are: forge, one headless run for each task; openrig, one seat of a running rig; harness, a start by hand; api, one headless run on the metered key. With a start by hand, the loop prepares the slot and the brief and starts no process.
- On failure: An unknown kind, a worker runtime that differs from the kind, and a seat runtime with no rig are refused.
- Verified by: The forge tests of the kind and of a start by hand.

**LP-29.** Where the profile names a worker model, the loop MUST start each worker of the forge with that model.
<!-- id: SRS-LP-29 | sdd: SDD-6.17 -->

- Behavior: The name is a model, a tier of the model file or a role.
- Verified by: The loop test of a model name; a forge test of the profile field is not written.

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
<!-- id: SRS-LP-60 | sdd: SDD-6.8, SDD-7.4 -->

- Behavior: With `decisions=none` the repository keeps no decision record and no amendment log. The specification is the one record of a requirement, and Git records each change of it.
- Behavior: A repository that the registry does not name gets `decisions=open`. The platform sets no rule for the decision files of a repository that it does not know.
- Behavior: A new repository from the platform template holds no decision template and no amendment log.
- Observable: `raspy-implement tier` prints the value.
- On failure: A value that is not `none`, `frozen` or `open` makes the registry line invalid, and the command exits with a failure.
- Verified by: A test that reads the tier record of a line with no field, of a line with each value and of a path that no line names.

## TK. Task items
<!-- section: SRS-TK | sys: SYS-PL-02 -->

Decision: 0002.

**TK-01.** Where the task form of a project is JSON, the project MUST keep each task as one JSON file.
<!-- id: SRS-TK-01 | sdd: SDD-7.4 -->

- Behavior: The task form is Markdown or JSON, and Markdown is the default. The file has the number of the task as its name, in the task folder of the repository.
- Observable: `raspy-implement tier` prints the task form.
- Verified by: The tests that read the tier record of a personal repository, of a company repository and of a folder with no registry line.

**TK-10.** When the owner makes a personal repository, the platform MUST register the repository with the JSON task form.
<!-- id: SRS-TK-10 | sdd: SDD-7.4 -->

- Behavior: `new-repo` with the options `--register` and `--personal` writes the registry line. A repository that is not personal gets the Markdown form.
- Verified by: The `new-repo` tests of the registry line.

**TK-12.** The platform MUST NOT change the tracker of a project that does not use JSON tasks.
<!-- id: SRS-TK-12 | sdd: SDD-7.4 -->

- Behavior: Markdown task files, GitHub issues and a repository with no tracker work as before.
- Verified by: The loop tests with Markdown task files, and the tier test of a folder with no registry line.

**TK-20.** When the owner makes a personal repository, the platform MUST copy the task schema and its check into the repository.
<!-- id: SRS-TK-20 | sdd: SDD-7.4 -->

- Behavior: The copy of the schema is equal to the schema of the platform. The check script of the new repository validates each JSON task file.
- Verified by: The `new-repo` test of the schema and its check, and the test that the template schema is the platform schema.

## TM. Teams
<!-- section: SRS-TM | sys: SYS-PL-08 -->

a team, called a rig, is a set of agent seats that work together on one goal of one project. the owner gives a project a team with a named shape, starts it from a team folder outside the repository, and adds or removes worker seats one worktree at a time. the seats run under OpenRig, which the platform pins and starts only through its own launcher, so that a seat starts on the word of the owner, on a permitted account, and writes no file of OpenRig into a shared repository. the area also holds the limits and the identity of a worker process, because they decide how many workers of a team run and when one stops.

The reasons:

- TM-01: The team specification lives outside the repository, so a change of the shape is no change of a product repository.
- TM-02: Each change of a shape can be read and reverted.
- TM-03: A validator that fails to start says nothing about the specification, so only its verdict counts.
- TM-04: The OpenRouter runtime takes only OpenRouter models, so a Pi seat cannot fall back to a subscription.
- TM-05: The two overseers run on two model families on purpose, so that each gives an independent reading.
- TM-06: A seat that opens is not a request to start work: the owner or the loop gives the direction.
- TM-07: The integration is examined against one version; a different version is not used until the owner examines it again.
- TM-08: Only a rig that the owner starts can run paid seats; a daemon that restores a rig on its own cannot give the approval.
- TM-09: The seats of the kernel rig start paid sessions that nobody asked for.
- TM-10: A start of an agent is a separate action that the owner requests.
- TM-11: An unhealthy, stale or ambiguous daemon is reported and not started again.
- TM-13: A live session is not cloned or given a second task without a word of the owner.
- TM-14: OpenRig writes a status line and a guidance block into the folder of a seat; in a shared repository these files show in the Git status of other people.
- TM-15: A seat in the goal worktree keeps the tracked guidance files changed, and a fold goes only into a clean worktree.
- TM-17: The guard still refuses a push, a merge and a restart; it is the one barrier that stays on these seats.
- TM-18: Two accounts on one runtime do not collide on one rig, and an account that is out of quota or not verified starts no seat.
- TM-19: OpenRig refuses the home field, and no authentication material goes into a specification or a project file.
- TM-21: Each new pane takes the environment of the terminal server; one stale proxy address there kept each new seat on a refused connection.
- TM-22: Only a worker seat writes inside a project, in its own worktree.
- TM-23: The client of OpenRig stops after five seconds while the daemon completes the start, so a blind second request can make a second seat.
- TM-24: The removal of one seat by OpenRig leaves its blocks in files that the worktree tracks.
- TM-25: Pi has no hooks, so without the guard a seat can push to a protected branch, rewrite history or restart a service.
- TM-26: Each request on a key is paid for, and a run that does not converge ends early so that the retry takes the task on a stronger model.

**TM-04.** Where a seat of a team runs on Pi, the team specification MUST name the OpenRouter model of the role of that seat.
<!-- id: SRS-TM-04 | sdd: SDD-8.2 -->

- Behavior: The roles are the control seat, the overseer, the second overseer and the worker. The model of a role comes from the model file, resolved for OpenRouter only.
- Observable: The command prints one line for each Pi seat with its model. A seat on Claude Code or Codex gets no model line.
- On failure: With no OpenRouter model for a role, the command exits with status 2 and writes no specification.
- Verified by: A test that puts each seat of the review shape on Pi and reads the three models, and a test with a model file that has no OpenRouter model.

**TM-05.** If the two overseers of a team resolve to models of one maker, then the platform MUST refuse the team specification.
<!-- id: SRS-TM-05 | sdd: SDD-8.2 -->

- Behavior: The rule applies where the two overseers run on Pi. The maker is the part of the model name that names the company of the model.
- On failure: The command exits with status 2, names the maker and the two models, and writes no specification.
- Verified by: A test with a model file whose overseer tier has two models of one maker.

**TM-07.** If the OpenRig runtime of the platform is absent or gives no version, then the launcher MUST start no daemon and no seat.
<!-- id: SRS-TM-07 | sdd: SDD-8.4 -->

- Behavior: The launcher is the pair of commands rig and ol-workspace. Each runs OpenRig only from the runtime folder of the platform with the pinned Node version. Each accepts the installed OpenRig version and refuses none.
- On failure: The command exits with one line that names the missing runtime, or that says that OpenRig gave no version. Where the daemon status has a text of a form that ol-workspace does not know, it exits with a line that names the text.
- Verified by: The launcher tests run against a runtime fixture that reports one of three versions or no version, and against a daemon status text of an unknown form.
- Limits: The rig command examines only that the runtime is present. The ol-workspace command also examines that the runtime gives a version, and reads the daemon status text.

**TM-08.** When a command starts the seats of a rig, the launcher MUST ask the owner at the terminal to approve that rig.
<!-- id: SRS-TM-08 | sdd: SDD-8.4, SDD-8.6 -->

- Actor: The owner at a terminal.
- Behavior: The request goes through the approval helper of the machine, which asks for the password of the owner. A plan, a dry run and a help request ask nothing.
- On failure: With no terminal or no valid rig name, the launcher asks nothing and prints that the seats of the rig get no paid session.
- Verified by: Tests of the rig name, of the start and plan arguments, of a call with no terminal and of the helper call at a terminal.
- Limits: The seat launcher of the machine refuses the paid session of a seat whose rig has no approval. That launcher is not part of this repository.

**TM-09.** The launcher MUST NOT start the built-in kernel rig of OpenRig on its own.
<!-- id: SRS-TM-09 | sdd: SDD-8.4 -->

- Behavior: Each daemon that the launcher starts has the kernel turned off. The shared terminal of a kernel is attached only on request and only where one exists.
- Verified by: A test that the two launcher commands set the kernel switch, and a test that an open with a stopped daemon starts the daemon with no kernel.

**TM-12.** If the plan of a seat start fails, then the launcher MUST NOT start that seat.
<!-- id: SRS-TM-12 | sdd: SDD-8.6 -->

- Behavior: The plan action of `ol-workspace` runs only the plan of the rig. The start action runs the same plan first and then the start, and it leaves each permission question of the rig to the owner.
- On failure: The command exits with a failure and makes no start call.
- Verified by: A test where the plan fails and no start call follows.

**TM-13.** When a rig of the requested name exists, the launcher MUST start that rig again in place of a new rig.
<!-- id: SRS-TM-13 | sdd: SDD-8.6 -->

- Behavior: The name is fixed by the runtime, by the runtime and the account, or by the project for a control rig. The session of a reused rig keeps its first folder.
- On failure: An archived rig of that name, two rigs of that name and an inventory that is cut short each stop the command with status 2.
- Verified by: Tests with an existing rig, an archived rig and an existing rig for an account.

**TM-14.** The launcher MUST NOT start a new seat in a checkout of tier 3 or higher.
<!-- id: SRS-TM-14 | sdd: SDD-8.6 -->

- Behavior: A repository that is not registered counts as tier 3. The rule holds for a control seat and for a worker seat. A plan in such a checkout is permitted.
- On failure: The command exits with status 2 and says that OpenRig writes managed context into the folder.
- Verified by: Tests that a start and a worker seat in an unregistered checkout are refused and that a plan runs.
- Limits: A folder that is no Git checkout is not refused by this rule.

**TM-15.** The launcher MUST NOT start the control rig of a project in a folder inside a Git checkout.
<!-- id: SRS-TM-15 | sdd: SDD-8.6 -->

- Behavior: The control seat and each overseer work from the team folder and read the repository with Git commands.
- On failure: The command exits with status 2 and names the team folder rule.
- Verified by: A test that starts the control rig in a plain folder and is refused in a checkout.
- Limits: A team folder that holds its own team specification is accepted, although it is a Git repository of its own.

**TM-16.** Where the team folder holds a team specification, the launcher MUST start the team from that specification.
<!-- id: SRS-TM-16 | sdd: SDD-8.6 -->

- Actor: The owner, with `ol-workspace start engineer` and the rig name of the project.
- Behavior: The members keep the folders that the specification gives them. With no specification in the folder, the launcher starts the standard control rig under the name of the project.
- On failure: A specification whose name differs from the requested rig name stops the command with status 2.
- Verified by: Tests with a team folder that has a specification, with a different name in it, and with no specification.
- Limits: With no rig name, the launcher starts the standard control rig and does not read the team folder.

**TM-17.** Where a new Claude or Codex seat starts in a personal checkout, the launcher MUST start that seat with permission prompts off.
<!-- id: SRS-TM-17 | sdd: SDD-8.6 -->

- Behavior: A personal checkout has tier 1 or tier 2. The policy applies to that seat only, and the launcher prints one notice.
- Verified by: Tests of both runtimes in a personal checkout, and of each case that keeps its prompts.
- Limits: A folder that is no Git checkout, a professional checkout, a reused rig and a control rig keep their prompts.

**TM-19.** A team specification that the platform writes MUST NOT name a credential or the home folder of an account.
<!-- id: SRS-TM-19 | sdd: SDD-8.6 -->

- Behavior: The account reaches the seat through the seat launcher of the machine at the start of the seat. A generated specification is a private file in the state folder of the platform, outside each repository.
- Verified by: Tests that read each generated specification and each worker fragment and find no home field.

**TM-25.** Each Pi seat and each Pi worker of a team MUST start with the platform guard and the advice tool loaded.
<!-- id: SRS-TM-25 | sdd: SDD-8.2 -->

- Behavior: The platform writes the two extensions into the settings of the agent folder of the seat before the seat starts, and keeps each other setting. A headless worker also loads its limits. Where the environment of the launcher names a Pi model list, each seat and worker gets a copy.
- Verified by: Tests that read the extension list of a Pi worker seat and of a headless Pi worker of the loop, and the offline check of the extensions.
- Limits: A Pi worker seat takes no account: it runs on the key that the daemon of its rig holds.

## AC. Accounts
<!-- section: SRS-AC | sys: SYS-PL-05 -->

This area decides which account a new agent session uses, and it keeps the credential of each account away from the agents. The owner signs in an account one time, from the Mac or at the server, and each agent user then gets that credential from the launcher when a session starts. One registry lists the accounts, one resolver makes the choice, one credential store that only root can read holds the credentials, and one usage record holds what each account has left. The area exists because a session is partly untrusted: an agent can change each file that its user can write, so no credential stays in a home folder or a project, and nothing that a session writes goes back to the store. The area also protects the money of the owner: a subscription is not replaced by metered API cost unless the owner names that option and confirms it for one launch. The tools of the owner and of the roles get their service keys by name from the same store.

The reasons:

- AC-01: A new account or a new API key provider is one entry, and no agent signs in for itself.
- AC-02: Each user of the machine can read the registry; the credentials stay in the store that only root reads.
- AC-03: Each later sign-in is compared with the identity that the owner confirmed at the first sign-in.
- AC-04: Work for a client uses only the accounts of that client, and personal work does not use them.
- AC-06: The owner decided that each model account can serve each place when he chooses it by name; code of a client is pushed only with the login of that client.
- AC-07: A named account is a decision of the owner; a silent change of account can spend a different plan.
- AC-08: Quota observations are snapshots of a shared pool, so a new session goes where the most capacity is observed.
- AC-09: A missing reading says nothing about the account, so it does not stop a launch.
- AC-12: What a session costs depends on the account and on the harness that it runs through.
- AC-13: Subscription access is not replaced by API billing without a decision of the owner.
- AC-15: Metered API cost starts only after a yes of the owner for that one launch.
- AC-18: The resolver of the launcher runs as root and writes to the rotation record, so a planted file cannot bring a secret there.
- AC-19: A saved name is not a fallback: it holds each later launch of that user until the owner clears it.
- AC-20: A launch with no name could use an account that the owner did not select.
- AC-23: The launcher hands the credential to the session, so no login is kept in a home folder.
- AC-25: No process that runs as the owner can sign an account in or out by itself.
- AC-27: The programs of the providers do not run with the rights of root.
- AC-29: A launch does not wait on a sign-in that the owner did not finish.
- AC-30: Input that the program pushes into its terminal does not reach the shell of the owner.
- AC-31: The token does not stay in the scroll history of the terminal of the owner.
- AC-32: A key is not in an argument, in the shell history or in a log.
- AC-34: A login file names its own identity, so each sign-in is compared with the identity that the owner confirmed.
- AC-35: A new key for the same account has a new fingerprint, so the owner decides if it replaces the old key.
- AC-36: Only the word of the owner says whose credential it is, and the status does not show more than that.
- AC-40: No login is kept in the home folder of a user or in a project.
- AC-41: The owner signs in from the machine where his password manager and his browser are.
- AC-42: A process that took the account of the owner on the server cannot make the Mac open a false sign-in page.
- AC-43: A sign-in whose callback cannot come back does not start.
- AC-44: An account is signed in one time and each agent user gets its credential from the launcher.
- AC-45: A session cannot renew a login, so nothing that it writes is worth keeping.
- AC-46: An agent can change its copy, and a login names its own identity in claims that each process can forge.
- AC-47: Only root holds the refresh token, so only root can renew.
- AC-49: Nothing is saved in the Git configuration of a user; Git asks each time.
- AC-50: Work in a bound folder does not fall back to the personal login.
- AC-51: Each process that runs as the owner can ask, so each use is on record.
- AC-52: A service key is for a tool, not for a model session.
- AC-53: An agent gets a key only where its work needs it; the launcher lists the keys by name.
- AC-54: The tools of the owner run outside a launch and have no launcher that hands them the key.
- AC-55: An agent does not use the rights of the owner to get a key.
- AC-57: No reading says nothing about the account.
- AC-58: The percentage of a window that ended says nothing about now.
- AC-59: The agents can write the usage folder, so a reading is not trusted.
- AC-60: Root reads and writes in a folder that the agents can write.
- AC-61: A seat that OpenRig starts runs the status line of OpenRig, so its readings come by a second path.

**AC-51.** Each credential that the credential helper gives to a command of the owner MUST have one journal line with no credential in it.
<!-- id: SRS-AC-51 | sdd: SDD-9.17 -->

- Behavior: The line names the account, the user and the command that asked. A password in an address of that command is replaced by a mark.
- Verified by: Tests that read the journal line of a GitHub answer and of a service key, and a test of a command with a password in an address.

**AC-52.** A service key MUST NOT be offered as an account for a harness.
<!-- id: SRS-AC-52 | sdd: SDD-9.17 -->

- Behavior: A service key is an API key entry with no client and a service name. The resolver refuses it and the launch options do not list it.
- Verified by: A test that looks for each service in the launch options and resolves each one.

**AC-53.** When a tool asks for a secret by name, the platform MUST give the value that the launcher handed to that process.
<!-- id: SRS-AC-53 | sdd: SDD-9.17 -->

- Behavior: A Python reader and a shell reader read the credentials folder of the process. A missing secret gives no value, and the caller says which name is missing.
- On failure: A name that is not a plain secret name is refused.
- Verified by: A test that reads a name inside the folder, a name outside it and a name with a path in it.

**AC-54.** Where a service key has the owner read mark, a tool of the owner MUST get the key through a pipe outside a launch.
<!-- id: SRS-AC-54 | sdd: SDD-9.17 -->

- Behavior: The tool asks the credential helper with no password. A key with no mark is refused, and the helper prints no key to a terminal.
- Verified by: A test that asks for a marked key through a pipe, for a key with no mark, and with a terminal as output.

**AC-55.** If the caller is not in the group of the owner, then the secret reader MUST NOT ask the credential helper for a key.
<!-- id: SRS-AC-55 | sdd: SDD-9.17 -->

- Behavior: The reader then returns no value. A switch in the environment turns the owner read off for tests.
- Verified by: A test that reads with no group and with the switch, and looks for a started command.

## SE. Sessions
<!-- section: SRS-SE | sys: SYS-PL-06 -->

The owner and the agents work in more than one client (Claude Code, Codex, Pi) and in more than one home, and each client keeps its sessions in its own store and its own format. This area gives one index of all those sessions, one title format on each client, a readable text of each transcript, and a plan to resume a session in its native client. The index reads the native stores and does not write them, because the native client stays the authority for its history and its resume identity. A title has fixed fields, so that a person or an agent can find a session by its project, its purpose, who started it, its client, its model and its date; hooks add the fields, and a model writes only the middle part. A conversation joins the native sessions of more than one client under one stable identifier and one scope, so that a change of window, account or client does not change what the work is about. The area also holds the guard that limits the length of an agent session, and the delivery of the shared session entry text.

The reasons:

- SE-01: One index makes the sessions of different clients understandable together and does not replace their native formats.
- SE-02: Files and native tools are the authority for their sessions.
- SE-04: The same native identifier in two homes never collides.
- SE-05: The change time of a file is never proof that a session runs; only native evidence changes the status.
- SE-06: An absent source is not evidence that its records were deleted.
- SE-08: A second tool searches the readable text; the search of the index stays on the facts of a session.
- SE-09: The index is not a native rename interface; only the owning client renames its conversation.
- SE-10: A scan of the native stores cannot make this data again, because the owner or an agent wrote it.
- SE-12: A handoff gives the goal, the progress and the next action to the session that continues the work.
- SE-14: The readable text holds message content, so the folder is for the owner; the group can read so that a read grant of the owner by an access list has an effect.
- SE-15: Only an agent can read its own home, so the agent exports and the owner files the result.
- SE-16: One index holds the sessions of each home, and no user reads the home of a different user.
- SE-17: The launcher records who started a session and how; these facts are in the index and not in a file name.
- SE-20: The owner asked to read sessions as text and to search them.
- SE-23: A resume uses the recorded place and the recorded profile, not the folder or the account of the present terminal.
- SE-25: A resumed session keeps its original profile.
- SE-26: A login route of a terminal that is not related does not change a recovered session with no sign.
- SE-27: The launcher sets the limits of an agent, so a resume does not go around it.
- SE-28: A resume that is not supported is never reported as a success.
- SE-29: A conversation continues across windows, accounts and clients, so its identity is not a terminal, an account or a project path.
- SE-30: The personal agent is independent of projects, the engineering agent works in exactly one project or formation, and the systems agent has an explicit operational scope.
- SE-31: One home for each conversation; the views by project and by agent are references and not copies of transcripts.
- SE-32: A conversation can hold native sessions of more than one client, and their histories stay where the clients keep them.
- SE-34: An association needs evidence; a match by title, folder name or time is only a candidate.
- SE-35: One contract says what a session is called on each client, so that a person and an agent find a session by its fields.
- SE-36: One implementation formats the title for each launcher and each hook.
- SE-37: The launcher knows who started a session and how, so a hook does not guess these fields.
- SE-39: The redaction is a second barrier; a writer of a title does not put a secret, an account identifier or customer data in it.
- SE-40: A guess is only the first evidence; chat and misc are for a session where no evidence points to a different value.
- SE-41: A launcher uses the short title as the name of a terminal window.
- SE-42: Each agent names its own session, and the hooks add the context fields.
- SE-43: A title that the owner or a model set stays.
- SE-44: A model changes only the middle part; it never changes host, project, who, client, model, type or date.
- SE-45: A failure to name a session never stops a turn.
- SE-46: Injected client text never describes the task.
- SE-47: A spawned session names its worker and its parent, and it has no user prompt to take a description from.
- SE-48: The rename call is the supported path that the client itself uses.
- SE-50: The app shows the title that the tool sent, so a title with only the middle part shows no fields.
- SE-51: The hook can only guess from the first prompt, and the model knows the task; the limit prevents a loop when a model cannot rename.
- SE-52: The app keeps its own copy of a title and can write it over a rename.
- SE-61: A machine with no release of the platform gets the same session names.
- SE-62: The command line client, the desktop app and the editor extensions read the same settings of a home.
- SE-65: Local agents on a client machine follow the same rules as on the platform machine.
- SE-68: The limit is for the agents and the loop workers (decision of 2026-10-05), and an agent cannot claim the name of the owner.
- SE-69: The entry text separates the purpose of a session from its client and its account.
- SE-70: The start guidance is in the context of the session, not only available to find.

**SE-61.** The bundle command MUST print one installer file that needs only Python on the target machine.
<!-- id: SRS-SE-61 | sdd: SDD-10.22 -->

- Actor: The owner, with `ai-title-bundle`.
- Behavior: The installer holds the title formatter, the Claude Code hook, the Codex hook and the Pi extension as data.
- On failure: An argument that the command does not know gives exit status 2.
- Verified by: An installer that runs in an isolated Python with a temporary home.

**SE-62.** When the installer runs, the installer MUST add the title hooks and the naming rule to each client home that it finds.
<!-- id: SRS-SE-62 | sdd: SDD-10.22 -->

- Behavior: It adds the hooks to each Claude Code home and to Codex, the rule and the word list of the owner to each global prompt file, and the extension to Pi. It asks the Codex app server to trust the hook, and prints a note when that is not possible.
- Observable: A second run adds no second copy of a hook or a rule.
- Verified by: Two runs in a home with a Claude Code home and an account home, then a prompt through the installed hook. No test covers the trust step.

**SE-63.** The installer MUST keep each setting and each text that it did not write.
<!-- id: SRS-SE-63 | sdd: SDD-10.22 -->

- Behavior: The installer writes a copy of a file to a backup folder and then replaces the file. Where a prompt file has the rule block of the platform, the installer adds no second rule.
- On failure: A settings file that is no valid JSON stays as it is, and the installer prints a note.
- Verified by: A home with a model setting and a hook of the owner, and a prompt file with the block of the platform.

**SE-64.** When the owner runs the status command of the installer, the installer MUST list each part that is absent.
<!-- id: SRS-SE-64 | sdd: SDD-10.22 -->

- Observable: The exit status is 1 when a part is absent. With each part in place, the command prints ok and a sample title.
- Verified by: A status after an install, and a status with the naming rule removed.

**SE-65.** Where the caller gives the client option, the installer MUST also install the writing standard, the commit rule, the command guard and the Git hooks.
<!-- id: SRS-SE-65 | sdd: SDD-10.22 -->

- Behavior: The installer also adds the rule that engineering on a platform repository runs on the platform machine. It leaves a Git hooks path of the owner and a different text of the writing standard as they are, and prints a note.
- Verified by: Two runs of the client installer, a refused force push and a refused commit message through the installed guards, and a home with a hooks path of the owner.
- Limits: The installer does not change the sandbox settings or the approval settings of Codex, or a credential.

**SE-66.** When a session of an agent or a loop worker reaches turn 20, the session length guard MUST warn the agent.
<!-- id: SRS-SE-66 | sdd: SDD-10.23 -->

- Behavior: The guard counts the typed turns of a Claude Code or Codex transcript; injected context, tool results and notices are no turns. A Pi role session has the same guard.
- Verified by: A transcript with 19 typed turns and extra tool results, and the offline check of the Pi guard.
- Limits: `SESSION_TURN_WARN` changes the number for Claude Code and Codex.

**SE-67.** When a session of an agent or a loop worker passes turn 30, the session length guard MUST refuse the next prompt.
<!-- id: SRS-SE-67 | sdd: SDD-10.23 -->

- Behavior: The message tells the agent to start a new session with a summary of five lines.
- Verified by: Transcripts with 29 and with 30 typed turns, and the offline check of the Pi guard.
- Limits: `SESSION_TURN_STOP` changes the number for Claude Code and Codex.

**SE-68.** The session length guard MUST NOT warn or block a session of the owner that is not a loop worker.
<!-- id: SRS-SE-68 | sdd: SDD-10.23, SDD-14.27 -->

- Behavior: The guard reads the name of the owner from a file that only root writes, and not from the environment. With no such file, each session has the limit.
- Verified by: Runs as the owner, as a different user, as a loop worker, with no owner file and with a false owner name in the environment.
- Limits: The guard of a Pi role session has no exception.

**SE-69.** Each Claude Code and Codex home that the platform configures MUST load the shared session entry text through its native user instructions.
<!-- id: SRS-SE-69 | sdd: SDD-10.24 -->

- Behavior: The prompt file of Claude Code imports the text. The prompt file of Codex tells the agent to read and apply the text at session start, on resume and when the task changes.
- Verified by: The prompt files of a home after an install of the platform rules.
- Limits: The instructions guide the model; they are no security boundary and no proof that a model followed the text.

**SE-70.** Each Pi role session MUST get the shared session entry text in its start context.
<!-- id: SRS-SE-70 | sdd: SDD-10.24 -->

- Behavior: The role loader puts the text in the context before the role identity and the project instructions. It does not use skill discovery for this.
- Verified by: The offline check of the role loader for ten combinations of role, scope and start folder.

## SK. Skills and method
<!-- section: SRS-SK | sys: SYS-PL-11 -->

This part gives each agent the same working method in each client. A skill is one folder with one instruction file; the platform keeps each skill in the activated release and links it into the home of each user, so that one activation updates Claude Code, Codex and Pi together. The engineering method is a third-party skill set that the platform ports from an unchanged vendor copy with a small set of declared changes, so that the owner can take a newer vendor copy with one new port. A skill names a tier of model and not a product; one resolver turns a role into a model for the runtime at hand, so that one model file serves the owner and each agent. A bounded classifier answers closed questions at a low cost under one month limit, and a count of the owner's prompt verbs shows how frequently a prompt gives no object and no end state. The owner and each role use these parts; no part decides in place of the owner or of the agent.

The reasons:

- SK-01: One copy in the activated release keeps each client on the same skills after each activation.
- SK-02: One table gives a role the same skills in Claude Code, in Codex and in Pi.
- SK-04: Each agent starts each session with the same orientation: its purpose, its scope and its present assignment.
- SK-05: Each short word of the owner has one meaning for each agent on each machine.
- SK-08: The hooks of Claude Code come from the managed settings of the machine; each other client loads its guards from the home.
- SK-11: Some clients refuse a front matter that other clients accept, and the description is the only text that a client reads when it decides to load a skill.
- SK-12: A skill that names the tools of a different platform needs a page that translates it, and each session pays for that page.
- SK-16: A skill keeps its own choice of strength and effort for each role, and the model file of the machine names the products.
- SK-18: One model file serves the owner and each agent in each client, so a caller names a role and not a product.
- SK-21: One file serves each user and each client of the machine, and a user changes one line with no copy of the file.
- SK-23: A panel and the two overseers of a rig get a second opinion from a second model family.
- SK-25: OpenRouter is the centre of the platform, and the subscriptions are the fallback for a client that runs only those.
- SK-27: The classifier classifies bounded questions; it does not plan, write, summarize or give permission.
- SK-29: Ordinary code routes on the typed answer, so the answer has no free text.
- SK-30: The classifier runs under one small monthly cap, so that no hook and no loop spends without notice.
- SK-32: Each identity of the machine can ask the classifier without sight of the key.
- SK-33: A desktop client on a second machine asks the same schemas through one remote command.
- SK-34: The count measures the words of the owner, so that the owner can give each frequent word one meaning.
- SK-39: The removal of a worktree stays a step that a person approves.
- SK-42: A public repository keeps each commit, so a private text must stop before the commit.
- SK-43: No pattern knows the names of one machine, and the list of these names is itself private.
- SK-44: The output of a check goes into logs and reports, which other people can read.
- SK-45: The method is public, and the names of one machine stay in the repository of that machine.
- SK-46: One short file gives the names of a machine, so the public text needs no copy for each machine.
- SK-49: Codex lists each skill with the flag in the context of its model, so the model can start a skill that only a person must start.
- SK-50: Claude Code runs the same hook of a plugin and of a settings file two times, so each machine has one owner of its hooks.
- SK-51: A machine that is not the server has no managed settings, and its sessions need the same guard as the server.

**SK-01.** When the owner equips a home with no role, the equip command MUST link each platform skill into each skill folder of that home.
<!-- id: SRS-SK-01 | sdd: SDD-13.1, SDD-14.27 -->

- Actor: The owner, and the bootstrap of the machine for the home of each user.
- Behavior: `ai-guardrails install` makes one link for each skill of the release and of each plugin of raspy in the skill folder of Claude Code and in the shared agents folder, which Codex and Pi read. Each link points into the activated release or into the install of raspy. A skill of the release wins over a plugin skill of the same name. A platform link whose skill is gone is removed, and so is each platform link in the old skill folder of Codex.
- Observable: `ai-guardrails status` prints no line for a skill.
- Verified by: A test that equips a new home and compares the links with the skills of the release and of the plugins, a test of a skill name that the release and a plugin both hold, a test with a link of an old layout, and a test of the old skill folder of Codex.

**SK-02.** Where the owner names a role, the equip command MUST link only the session entry and the skills of that role.
<!-- id: SRS-SK-02 | sdd: SDD-13.1, SDD-14.27 -->

- Behavior: The role table of the release gives the skills of each role, and the Pi sessions of the role load from the same table. An entry names a skill folder of the release by its path, or a skill of a plugin by its name. The session entry is the skill `develop` of the plugin rules, unless the release holds its own. A platform link of a skill that the role does not get is removed.
- Observable: The skill folders of the home hold the session entry and the row of the role, and no other platform skill.
- On failure: If an entry names no skill, the command names the entry on the error stream, exits with 1 and changes no file of the home.
- Verified by: A test that resolves each row of a role table with entries by path and by name, a test of a path whose skill moved to a plugin, a test of an entry that names no skill, and a test of the command with the roles Engineer and Ops.
- Limits: The command takes only `assistant` as a role. Engineer and Ops are roles of the home of the owner, which links each skill, and their rows stay in the table.

**SK-03.** The equip command MUST NOT replace a file, a folder, a link or a setting that the platform did not make.
<!-- id: SRS-SK-03 | sdd: SDD-13.1, SDD-13.2, SDD-13.3 -->

- Behavior: A skill folder of the user, a link to a different place, Codex rules of the user, a Git hooks path of the user and a settings file that is not valid JSON stay as they are. In an instruction file, each line outside the marked block stays.
- On failure: The command prints one note on the error stream for each thing that it left alone, and exits with 0.
- Verified by: Tests with a skill folder of the user, a foreign link, a foreign hooks path and a line of the user in an instruction file.

**SK-04.** The equip command MUST write one marked block with the session entry into the global instruction file of each client.
<!-- id: SRS-SK-04 | sdd: SDD-13.2 -->

- Behavior: The block holds the session entry, the values of the machine where the release has them, the commit attribution rule, the session title rule and the words of the owner. Claude Code gets an include of the session entry; Codex and Pi get one line that tells the agent to read it at session start, on resume and on a change of task, and the text of its part "Output format". A hand-made copy of a part that the block gives, in its own markers, goes.
- Observable: The instruction file of Claude Code, of each Claude account folder, of Codex and of Pi holds one block between two marker lines.
- Verified by: Tests that read each instruction file after the install and count the markers after a second install.
- Limits: Pi gets the block only where the home holds a Pi agent folder. A second run replaces the block in place.

**SK-05.** The marked block MUST give each client the word list of the owner from one source file.
<!-- id: SRS-SK-05 | sdd: SDD-13.2 -->

- Behavior: Claude Code gets an include of the file in the release, so an activation updates the words. Codex and Pi have no include and get a copy of the text.
- Observable: After a change of the word list, `ai-guardrails status` reports the block of Codex and of Pi as out of date.
- Verified by: Tests that write the block for each client, count the words in each file, and change the source file.
- Limits: A release with no word list gives a block with no words.

**SK-06.** When the owner asks for the status of a home, the equip command MUST print one line for each missing or stale part.
<!-- id: SRS-SK-06 | sdd: SDD-13.4 -->

- Behavior: The parts are the skill links, the Codex rules link, the guard entry of the Codex hooks file, the marked block of each instruction file, the Pi seat guard and the Git hooks path.
- Observable: `ai-guardrails status` prints nothing and exits with 0 for a full home, and exits with 1 when it prints a line.
- Verified by: Tests that read the status of a new home, of an equipped home and of a home with one part removed.
- Limits: The status does not examine the Codex sandbox mode or the session title hooks.

**SK-07.** When the equip command runs again on an unchanged release, it MUST change no file and no link of the home.
<!-- id: SRS-SK-07 | sdd: SDD-13.4 -->

- Behavior: Each step compares the present content with the wanted content and writes only on a difference.
- Verified by: A test that compares each file and each link of the home before and after a second install.

**SK-08.** The equip command MUST connect each guard and each title hook of the release to the client of the home that loads it.
<!-- id: SRS-SK-08 | sdd: SDD-13.3 -->

- Behavior: Codex gets a link to the command rules, the guard entry for its shell tools and the session title hook for four events, and Git gets the global hooks path of the release. Pi gets the seat guard in its extensions list and a copy of the session title extension, where the home holds a Pi agent folder.
- Verified by: Tests for the Codex hooks file, the Pi settings, the Pi extension, and the hooks path when it is not set, old or foreign.
- Limits: The other hooks, the other extensions and the other keys of each settings file stay. A hooks path or a link of an older platform release moves to the activated release. A guard entry of Codex that names a different path moves to the stable path of the plugin.

**SK-09.** Where the Codex config of a home states no sandbox mode, the equip command MUST set the mode that limits writes to the workspace.
<!-- id: SRS-SK-09 | sdd: SDD-13.3 -->

- Behavior: The line goes at the top level of the config, before the first table. A mode inside a profile is not a top-level mode.
- Verified by: A test with a config that has a mode only in a profile, and a test with a config that states a mode.
- Limits: A config that states a top-level mode stays as it is.

**SK-10.** If the release folder holds no skills, then the equip command MUST exit with 1 and name the folder.
<!-- id: SRS-SK-10 | sdd: SDD-13.4 -->

- Behavior: `--release` names a release; with no option the command uses the activated release. With `--release none` the command equips a home from the install of raspy alone: the skills of the plugins, the session entry of the plugin rules, the guards and the hooks. `--values` names a folder with the values of the machine and the words of the owner; with a release the folder is the folder of the session entry in the release.
- On failure: The message goes to the error stream, and the command changes no file of the home. A role with `--release none`, and a values folder that does not exist, also end the command with 1.
- Verified by: A test that runs the command with a release folder that does not exist, and tests of a home with no release, with and without a values folder, and of the two refusals.
- Limits: A home with no release gets no role file and no role skill.

**SK-11.** Each skill MUST have a front matter that each client can read.
<!-- id: SRS-SK-11 | sdd: SDD-13.5 -->

- Behavior: The front matter opens on line 1, is closed, and is strict YAML. Its name is the name of the skill folder, and its description is not empty and not cut.
- Verified by: A test that reads the front matter of each skill file of each plugin with a strict reader, and with a strict YAML parser where the machine has one.
- Limits: The rule applies to each skill file of each plugin of raspy. The vendor copy of a plugin is not read. The session entry, the distill skill, the specification check and the new repository skill have the flag that stops a start by the model: the block of each instruction file holds the session entry, and the owner starts the other three by name.

<!-- retired: SRS-SK-21 -->

**SK-27.** Each classifier schema MUST hold only closed questions: a choice, a score or a probability.
<!-- id: SRS-SK-27 | sdd: SDD-13.10, SDD-13.12 -->

- Behavior: A choice and a score declare two or more options with unique identifiers. `ai-jev list` prints the schema names and `ai-jev show <schema>` prints one schema.
- On failure: A schema that breaks the form is refused with one message, and the command exits with 2.
- Verified by: A test that lists the schemas and loads each one.
- Limits: The schemas are `rank-context`, `verify-claim`, `classify-tool-risk`, `route-task`, `check-completion` and `detect-instruction-injection`.

**SK-28.** The classifier MUST send only the state of the caller and the closed questions of the schema to a provider.
<!-- id: SRS-SK-28 | sdd: SDD-13.10, SDD-13.12 -->

- Behavior: `ai-jev request <schema> --state <json>` prints the request: the state, the model name and the questions. The request holds no key and no free question.
- Verified by: A test that reads the printed request, and a test that reads the request that a stand-in provider received.

**SK-29.** If an answer of a provider is not complete or holds an undeclared value, then the classifier MUST refuse it and exit with 2.
<!-- id: SRS-SK-29 | sdd: SDD-13.10 -->

- Behavior: An answer has each declared question and no other, only declared options, and each confidence and probability from 0 to 1. A good answer is printed in one typed form: the schema, the model, the usage and the answers.
- Verified by: Tests with an undeclared choice, with an added answer, and with the score form and the probability form of a live provider.

**SK-30.** If the spend of the month has reached the limit, or the next call would pass it, then the classifier MUST make no paid call.
<!-- id: SRS-SK-30 | sdd: SDD-13.11 -->

- Behavior: The limit is 10 dollars for each month unless the config states a different one. The estimate of the next call comes from the size of the request.
- Observable: `ai-jev status` shows the spend, the limit, and the reason when live calls are off.
- On failure: The command prints the reason and exits with 2, and the caller continues with no answer of the classifier.
- Verified by: A test that sets the limit below the estimate of one call and reads the status.
- Limits: A fixture answer given with `--response` is not a paid call and stays available.

**SK-31.** When a paid call ends, the classifier MUST add its cost to the usage record of the month.
<!-- id: SRS-SK-31 | sdd: SDD-13.11 -->

- Behavior: The cost is the charge that the provider reports, else the token count of the request at the configured price. The record holds the count of calls, the input tokens and the last 200 events, and a new month starts a new record.
- Verified by: A test with a stand-in provider that reports a charge, which reads the record.

**SK-32.** The classifier MUST NOT print a key.
<!-- id: SRS-SK-32 | sdd: SDD-13.11 -->

- Behavior: The status shows only if a key is available, and an error of a provider reports only the status code. With the default provider the classifier holds no key: a local proxy of the machine adds it.
- Verified by: A test with a key in the environment that reads each output, and a test that reads the headers of a call through the default provider.
- Limits: `ai-jev import-key-from-env` stores nothing and exits with 2; the key store of the machine holds the key.

**SK-33.** Where a client starts the classifier as an MCP server, the classifier MUST offer one tool for each schema.
<!-- id: SRS-SK-33 | sdd: SDD-13.12 -->

- Behavior: `ai-jev mcp` serves on standard input and standard output; a tool has the name of its schema with the prefix `jev_` and takes the state. A call goes to the default provider under the same month limit.
- On failure: A refused call comes back as an error result of the tool, and the server continues.
- Verified by: A test that sends the start message, the list request and one tool call.

**SK-42.** The private check MUST fail when a tracked file holds a home path of a person, a private network address or an account address.
<!-- id: SRS-SK-42 | sdd: SDD-13.17 -->

- Actor: The check of a public repository, and a person before a commit.
- Behavior: `raspy-private check` reads each file that Git tracks or would track, and each path name. A home path is the home folder of a named user on Linux or on a Mac. A private network address is an address of the private ranges (10, 172.16 to 172.31, 192.168) or of the shared range 100.64 to 100.127, or a host name of a tailnet. An account address is a mail address.
- Observable: With no hit the command exits with 0. With a hit it exits with 1.
- On failure: A folder that is no Git checkout, or an allow file with a wrong line, gives one message and the exit code 2.
- Verified by: Tests with one line for each pattern, with each placeholder name, with an example address, with an item number that looks like an address, and with a line of the allow file.
- Limits: A placeholder name (`owner`, `assistant`, `user`, `you`, `AGENT`) is no person. An address of an example domain is no account. The file `.private-allow` of the repository gives each other exception as an exact text. The text of a binary file and a file that Git ignores are not read.

**SK-43.** Where the owner has a word list, the private check MUST fail when a file, a path or a new commit holds a listed word.
<!-- id: SRS-SK-43 | sdd: SDD-13.17 -->

- Behavior: The list is a file outside each repository: the file that `RASPY_PRIVATE_WORDS` names, else the deny list in the settings folder of the home. A word matches as a full word, in each letter case. A new commit is a commit that the main branch of the remote does not hold; the check reads its author and its message.
- Observable: The last line of the output gives the count of the words and the count of the hits.
- On failure: With no list the pattern part still runs, and one line on the error stream says that the word part did not run. With `RASPY_PRIVATE_WORDS_REQUIRED=1` a missing list gives the exit code 1.
- Verified by: Tests with a word in a file, in a path name and in a commit message, with a word inside a longer word, with a phrase, with no list and with a required list.
- Limits: The repository holds no word and no hash of a word. A `word` line of the allow file permits one word of the list. When the checkout does not have the range of the commits, no commit is read and one line says so.

**SK-44.** The private check MUST print only the place of each hit, never the text of the hit.
<!-- id: SRS-SK-44 | sdd: SDD-13.17 -->

- Behavior: A place is a file with a line number, a path name, or the short identifier of a commit. Each line also names the kind of the hit: a private word, a home path, a network address or an account address.
- Verified by: A test that reads the output for each private text of its files, and a test of a commit message.
- Limits: A path name is printed, because it is the place. The line for a path names the kind and not the word.

**SK-45.** The session entry of the plugin MUST name the owner, the roles and the machine only by general terms.
<!-- id: SRS-SK-45 | sdd: SDD-13.2 -->

- Behavior: The general terms are the owner, the engineering role, the operations role, the personal role and the machine. The entry holds the routing table of the contexts, the output format, the source control tiers with the rules R1 to R11, and the form of a word list with one example row.
- Verified by: The private check of the repository, and a test that reads the entry for the general terms and for its parts.
- Limits: A release that holds its own session entry keeps it, and the equip command then does not use the entry of the plugin.

**SK-46.** Where the release holds a values file for the session entry, the marked block MUST give that file to each client after the session entry.
<!-- id: SRS-SK-46 | sdd: SDD-13.2 -->

- Behavior: The values file gives the names of the owner and of the roles of one machine, and the rules that only that machine has. Claude Code gets an include of the file, so an activation updates the values. Codex and Pi have no include and get a copy of the text.
- Observable: After a change of the values file, `ai-guardrails status` reports the block of Codex and of Pi as out of date.
- Verified by: Tests of the block with and without the file for each client, of the sequence of its parts, and of a change of the file.
- Limits: A release with no values file gives a block with no values.

**SK-49.** Where a skill has the flag that stops a start by the model, the skill MUST hold the Codex setting that stops the same start.
<!-- id: SRS-SK-49 | sdd: SDD-13.5 -->

- Behavior: Claude Code and Pi read the flag `disable-model-invocation: true` of the front matter. Codex does not read it, and lists each other skill in the context of the model. The setting for Codex is one file of the skill that turns off the implicit start. A person still starts the skill by its name.
- Observable: In a folder that holds the skills, the prompt that Codex renders lists no skill with the flag.
- Verified by: The front matter test, which reads the setting of each skill with the flag and refuses the file in a skill with no flag. A render of the Codex prompt with copies of two skills with the flag and one skill with no flag.
- Limits: The render is a manual proof; the check of the repository does not start Codex.

**SK-50.** Where the settings of a machine set the variable of the hook owner, each hook of a plugin MUST exit with 0 and do nothing.
<!-- id: SRS-SK-50 | sdd: SDD-13.18 -->

- Behavior: The variable is `RASPY_HOOKS` with the value `settings`. The settings file of the hooks of the plugin rules sets it in its `env` part, so the managed settings of a machine and the settings of a user that hold these hooks set it too. Each hook command of the plugins rules, sessions and spec starts with a check of the variable.
- Observable: On such a machine a plugin that a project enables adds its skills and no second run of a hook.
- Verified by: A test that reads each hook command of each plugin for the check and runs it with the variable, a test of the check with no variable and with a different value, and a test of the settings file of the hooks.
- Limits: The hooks of the settings files do not read the variable. Where the settings own the hooks, the session title hook also comes from the settings, through the installer of the title bundle.

**SK-51.** Where no managed settings hold the hooks of the plugin rules, the equip command MUST write them into the settings of the user.
<!-- id: SRS-SK-51 | sdd: SDD-13.19 -->

- Behavior: The hooks are those of the settings file of the hooks of the plugin rules, with the stable path of the install of raspy, and with the variable of the hook owner (SK-50). An older copy of these hooks is replaced; each other key and each other hook of the settings stays.
- Observable: `ai-guardrails status` reports hooks that are missing or old in the settings of the user.
- On failure: A settings file that is not valid JSON stays as it is, and the command prints one note.
- Verified by: Tests of a home with no managed settings, with an older copy and a hook of the user, with managed settings that hold the hooks, and with a settings file that is not valid JSON.
- Limits: The managed settings are in the folders of Linux and of macOS. A second install changes no file.

**SK-52.** When the owner equips a home with no role, the equip command MUST give Antigravity the rules file of Codex and each platform skill.
<!-- id: SRS-SK-52 | sdd: SDD-13.21 -->

- Actor: The owner, and the bootstrap of the machine for the home of the owner.
- Behavior: `ai-guardrails install` makes the rules file of Antigravity a link to the rules file of Codex in the same home. It makes the skills folder of Antigravity a link to the shared agents folder. Where that folder is a folder of the owner, it gets one link for each platform skill.
- Observable: `ai-guardrails status` prints no line for a file of Antigravity.
- Verified by: A test that equips a new home, tests with a rules file, a skills folder and a skills link of the owner, and a test that a second run changes nothing.
- Limits: A file or a link of the owner in these places stays, and the status command names it. A home with a role gets no file of Antigravity. The app, the editor and the command of Antigravity read the same two places.

**SK-53.** If a skill of a plugin names a skill, a command of the platform or a file of the repository that does not exist, then the check of the repository MUST fail and name the place.
<!-- id: SRS-SK-53 | sdd: SDD-13.22 -->

- Behavior: The rule applies to each Markdown file in the skill folders of each plugin. A skill is a skill folder of a plugin. A command of the platform is a file in the `bin` folder of a plugin. A file is the target of a relative link.
- Behavior: A term of the retired list also fails the check. The list holds each name that the platform had and does not have now, for example the old name of a plugin or of a role.
- On failure: The message gives the file, the line and the name.
- Verified by: A test that reads each skill file of each plugin, and tests that give a copy of a skill each of the four kinds of fault.
- Limits: The check does not prove that a step of a skill is correct. A command of the system, a path in a different repository and a name in a code block of an example are not read. The plugin `method` also holds SK-13 for the playbooks and the principles of its skills.

<!-- retired: SRS-SK-52 -->

## ST. Specification tree
<!-- section: SRS-ST | sys: SYS-PL-09 -->

A specification tree joins the levels of a project's specification, from the top to the unit tests. The words: a *project* is one tree, of one repository or of a group of repositories with one top document. The *config* is the one file of a project that tells the compiler where each level is and how the tests run. A *layout* is how a repository keeps its SDD and TDD. A *computed status* comes from the files that exist and the kept test results; a *declared status* is written by hand in a trace comment. A *fault* is a break of the structure; a *measure* is a count that fails nothing.

**ST-19.** The compiler MUST read a tree with the old names and a tree with the new names, and give the same tree for both.
<!-- id: SRS-ST-19 | sdd: SDD-1.12 -->

- Behavior: with the new names, the SRS holds the requirements. With the old names, the requirements and the design have the names that they had before 2026-11-24.
- Behavior: a tree with an SRS file or an SRS folder uses the new names. Each other tree uses the old names. An SRS file in a template, in vendored code or in an installed package does not count.
- Behavior: the names of the tree give the files of each layout, the prefix of each identifier, and the field of the link to the design.
- Observable: the page and the messages use the new names for each tree. An identifier shows as its file writes it.
- Verified by: for each layout and for a top document, a tree with the new names and the same tree with the old names give the same tree.

**ST-20.** A project record MUST name the place of the requirements and the place of the design with the fields of its schema.
<!-- id: SRS-ST-20 | sdd: SDD-1.12 -->

- Behavior: schema `raspy.spec-tree@2` has the fields `srs` (the requirements) and `sdd` (the design). Schema `raspy.spec-tree@1` keeps the meaning that it had.
- Behavior: a record of each schema gives the same settings. A command that connects a tree with the new names writes schema `@2`. Only `raspy-spec migrate --record` changes the schema of a record that exists.
- Verified by: a test of the two schemas, and a connect test for a tree with each set of names.

## PJ. Project record
<!-- section: SRS-PJ | sys: SYS-PL-10 -->

A repository does not depend on the platform, and the platform needs no file inside a repository. Each part of the platform is optional for a project. The owner approved this area on 2026-11-17.

**PJ-01.** The platform MUST keep each setting of a project in one project record outside each repository.
<!-- id: SRS-PJ-01 | sdd: SDD-3.7 -->

- Behavior: the record holds the Git settings (tier, mode, base, forge, kept branches, slots), the work settings (tracker, task form, decisions, incoming), the check command with its environment, the specification settings and the place of the page. A project is one repository or a group of repositories.
- Behavior: the registry file and the check environment files stay, because the hooks, the loop and the menu read them. A command makes them from the records. A person changes the record and not the file. The layout of the specification in the record gives the layout field of the registry.
- Observable: the command shows each file that differs from the records, and it can exit with a failure for that.
- Verified by: a test that makes the registry from the records and reads the same settings as before; a test that runs the check command of a record.

**PJ-03.** A project record MUST state which parts of the platform are on for the project.
<!-- id: SRS-PJ-03 | sdd: SDD-3.8 -->

- Behavior: the parts are: the Git rules, the full check, the tree, the control of the specification, the loop, the team. The record lists the parts that are on in the field `parts`. A record with no list has each part on; the control is then on only where the field `control` says so.
- Behavior: a person or an agent can change the list. The sync command shows the change before it writes the registry.
- Verified by: a test with a record with no list, and a test with a list.

**PJ-04.** Where a part is off for a project, the platform MUST NOT act on that project through that part.
<!-- id: SRS-PJ-04 | sdd: SDD-3.8, SDD-8.6 -->

- Behavior: with the Git rules off, the Git hooks and the guard apply no rule of the project to that repository. With the full check off, a stop runs no check. With the tree off, the compiler refuses the project. With the loop off, only the read verbs of the loop work. With the team off, no seat starts in the project.
- Limits: the rules that protect the worktree of a second session and the hooks of the platform are rules of the machine. No part turns them off.
- Verified by: a test where the Git rules are off and a hook refuses nothing, and a test of each other part.

**PJ-05.** When the owner connects a folder, the platform MUST write the record and change no tracked file of the repository.
<!-- id: SRS-PJ-05 | sdd: SDD-3.11 -->

- Behavior: the command proposes the tier, the check command and the specification paths that it finds; the owner confirms each value.
- Behavior: for a folder with no Git, the command proposes tier 0: the mode local, no forge, no base, a local remote name and task files.
- Verified by: a test that compares the tracked files before and after, and a test that connects a folder with no Git.

**PJ-07.** When a session starts in a connected folder, the platform MUST tell the agent the parts that are on and their rules.
<!-- id: SRS-PJ-07 | sdd: SDD-3.12 | gap: #34 -->

- Behavior: the text comes from the record and from the documents of the platform. The instructions of the repository do not hold it.
- Verified by: a test of the session start hook with a record.

**PJ-08.** Each command of the platform MUST run from the platform release.
<!-- id: SRS-PJ-08 | sdd: SDD-14.5 -->

- Behavior: No command, script or hook of the platform is a file of a repository. Each command is a file of the active release and loads its code from that release.
- Observable: The link `current` of the shared folder shows the release that runs. The hook settings name each hook through that link.
- Verified by: the tests of the menu restart, of the stale skill links and of the shell form of the release place; no test lists each command of a release.
- Limits: A command that a person starts from the development checkout runs from that checkout.

**PJ-10.** Where a record names a side folder, the platform MUST read and write the specification of the project in that folder only.
<!-- id: SRS-PJ-10 | sdd: SDD-3.11 -->

- Behavior: this is for a repository that is not ours, a ghost project. The SDD and the TDD are in the side folder, which is the rig folder of the project. The code paths and the test paths of the SDD items are in the checkout. The repository gets no file of the specification.
- Behavior: a command works on the side folder when it runs in the checkout or in the side folder. The control of the specification holds in the side folder. The side folder is the top folder of its own Git repository.
- Behavior: with the tracker `side`, the task files of the project are in the side folder also. The loop and the forge read them there, a fold marks a task done there with one commit of that folder, and the repository gets no task file. The landing of such a project is local: this version opens no pull request for it.
- On failure: a side folder that does not exist, or that is a folder below the top of a repository, stops the command with one line.
- Verified by: a test that compiles a tree from a side folder and a checkout, a test that writes through a command in the checkout, a test of the control in the side folder, and a test that folds a task of the side folder.

**PJ-11.** When the owner asks for the examination of a folder, the record command MUST print each setting with one value and one reason.
<!-- id: SRS-PJ-11 | sdd: SDD-3.14 -->

- Behavior: the settings are each field of a project record and each field of a registry line. The reason names the source of the value: a fact of the repository, a value of a record, or a default of the platform. For a value of a record, the command prints the reason that the record holds (PJ-21).
- Behavior: the command also prints the facts that the owner needs for a decision: the languages of the tracked files, each candidate for the check command with the file that states it, each remote, each branch with its distance to its remote branch, each worktree with its branch, and each worktree where a live agent process works.
- Behavior: the command prints each place of a possible secret: a tracked file with a secret name (GD-40), or a tracked line with the form of a key. It prints the file and the line number, never the text of the line.
- Observable: the command prints a text for a person, or the same data as JSON.
- Limits: the command runs only Git commands that read, and it writes no file. It reads the files of the checkout, not the history.
- Verified by: a test that examines a fixture repository and compares each setting, each reason and each fact; a test with a key in a tracked file that finds the place and not the text.

**PJ-12.** If no fact and no default gives a setting, then the record command MUST print that setting as an open question for the owner.
<!-- id: SRS-PJ-12 | sdd: SDD-3.14 -->

- Behavior: an open setting has no value in the proposal. Where the repository shows candidates, the command prints each candidate with its source. The owner gives the value, or the answer that the project has none.
- Behavior: the check command is open when the repository has no check file of the platform. The test commands that its documents and its build files state are the candidates.
- On failure: a write with no questions stops with the list of the open settings, and the record stays unwritten.
- Verified by: a test with a repository that has tests and no check file; a test of the write with no questions.

**PJ-13.** If a different record holds a clone of the same repository, then the record command MUST name that record before it writes a record.
<!-- id: SRS-PJ-13 | sdd: SDD-3.15 -->

- Behavior: two folders are clones of one repository when they share the first commit or the address of a remote. A fork shares the first commit also, so the command asks and does not decide.
- Behavior: the owner selects one answer: the record moves to this folder (PJ-14), or the two folders are two projects and this folder gets a record with its own name. With the first answer the owner can give the record a new name.
- Behavior: where the folder of the record does not exist, the command says so in the question.
- Behavior: a move changes only the folder and the remote name of the record, and the name where the owner gives one. An option for a different setting in the same command stops the command, and it names the change command.
- On failure: with no answer the command writes nothing.
- Verified by: a test with two clones of one repository, one of them in a record; a test with a fork.

**PJ-14.** When the owner confirms a new value of a setting, the record command MUST write that value and keep each other field of the record.
<!-- id: SRS-PJ-14 | sdd: SDD-3.15 -->

- Behavior: the settings are the fields of PJ-01 and PJ-03, with the name of the project and the folder and the remote name of a repository. The command shows the old value, the new value and the registry line that results, and it names the sync as the next step.
- Behavior: where the folder of a repository changes, the command takes the registry line of the old folder out of the registry, because the sync refuses a line that no record gives.
- Behavior: a record has the schema of the new names where the tree of its folder has the new names, or where the folder has no specification file: a new specification gets the new names (SW-16 of the plugin spec). A change of a record with the old schema of such a folder gives the record the new schema, and it gives each place field its new name.
- On failure: a value that the registry parser refuses stops the command, and the record stays unchanged.
- Verified by: a test that changes the tier and the folder of a record and compares each other field; a test with a wrong value; a test that changes a record with the old schema in a folder with no specification file.

**PJ-21.** A project record MUST hold one reason for each setting that the owner confirmed through the record command.
<!-- id: SRS-PJ-21 | sdd: SDD-3.18 -->

- Behavior: the connect and the change of a record take one reason for each value. Where the owner gives none in a connect, the reason of the examination stays. The record keeps the reason next to its settings, so that the record is the one source of a setting and of its reason.
- Behavior: the registry line holds no reason, and the compiler of the tree does not read the reasons.
- Behavior: the schema, the top document, the list of the repositories and the name of a repository are the form of a record. The owner confirms none of them as a setting, so the examination prints a fixed reason for each of them.
- On failure: a change of a setting with no reason stops the command, and the record stays unchanged.
- Limits: a setting that a person wrote into the record file by hand can have no reason. The examination then prints that the record gives none.
- Verified by: a test that connects a folder and reads a reason for each setting of the record; a test of a change with a reason and with none; a test that compiles the tree of a record with reasons.

## SW. Specification writes
<!-- section: SRS-SW | sys: SYS-PL-09 -->

No agent edits a file of the system requirements, the SDD or the TDD. A command makes each change: it shows the related items, takes one answer for each, examines the form and verifies the whole tree. The owner approved this area on 2026-11-17.

**SW-01.** Where the control is on, an agent MUST NOT write to a file of the system requirements, the SDD or the TDD.
<!-- id: SRS-SW-01 | sdd: SDD-3.4 -->

- Behavior: each other document of the project is free. The record gives the paths of the three levels.
- Verified by: the guard test and the hook test of SW-11 and SW-12.

**SW-05.** While an item has the answer `change` and no later change, the commit hook MUST refuse a commit of the specification.
<!-- id: SRS-SW-05 | sdd: SDD-3.4 -->

- Behavior: `raspy-spec open` lists these items. A `set` of the item, or the answer `same` for it in a later proposal, closes it. Each checkout has its own list, so that an open item of one session does not stop a session in a second worktree.
- Verified by: a test with one open item, and a test with a second worktree.

**SW-11.** When a commit changes a specification file, the commit hook MUST refuse a content that no command recorded.
<!-- id: SRS-SW-11 | sdd: SDD-3.4 -->

- Behavior: the hook compares the hash of each staged specification file with the records.
- Verified by: a test with a direct edit and with a command edit.

**SW-12.** The harness guard MUST refuse a direct write of an agent to a specification file, and name the command to use.
<!-- id: SRS-SW-12 | sdd: SDD-3.4 -->

- Behavior: the guard examines the edit tools and the shell commands that write a file.
- Behavior: the guard refuses a shell write only to a specification file of the checkout. A file with the same name in a different folder, for example a template, is free.
- Verified by: the guard tests of each harness.

**SW-13.** Where the owner confirms a hand edit in a terminal, the commit hook MUST accept it when the form and the tree hold.
<!-- id: SRS-SW-13 | sdd: SDD-3.4 -->

- Behavior: `raspy-spec accept` runs only in a terminal. It records the present content as the edit of the owner, after the checks of SW-06 and SW-07 for each changed item.
- Verified by: a test with a terminal and with none.

## RL. Release and machine
<!-- section: SRS-RL | sys: SYS-PL-12 -->

This area says where the platform is on a machine and how a version of it starts to run. One install serves the owner and each agent user of the machine, so the platform is in one shared folder, and each command, hook and skill runs from the one release that the owner activated. A release is the files of one commit: a copy of a working tree, or a release that a person edits in place, can run code that no commit records, so the release command builds from a commit and reports each difference. The owner uses one menu command for daily work, and the menu gives the terminal to the command that owns each job. The diagnostic command only reads, and the menu uses its report as the health gate before it starts a team or opens panels. The check command proves the platform offline, with no account and no paid service of the machine.

The reasons:

- RL-01: What runs is exactly what the commit holds; a copy of a working tree can hold a change that no commit records.
- RL-02: Each user of the machine runs the platform through this one link.
- RL-05: A release that no longer agrees with its commit is a copy of a dirty tree or was edited in place.
- RL-07: Only the owner of a release writes in it; the checks of the root user refuse a release that a group can write.
- RL-09: With one mirror, each user verifies against the same repository.
- RL-10: One install serves the owner and each agent user of the machine, so it cannot be in the home folder of one user.
- RL-11: The tests and a second machine move the places in this way.
- RL-13: A health gate that changes the machine cannot be run at each moment without risk.
- RL-17: The skills that an agent gets are those of the install, not those of the branch that the checkout has at that moment.
- RL-18: A link into a different release keeps an agent on skills that the active release replaced.
- RL-20: The checks protect the shared OpenRig install and the workspace that the menu depends on.
- RL-22: Each OpenRig seat inherits the environment of the terminal server, so an override there reaches each new seat.
- RL-23: The classifier runs under one small monthly limit.
- RL-27: The regression suite is offline.
- RL-28: The tests need the isolation that the check command gives, so the report comes from the same command.
- RL-29: An active release is an archive of a commit and not a repository.
- RL-30: One command is sufficient for daily work, and each tool keeps its own interface.
- RL-31: The command that owns a job does that job; the menu adds no second way.
- RL-37: A menu that stays open across an update runs the old code, and its layout rules conflict with the new rules.
- RL-38: A command that the menu starts sees what a plain terminal gives.
- RL-41: The diagnostic command is the one health gate before a team starts.
- RL-42: OpenRig writes files into the folder of a seat; in a repository they show in the Git status.
- RL-43: The record stays correct when the checkout gets a new name.
- RL-44: One space for each team prevents a new space for each open of a seat.
- RL-46: OpenRig launches again only a seat whose terminal is gone.
- RL-47: The land of a goal is the step of the owner.
- RL-49: No command of the platform starts a role alone: the role command needs the login folder that the launcher of the server gives.
- RL-50: A machine with no launcher cannot start a role, so the entry is not shown.
- PJ-08: A repository does not depend on the platform, and the platform needs no file inside a repository.

**RL-10.** The platform MUST keep its releases and its runtimes in one shared folder outside the home folder of each user.
<!-- id: SRS-RL-10 | sdd: SDD-14.4 -->

- Behavior: The machine layer names the shared folder with `RASPY_MACHINE_SHARE` or with its line in `/etc/raspy/machine`; the tools have no default and name no machine. The folder holds the releases, the link `current`, the pinned Pi runtime and the OpenRig runtime; the checkout of the owner is for development only. With no shared folder, the machine has no machine layer.
- Verified by: a test with no variable and no file, a test of the file, and a test where a variable wins over the file.

**RL-11.** Where an environment variable names a place of the platform, each command MUST use that place and not the default.
<!-- id: SRS-RL-11 | sdd: SDD-14.4 -->

- Behavior: The variables are `RASPY_MACHINE_SHARE`, `RASPY_MACHINE_HOME`, `RASPY_MACHINE_CHECKOUT`, `RASPY_RIGS` and `RASPY_SEAT_BIN`. They name the shared folder, the active release, the checkout, the rig folders and the seat programs.
- Verified by: a test that sets each of the first three variables and reads the places.

**RL-12.** Where the folder of the seat programs exists, the platform MUST put it first in the command path of the OpenRig daemon.
<!-- id: SRS-RL-12 | sdd: SDD-14.4 -->

- Behavior: The seat programs start a seat through the launcher, on a resolved account. Each seat inherits the command path of the daemon; no other command path holds these programs.
- Verified by: a test with a folder that exists and a test with a folder that does not exist.

## MA. Machine
<!-- section: SRS-MA | sys: SYS-PL-14 -->

**MA-44.** The bootstrap MUST render the hook settings of the active release into the managed settings of Claude Code.
<!-- id: SRS-MA-44 | sdd: SDD-14.27 -->

- Behavior: The bootstrap replaces the default of the platform folder with the fixed install path and writes the result as one managed settings file.
- Observable: The hooks apply to each user and each Claude Code session of the server, also a session that a desktop app opens over SSH.
- Verified by: The check `the platform's hooks apply to every user, and only root can change them`.

**MA-45.** If the rendered hook settings do not name the fixed install path, then the bootstrap MUST keep the managed settings as they were.
<!-- id: SRS-MA-45 | sdd: SDD-14.27 -->

- On failure: One line on the error output.
- Verified by: No test.

**MA-46.** The managed settings of Claude Code MUST be files that only root can change.
<!-- id: SRS-MA-46 | sdd: SDD-14.27 -->

- Verified by: The check `the platform's hooks apply to every user, and only root can change them`.

**MA-47.** The server MUST name its owner in a file that each user can read and only root can write.
<!-- id: SRS-MA-47 | sdd: SDD-14.27 -->

- Behavior: The session length hook reads the file to let the sessions of the owner through.
- Verified by: The check `the session-length limit leaves the owner's own sessions alone`.

**MA-48.** Where a role has a role file in the active release, the owner home MUST hold a Claude Code agent link to that file.
<!-- id: SRS-MA-48 | sdd: SDD-14.28 -->

- Behavior: The link lets the owner start a main session in a role with `claude --agent` and the role name. The link goes through the link `current`. The install of the guardrails for the owner makes the links.
- Observable: The status of the guardrails lists each agent link that is missing or wrong. The environment doctor lists each broken agent link and each role with no link.
- On failure: A file or a link of another origin with the name of the link stays, and the install reports it.
- Verified by: Guardrails tests of a new owner home, of a home with a file and a link of its own and a link of a removed role, and of a role home. A doctor test with a missing and a broken link.
- Limits: Only a role with a role file gets a link. A role home gets no agent links. The install removes only a platform link to a role file that is gone.

**MA-49.** The server MUST give one model file that each user reads and only root can change.
<!-- id: SRS-MA-49 | sdd: SDD-14.27 -->

- Behavior: The source of the file is in the machine layer. A user file overrides single lines for that user.
- Verified by: The checks `the model file is root's, readable by all` and `resolves judgment-max as the owner does` for each agent user.
