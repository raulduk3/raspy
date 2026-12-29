# Software Requirements Specification

What the plugin sessions must do, stated as requirements a reader can verify.

## Document control

| Field               | Value |
| ------------------- | ----- |
| Product             | sessions, a plugin of raspy |
| Scope               | The session index, the session titles, the account registry and its usage record, the catalog of the projects and the menu `ai`. The chapter SY holds the system requirements. Each other section holds the requirements of one area and names one system requirement as its owner. |
| Authority           | This document decides what the plugin does in its areas. Where code and this document disagree, one is wrong; say which. |
| Companion documents | [SDD.md](SDD.md) states how each requirement is met; `sdd: none` marks an item with no SDD item in this plugin. |
| Change control      | A change edits the exact lines. Git records the change. |

## Normative language

- "must" states a requirement.
- "must not" states a prohibition.

## Conventions

- Each requirement is one sentence on a `**XX-nn.**` line.
- A trace comment follows it: `<!-- id: SRS-XX-nn | sdd: SDD-x.y or none | status: ... -->`.
- The items keep the identifiers and the text that they had before the plugin was made. A number that is absent is an item of the machine that installs the plugin, or of a different plugin.
- In an item, "the platform" is the plugins of raspy together with the machine that installs them. An item can name a part of the machine; the plugin does not hold that part.
- Status is `implemented`, `pending:#N` or `deviation:#N`. The task files that `#N` names are not in this repository.

## SY. System requirements

The plugin keeps the sessions of the agents of one machine findable, and starts each session on an account that the owner permits. Each requirement of this chapter says one thing that the platform is for. Each section below names one of them as its owner.

**PL-01.** The platform MUST keep Git as the one record of the work of each project.
<!-- id: SYS-PL-01 -->

**PL-05.** The platform MUST start each agent session with one account that the owner permits.
<!-- id: SYS-PL-05 -->

**PL-06.** The platform MUST make each session of each client findable through one index and one title format.
<!-- id: SYS-PL-06 -->

**PL-07.** The platform MUST give each role its identity, its memory and its history in each conversation.
<!-- id: SYS-PL-07 -->

**PL-08.** The platform MUST let the owner run a team of agents on one goal of one project.
<!-- id: SYS-PL-08 -->

**PL-10.** The platform MUST keep the settings of each project in one record outside its repository.
<!-- id: SYS-PL-10 -->

**PL-11.** The platform MUST give each agent the same working method in each client.
<!-- id: SYS-PL-11 -->

**PL-12.** The platform MUST run each command from one release that the owner activated.
<!-- id: SYS-PL-12 -->

**PL-13.** The platform MUST NOT replace the native session format or the native sign-in of a client.
<!-- id: SYS-PL-13 -->

## SC. Source control
<!-- section: SRS-SC | sys: SYS-PL-01 -->

This area gives each repository one source control tier and one line of settings in the registry of the machine. The tier sets the refs, the checkouts, the land and the forge use for each agent and each interface, because an inventory of 2026-11-06 found six kinds of repository, seven worktree and branch schemes and four paths from an idea to code on one machine. The loop then moves one goal on one branch: workers commit in a fixed pool of detached slots, a fold adds one squash commit for each task, and the land follows the tier. Few refs and few checkouts make agent work faster, and they keep Git as the one record of the work. The area also holds the commands around the loop: the tidy, the command that makes a new repository from the templates, the project catalog and the workspace command. The owner uses these commands in a terminal, and agents and the team use them on the word of the owner.

The reasons:

- SC-37: Two repositories with one folder name stay distinct, and a linked worktree belongs to its real repository.
- SC-44: One goal is one branch and one logical change.
- SC-45: One open goal for each repository gives one dispatcher.
- SC-91: The catalog adds no task database and no second source: its projects are the repositories that the loop uses.
- SC-94: The project of a session is not guessed from an old folder name.
- SC-95: The bridge runs no shell text and no free argument, and no bridge command merges, folds, pushes or cleans.
- SC-96: The projection gives the team tool a view of the projects; it puts no file of the team tool into a company repository, and the receipt is no permission to remove data of the user.
- SC-03: An inventory found that one goal with N tasks made up to 3 + N branch refs; few refs make agent work faster.
- SC-30: Tier 1 is a solo trunk: the work is on `main`, with no ref.

**SC-03.** A goal MUST make at most one branch ref.
<!-- id: SRS-SC-03 | sdd: SDD-4.5 | gap: #13 -->

- Behavior: The goal branch holds the specification commits, each fold and the land. A worker commits on a detached head and makes no branch.
- Observable: `git for-each-ref` shows one new ref for each open goal.
- Verified by: A loop test that starts a goal, runs workers in slots and finds no branch of a worker.

**SC-30.** Where a repository has tier 1, a goal MUST NOT make a branch ref.
<!-- id: SRS-SC-30 | sdd: SDD-4.5 -->

- Behavior: The work of a tier 1 goal is on the base branch.
- Verified by: A loop test that counts the refs of a tier 1 goal from the start to the land. No test does this today.

**SC-37.** The platform MUST treat each linked worktree and each symbolic link of a checkout as the same repository.
<!-- id: SRS-SC-37 | sdd: SDD-4.21 -->

- Behavior: The identity of a repository is its common Git folder, with each link resolved. A folder name and a remote address do not identify a repository.
- Observable: The tier record, the loop and the catalog give the same repository for each such path.
- Verified by: Tests with a linked worktree and a symbolic link in the registry line, and a catalog test with two repositories of one folder name.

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

**SC-94.** The catalog MUST list the indexed sessions of a project by the repository of their working folder.
<!-- id: SRS-SC-94 | sdd: SDD-4.22 -->

- Behavior: The list reads the session index only: it starts no scan and makes no index. A session whose folder is gone is listed as not assigned, not as a project of its old name.
- Verified by: Tests with sessions in a checkout, in a linked worktree, in a second repository and in a folder that is gone.
- Limits: The list has 20 rows by default and 200 at most, newest first, with the total count.

**SC-95.** The workspace command MUST pass only a listed verb and validated arguments to the loop.
<!-- id: SRS-SC-95 | sdd: SDD-4.23 -->

- Behavior: The verbs are status, plan, start, go, pause and collect. The start takes one goal branch name, and only the go verb takes the words only or skip with task numbers.
- Observable: With the dry run option the command prints the loop command and the registry, and it starts nothing.
- On failure: A different verb, a different argument and a project with no registry line are refused with exit code 2.
- Verified by: A workspace test with a fold verb, with an argument that holds a shell command, and with a dry run.

**SC-96.** When the user asks for a projection, the workspace command MUST write one project catalog for the team tool outside each Git repository.
<!-- id: SRS-SC-96 | sdd: SDD-4.24 -->

- Behavior: The projection has one catalog file and one folder for each project, with a manifest and a pointer to the checkout. A receipt records the hash of each file that the command wrote.
- On failure: A target inside a Git repository, a symbolic link, and a file that the receipt does not own or that a person changed stop the command before it writes a file.
- Verified by: Tests that run the projection two times, with a file of the user, with a changed file and with a symbolic link.
- Limits: The command removes no file, also not for a project that left the catalog. It does not configure or start the team tool.

## TM. Teams
<!-- section: SRS-TM | sys: SYS-PL-08 -->

a team, called a rig, is a set of agent seats that work together on one goal of one project. the owner gives a project a team with a named shape, starts it from a team folder outside the repository, and adds or removes worker seats one worktree at a time. the seats run under OpenRig, which the platform pins and starts only through its own launcher, so that a seat starts on the word of the owner, on a permitted account, and writes no file of OpenRig into a shared repository. the area also holds the limits and the identity of a worker process, because they decide how many workers of a team run and when one stops.

The reasons:

- TM-18: Two accounts on one runtime do not collide on one rig, and an account that is out of quota or not verified starts no seat.
- TM-19: OpenRig refuses the home field, and no authentication material goes into a specification or a project file.

**TM-18.** Where the owner names an account for a seat, the launcher MUST start the seat only if the account resolver accepts that account.
<!-- id: SRS-TM-18 | sdd: SDD-8.7 -->

- Behavior: The launcher asks the resolver of the account registry before it reads the rig inventory or writes a file; the resolver uses the named account or refuses it (AC-07). The rig of an account has a name of its own, `development-<runtime>-<account>`.
- On failure: The command exits with status 2 and prints the reason of the resolver, for example that the account is not signed in or is exhausted. A configuration file of the folder that overrides the authentication or the provider also stops the command, with the name of the file (AC-22).
- Verified by: Tests with an account that is not signed in, an exhausted account, a folder whose settings override the provider, a wrong provider, an accepted account and a reused rig of an account.
- Limits: An account of a different provider than the runtime is refused as an argument fault. With no account, the seat uses the default home of its client.

**TM-19.** A team specification that the platform writes MUST NOT name a credential or the home folder of an account.
<!-- id: SRS-TM-19 | sdd: SDD-8.7 -->

- Behavior: The account reaches the seat through the seat launcher of the machine at the start of the seat. A generated specification is a private file in the state folder of the platform, outside each repository.
- Verified by: Tests that read each generated specification and each worker fragment and find no home field.

**TM-20.** When a seat starts on a named account, the launcher MUST record the account of that seat for the usage report.
<!-- id: SRS-TM-20 | sdd: SDD-8.7 -->

- Behavior: The record is one entry for each seat session. A Pi worker seat is recorded on the OpenRouter key.
- Observable: The usage command adds a newer quota reading of a Claude seat to the reading of that account (AC-61).
- On failure: When the record cannot be written, the launcher prints one line and the seat stays.
- Verified by: Tests that add a worker seat with an account and a Pi worker seat and read the record.
- Limits: The usage command adds no reading of a seat on a different client.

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
- AC-36: Only the word of the owner says whose credential it is, and the status does not show more than that.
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

**AC-01.** The account registry MUST hold one entry for each account with its name, provider, kind and clients.
<!-- id: SRS-AC-01 | sdd: SDD-9.1 -->

- Behavior: An entry can also hold the default mark, the expected identity, the quota source, the billing of a client, the bound folders and a service name. The kinds are subscription, API key, OAuth and local.
- Observable: `ai-account list` prints one line for each entry.
- On failure: A registry with an unknown kind, an unknown client, one name two times, two defaults for one provider or an unsupported version is refused. The command prints the reason and exits with 2.
- Verified by: A test that loads the template, a test that adds one entry and resolves to it, and a test that loads a bound entry with wrong folders.
- Limits: While the machine has no registry of its own, the commands read the template of the repository.

**AC-02.** The account registry MUST NOT hold a credential.
<!-- id: SRS-AC-02 | sdd: SDD-9.1 -->

- Behavior: The load refuses an entry that has a field whose name holds a word such as token, secret, password, refresh or access.
- On failure: The command prints the name of the account and of the field and exits with 2.
- Verified by: A test that loads a registry with a field named as a refresh token.

**AC-03.** When the template is merged into the registry of the machine, the merge MUST keep each identity recorded at sign-in.
<!-- id: SRS-AC-03 | sdd: SDD-9.1 -->

- Behavior: The template decides which accounts exist and how each one is described. An account that had an older name keeps its recorded identity below the new name.
- Verified by: A test that merges the template over a copy with a recorded identity, and a test that merges over a copy with no billing.
- Limits: The installer that starts the merge is not a part of this repository.

**AC-04.** While the work folder is bound to accounts, the resolver MUST choose only among those accounts for a launch that names no account.
<!-- id: SRS-AC-04 | sdd: SDD-9.2 -->

- Behavior: A folder is bound when it is one of the folders of an entry or is inside one, by its real path. A choice by folder is not a rotation.
- On failure: With no eligible bound account the launch is refused. The resolver does not use an account that is not bound.
- Verified by: A test that resolves in a bound folder with and without a verified credential of the bound account.

**AC-05.** The resolver MUST NOT choose an account that is bound to folders for a launch outside those folders that names no account.
<!-- id: SRS-AC-05 | sdd: SDD-9.2 -->

- Behavior: A bound account is not a default account. A registry that marks a bound account as default, or gives it a folder that is not absolute, is refused.
- Verified by: A test that resolves outside the bound folder, and a test that loads the wrong entries.

**AC-06.** Where a launch names a model account, the resolver MUST accept that account in each folder.
<!-- id: SRS-AC-06 | sdd: SDD-9.2 -->

- Behavior: Model accounts are the accounts of the model providers and of the local model. A named GitHub login stays bound: outside its folders, and inside the folders of a different login, the launch is refused.
- Verified by: A test that names a bound model account outside its folder and an unbound one inside it, and a test that names each GitHub login in the folder of the other.

**AC-07.** When a launch names an account, the resolver MUST use that account or refuse the launch with the reason.
<!-- id: SRS-AC-07 | sdd: SDD-9.3, SDD-9.5, SDD-8.7 -->

- Behavior: The name comes from the launch (`--account`) or from the selection of the owner. The resolver does not replace a named account with a different account.
- Observable: `ai-account resolve` prints the account. A refusal goes to the error output with exit 2.
- On failure: An unknown name, an account that does not serve the client, an account with no verified credential and an exhausted account each give a refusal that names the state.
- Verified by: A test that names an account with a credential, with no credential and with no quota left.

**AC-08.** When a launch names no account, the resolver MUST choose the eligible account with the most remaining observed quota.
<!-- id: SRS-AC-08 | sdd: SDD-9.3 -->

- Behavior: With equal remainders the default account of the provider goes first. The choice applies to a new session; a running session keeps its account.
- Observable: The result gives the account, the reason, the usage line and each candidate with its state.
- Verified by: A test with two accounts and two usage readings.

**AC-09.** The resolver MUST rank an account with unknown quota below each eligible account with a known remainder.
<!-- id: SRS-AC-09 | sdd: SDD-9.3, SDD-9.18 -->

- Behavior: Unknown quota is not zero and is not exhausted. Where no eligible account has a known remainder, the default account goes first.
- Verified by: A test with one known and one unknown account, a test with no reading, and a test with a window whose reset time passed.

**AC-10.** The resolver MUST choose only an account that has a verified credential and is not exhausted.
<!-- id: SRS-AC-10 | sdd: SDD-9.3 -->

- Behavior: An account is exhausted when its remaining observed quota is zero. The local model needs no credential.
- Verified by: A test with a credential that is not verified, a test with a full window, and a test of the local model.

**AC-11.** If no account is eligible, then the resolver MUST refuse the launch and name the state of each candidate.
<!-- id: SRS-AC-11 | sdd: SDD-9.3, SDD-9.4 -->

- Behavior: Where the caller names who launches, the same line goes to the rotation record.
- Observable: The message holds each account with its state and its usage line.
- Verified by: A test with no credential in the store.

**AC-12.** Each pair of account and client MUST have one billing: subscription, metered, free or none.
<!-- id: SRS-AC-12 | sdd: SDD-9.3 -->

- Behavior: The billing comes from the kind of the account unless the entry names a different billing for that client. A subscription account that runs through a second harness can be metered.
- Observable: `ai-account options` and the status table show the billing of each pair.
- Verified by: A test that reads the billing of each pair, and a test of the status rows of the service keys.

**AC-13.** When a launch names no account, the resolver MUST choose only among accounts with the billing of the default account.
<!-- id: SRS-AC-13 | sdd: SDD-9.3 -->

- Behavior: The resolver does not replace a subscription with an API key.
- Verified by: A test with an exhausted subscription and a ready API key, and a test with two subscriptions.

**AC-14.** The resolver MUST NOT choose a metered option for a launch that names no account.
<!-- id: SRS-AC-14 | sdd: SDD-9.3 -->

- Behavior: Where each option of a provider and client is metered, the launch is refused. The message tells the owner to name the account and to confirm it.
- Verified by: A test with a metered harness on a subscription account, with and without the confirmation.

**AC-15.** If a launch names a metered option with no confirmation for that launch, then the resolver MUST refuse the launch.
<!-- id: SRS-AC-15 | sdd: SDD-9.3 -->

- Behavior: The confirmation is the option `--metered-ok`. It applies to one launch.
- Verified by: A test that names a metered option without and with the confirmation.

**AC-16.** When the chosen account differs from the last account for that provider and client, the resolver MUST write the change to the rotation record.
<!-- id: SRS-AC-16 | sdd: SDD-9.4 -->

- Behavior: The line holds the time, the provider, the client, the two accounts and the reason. Where the caller names who launches, the line also holds that name. A choice of a bound account is not recorded.
- Verified by: A test that exhausts the last account and resolves again, and a test of the place of the two records.
- Limits: Only the resolver that runs as root can write the record and the last choice. A resolve of a user reads them and records nothing.

<!-- retired: SRS-AC-17 -->

**AC-18.** The resolver MUST repeat from its records only a name that the account registry holds.
<!-- id: SRS-AC-18 | sdd: SDD-9.4 -->

- Behavior: A last choice that is not an account name of the registry is ignored. From a usage reading, only a plain window name is repeated.
- Verified by: A test that plants a link to a secret as the last choice, and a test with a window name and an account name that hold other text.

**AC-19.** When the owner selects an account for a provider, each later launch of that user MUST use that account or fail.
<!-- id: SRS-AC-19 | sdd: SDD-9.5 -->

- Behavior: `ai-account select` saves one name for each provider, and `--clear` removes one name or all names. An account that one launch names, and the account of the Claude session that starts the launch (AC-63), win over the selection.
- Observable: `ai-account selected` prints the account and the reason.
- On failure: A selection of an account with no verified credential is refused and nothing is saved.
- Verified by: Tests that select an account with less quota, exhaust it, name a different account for one launch, clear the selection and select an account with no credential.

**AC-63.** When a Claude session starts a launch that names no account, the launch MUST use the Claude account of that session or fail.
<!-- id: SRS-AC-63 | sdd: SDD-9.5 -->

- Behavior: The account of the session is the Claude account of the registry whose expected identity or verified sign-in identity is the email that Claude Code gives the session. A desktop session gives the email of its desktop environment.
- Behavior: An email that no account has, an unverified sign-in and a provider other than Anthropic name no account, and the launch resolves as before.
- Observable: `ai-account session` prints the account of the session, and `ai-account selected` gives the reason. `ai-account run` gives the account to the launcher as a name.
- On failure: An account of the session that cannot serve the launch is not substituted, and the command exits with 2.
- Verified by: Tests that set the email of a session and resolve with and without a selection, a named account, an exhausted account, an unknown email and an unverified sign-in, and a test of the run command with a stand-in launcher.

**AC-20.** If the selection record is unreadable, then the account command MUST refuse the launch.
<!-- id: SRS-AC-20 | sdd: SDD-9.5 -->

- On failure: The command prints the reason and exits with 2.
- Verified by: A test that writes text that is no JSON into the selection record.

**AC-21.** If the environment of a launch holds a provider setting that overrides the account, then the account command MUST refuse to start the session.
<!-- id: SRS-AC-21 | sdd: SDD-9.6 -->

- Behavior: The settings are the key, token and address variables of the providers. The message names the variables and gives no value.
- Behavior: An address variable whose value is the default address of its provider is no override. A Claude desktop session sets the default Anthropic address, and the run command does not give it to the launcher.
- Observable: `ai-account run` exits with 2.
- Verified by: A test that sets one such variable and starts the run command, and a test with the default Anthropic address, a different address and an address that starts with the default.

**AC-22.** If a configuration file of the project or of the client overrides authentication or the provider, then the launch MUST be refused.
<!-- id: SRS-AC-22 | sdd: SDD-9.6, SDD-8.7 -->

- Behavior: The check reads the client settings files of the work folder and of each folder above it. The refusal names the file and gives no value.
- Observable: `ai-account run` and `ol-workspace --account` exit with 2 and print the name of the file.
- Verified by: A test that starts the run command, and a test that starts a seat, each in a folder with a settings file that sets a provider address.

**AC-23.** When the owner starts a session with the account command, the command MUST give the launcher the account and the model as names only.
<!-- id: SRS-AC-23 | sdd: SDD-9.6 -->

- Behavior: `ai-account run` starts Claude Code or Codex through the launcher. With no model named, it takes the model for judgment and prose from the model file.
- On failure: With no model in the model file, or with a client that is not Claude Code or Codex, the command exits with 2.
- Verified by: A test that starts the run command with a stand-in launcher and reads its arguments and environment.

**AC-25.** A change of the credential store MUST require the password of the owner.
<!-- id: SRS-AC-25 | sdd: SDD-9.7 -->

- Behavior: Sign-in and sign-out run only through the entry point that asks for the password. The check and the usage reading need no password.
- On failure: A sign-in or sign-out request to the entry point with no password is refused and the store does not change.
- Verified by: A test that sends both requests to each entry point as root, and a test that reads the commands that the sign-in command starts.

**AC-36.** Where the provider cannot name the identity of a working credential, the status MUST show the credential as not checked.
<!-- id: SRS-AC-36 | sdd: SDD-9.7 -->

- Behavior: The owner types the address that he signed in with. The credential is usable, and the status says that only the owner confirmed it.
- Verified by: A test with a token that works and names no account, and tests of the address prompt.

**AC-37.** The status command MUST show for each account and client the identity, the verified state, the billing and the quota with its age.
<!-- id: SRS-AC-37 | sdd: SDD-9.7 -->

- Behavior: `ai-account status` prints the table, and `--json` gives the rows. The sign-in command `ol-login`, which is not in this copy, prints the same table and signs in the row that the owner chooses.
- Verified by: A test that reads the table for a verified account with a usage reading.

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

**AC-57.** The usage view MUST show an account with no reading as unknown, not as zero.
<!-- id: SRS-AC-57 | sdd: SDD-9.18, SDD-9.20 -->

- Observable: The row has the state quota unknown, no remaining percent and the summary unknown.
- Verified by: A test of an account with a credential and no reading.

**AC-58.** The remaining quota of an account MUST be the percent left in its tightest window whose reset time is in the future.
<!-- id: SRS-AC-58 | sdd: SDD-9.18 -->

- Behavior: A window whose reset time passed is dropped. With no window, the credits count as the share of the limit that is left.
- Verified by: A test with a window past its reset, a test with a full and a part-used window, and a test with credits.

**AC-59.** If a usage reading holds a value that is not a plain number in range, then the platform MUST read that part as unknown.
<!-- id: SRS-AC-59 | sdd: SDD-9.18 -->

- Behavior: A window with such a value is dropped, and a capture time in the future is left out. The commands do not stop on such a reading.
- Verified by: A test with readings that hold text, very large numbers, a deep structure and a future time.

**AC-60.** The platform MUST read a usage reading only from an ordinary file with one name and a limited size.
<!-- id: SRS-AC-60 | sdd: SDD-9.18 -->

- Behavior: A link, a pipe, a device, a file with a second name and a large file each read as no reading, and the reader does not wait. A reading that root writes replaces the name and follows no link.
- Verified by: Tests that plant a link, a pipe, a second name and a large file in the usage folder.

**AC-61.** When the usage command runs, a newer reading of an OpenRig Claude seat MUST join the reading of the account of that seat.
<!-- id: SRS-AC-61 | sdd: SDD-9.20 -->

- Behavior: The seat launcher records the account of each seat. A seat reading older than the record changes nothing, and a Codex seat gives no reading.
- Verified by: A test with one Claude seat and one Codex seat, then with a newer record.

**AC-62.** The usage view MUST give each account one state: unverified, quota unknown, exhausted or ready.
<!-- id: SRS-AC-62 | sdd: SDD-9.20 -->

- Behavior: `ai-usage` prints a table with the last five lines of the rotation record, and `--json` gives the rows with the windows, the age and the source of each reading. An account with no quota source is left out unless it is a subscription.
- Verified by: A test with a full and a part-used account, and a test of the table with one line in the rotation record.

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

**SE-01.** The session index MUST hold one record for each session that a scan finds in a native store of a supported client.
<!-- id: SRS-SE-01 | sdd: SDD-10.2, SDD-10.3 -->

- Actor: The owner, with the scan command of the index.
- Behavior: The supported clients are Claude Code, Codex and Pi. A record holds the native identifier, the working directory, the title, the branch, the time of the last change and the locators of the native files. A record of a Codex thread also says if a subagent made the thread. A Codex home with no state database gives one record for each identifier of its rollout files; an active file wins over an archived file.
- Observable: `ai-session list --json` shows the records and the last state of each source.
- Verified by: A scan of temporary native stores of each client, and a second scan after the owner deleted the records.
- Limits: One scan reads at most 100000 records from one source; the limit option changes this number.

**SE-02.** The session index MUST NOT write to a native store of a client.
<!-- id: SRS-SE-02 | sdd: SDD-10.2 | sys: SYS-PL-13 -->

- Behavior: A scan, a title, a handoff and a conversation link change only the state of the index.
- Observable: The bytes of each native store are the same before and after each command of the index.
- Verified by: A digest of the native folders before and after a scan, a title write and a bind.

**SE-03.** Each adapter MUST NOT copy a message body, a prompt or the content of a request into a session record.
<!-- id: SRS-SE-03 | sdd: SDD-10.2 -->

- Behavior: An adapter copies only single values; a nested object in a title field or a path field becomes empty. The same rule applies to a conversation record and to its references.
- Verified by: A search for planted body text in each record file after a scan of Codex and Claude Code stores. No test covers the Pi limit.
- Limits: The record of a Pi session also holds the first 200 characters of its first prompt, with credentials masked; the transcript reader adds them as a derived title.

**SE-04.** A session identifier MUST name the client and a digest of the native store and the native identifier.
<!-- id: SRS-SE-04 | sdd: SDD-10.1 -->

- Observable: One native identifier in two native homes gives two records.
- On failure: A command refuses an identifier that does not have this form, with exit status 1.
- Verified by: A fixture with one native identifier in the default Codex home and in an account home, and a show of a path as an identifier.

**SE-05.** When a complete scan of a source does not find a recorded session, the session index MUST mark that session as stale.
<!-- id: SRS-SE-05 | sdd: SDD-10.3 -->

- Behavior: A Claude Code record whose index names an absent transcript is also stale. The status is `unknown` where no native evidence says more.
- Observable: The status field of the record in `ai-session list`.
- Verified by: Scans with a removed session and with an absent transcript.

**SE-06.** If a scan cannot read a source in full, then the session index MUST NOT mark a session of that source as stale.
<!-- id: SRS-SE-06 | sdd: SDD-10.2, SDD-10.3 -->

- Behavior: The scan report gives each source one state: `ok`, `truncated`, `error` or `unavailable`. A native store that an earlier scan found and that is absent now is `unavailable`.
- On failure: One source with an error does not stop the scan of the other sources.
- Verified by: Scans with a source that raises an error, with a limit of one record and with a moved native home.

**SE-07.** When the caller gives no limit, the session list MUST show at most 20 sessions.
<!-- id: SRS-SE-07 | sdd: SDD-10.4 -->

- Behavior: The newest session is first, and `--runtime` and `--owner` select a part of the list. `--limit 0` asks for all matches.
- Observable: The JSON output gives the total and a flag for more matches; the text output prints one line with the two counts.
- On failure: A negative limit is refused.
- Verified by: A list of 32 sessions with no limit, with limit 0 and with a search. No test covers the rank option.
- Limits: With `--jev-rank` and a search, the classifier orders the first 30 matches; a failure of the classifier leaves the order as it is.

**SE-08.** The session search MUST match only the title, the native identifier, the working directory and the owner of a session.
<!-- id: SRS-SE-08 | sdd: SDD-10.4 -->

- Behavior: The match ignores the case of the letters. The search does not read the text of a transcript.
- Verified by: A search for a planted body text that gives no match.

**SE-09.** A title that the owner sets in the session index MUST NOT change the title in the native client.
<!-- id: SRS-SE-09 | sdd: SDD-10.4 | sys: SYS-PL-13 -->

- Actor: The owner or an agent, with `ai-session title`.
- Behavior: The index keeps a display title of at most 200 characters beside the last native title that a scan found.
- Observable: `ai-session show --json` prints the two titles.
- Verified by: A digest of the native folders before and after a title write.

**SE-10.** When a scan runs again, the session index MUST keep the title, the handoff, the conversation link and the launch facts that a record holds.
<!-- id: SRS-SE-10 | sdd: SDD-10.3, SDD-10.9 -->

- Behavior: The scan also keeps them on a record that it marks as stale. A change that a second process makes during the scan is not lost.
- Verified by: A scan after a title write and a handoff import, and a scan with a title write between its two steps.

**SE-11.** If a write names a revision that is not the current revision of the record, then the session index MUST refuse the write.
<!-- id: SRS-SE-11 | sdd: SDD-10.1, SDD-10.4 -->

- Behavior: Each write adds one to the revision of the record. A handoff import and a conversation bind need `--expect-revision`; a title write can give it.
- Observable: The command prints a conflict line and exits with status 3.
- Verified by: A handoff import with an old revision.

**SE-12.** When the owner imports a handoff text for a session, the session index MUST keep that text and show it with the session.
<!-- id: SRS-SE-12 | sdd: SDD-10.1, SDD-10.4 -->

- Actor: The owner or an agent, with `ai-session handoff`.
- Behavior: The text comes from a file or from standard input. With no import, the command prints the kept text, or exits with status 1 when none exists.
- On failure: A larger text is refused with exit status 1.
- Verified by: An import, a scan and a show; an import of 70000 characters.
- Limits: A handoff text has at most 65536 bytes.

**SE-13.** While two processes write one session record, the session index MUST keep each write.
<!-- id: SRS-SE-13 | sdd: SDD-10.1 -->

- Behavior: A writer holds a lock for the session and replaces the record in one step. A reader does not read a partial file.
- Observable: The revision is equal to the count of the writes, and each change adds one event that no later write changes.
- Verified by: Four processes with 25 writes each, and a writer that stops before it publishes an event.

**SE-14.** The session index MUST NOT give a user outside the group of the owner access to its files.
<!-- id: SRS-SE-14 | sdd: SDD-10.1 -->

- Behavior: The folders and the files have no permission for other users. The group of the owner can read, so that a read grant of the owner has an effect.
- Verified by: The permission bits of a handoff file after an import.

**SE-15.** The session export MUST NOT write to the session index or to a native store.
<!-- id: SRS-SE-15 | sdd: SDD-10.5 -->

- Actor: An agent in its own home, with `ai-session export`.
- Behavior: The command prints one JSON line for each session of one home. It adds the readable text only for a transcript that changed since the time of `--since`.
- Verified by: An export that leaves no state folder.

**SE-16.** When the owner ingests the export of an agent, the session index MUST record those sessions with that agent as the owner.
<!-- id: SRS-SE-16 | sdd: SDD-10.5 -->

- Actor: The owner, with `ai-session ingest --owner`.
- Behavior: A complete export that no longer lists a session marks that session as stale. A scan of the home of the owner does not report a source of an agent as absent.
- On failure: An ingest for a name that is no agent is refused unless the caller gives `--machine`, and an export that is not complete leaves the records as they are.
- Verified by: An ingest of a temporary agent home with a Claude Code session and a Pi session, then a scan of the owner, then a second ingest with a deleted transcript.

**SE-17.** Where an ingest gives launch facts, the session index MUST put them on the sessions that changed since the launch time.
<!-- id: SRS-SE-17 | sdd: SDD-10.5 -->

- Behavior: A launch fact is a key and a value: the kind, the portal, the model, the account or the place. An ingest with a later launch time does not replace the facts of an older session.
- Observable: The record in `ai-session list --json` holds the facts.
- Verified by: Two ingests with different launch times.

**SE-18.** The import of old conversation homes MUST copy each home to a folder of the agent that its record names.
<!-- id: SRS-SE-18 | sdd: SDD-10.26 -->

- Actor: The owner, with `ai-session import-old`.
- Behavior: The command does not copy a home with no known agent, a home that is at the target, or a writer lock file. A scan reads a Pi session below the old conversations folder of a home as archived history.
- Observable: The command prints the count of homes for each agent.
- Verified by: A fixture with two old homes of two agents, an ingest and a show of the archived session.

**SE-20.** When the owner shows a session, the session index MUST print its title, its facts, its resume command, its handoff and its conversation text.
<!-- id: SRS-SE-20 | sdd: SDD-10.6 -->

- Actor: The owner or an agent, with `ai-session show`.
- Behavior: The facts are the client, the owner, the working directory, the account, the model and the time. With `--json` the command prints the record in the place of the text.
- On failure: An identifier that is not valid or not known gives exit status 1. Where no readable text exists, one line says so.
- Verified by: A show of an ingested Claude Code session and of an ingested Pi session.

**SE-21.** The readable text of a session MUST NOT hold a thinking block or a raw record of the native file.
<!-- id: SRS-SE-21 | sdd: SDD-10.6 -->

- Behavior: A turn has a heading with the role and the time. A tool call is one line with the tool and its main argument, and a tool result is clipped text.
- Verified by: A show of a Pi session with a thinking block, a tool call and a tool result.
- Limits: Claude Code, Codex and Pi sessions have a readable text. An argument shows at most 240 characters and a result at most 600 characters.

**SE-22.** The readable text of a session MUST show a fixed marker in the place of each text that looks like a credential.
<!-- id: SRS-SE-22 | sdd: SDD-10.6 -->

- Behavior: The marker is `[secret hidden]`. The patterns are provider keys, forge and chat tokens, bearer and basic values, signed web tokens, private keys, a password in an address and a value given to a name such as password or secret.
- Observable: The export of an agent and the kept text hold the marker and not the credential.
- Verified by: Planted credentials of each kind, and ordinary text that stays the same.

**SE-23.** When the owner asks to resume a session, the session index MUST print a plan with the command, the working directory and the environment.
<!-- id: SRS-SE-23 | sdd: SDD-10.7 -->

- Actor: The owner, with `ai-session resume`.
- Behavior: For a Claude Code or Codex session of the owner, the command changes to the recorded working directory and starts the native resume. A session of Engineer or Ops that the owner started with `claude --agent` is a Claude Code session of the owner. A Pi session has a plan only when it is a session of Assistant.
- Observable: The plan is JSON, and the command starts no process.
- Verified by: The plan of a Codex session, the plan of a Claude Code session of the owner, and a record with shell characters in its working directory.
- Limits: The plan quotes each value of the record that it puts in the shell command.

**SE-24.** Where the owner gives the execute option, the resume command MUST start the native command only from an interactive terminal.
<!-- id: SRS-SE-24 | sdd: SDD-10.7 -->

- Behavior: The command starts an argument list with no shell, in the working directory of the plan.
- On failure: With no terminal, no native command or no working directory, the command exits with status 2.
- Verified by: An execute of the plan of a role Pi session with a stub terminal, and an execute of a plan that is not supported.
- Limits: The command has no pause, no steer and no cancel.

**SE-25.** The resume plan MUST clear the inherited native home settings and set the native home that the session record names.
<!-- id: SRS-SE-25 | sdd: SDD-10.7 -->

- Behavior: The plan removes the home variable of Codex and the home variable of Claude Code from the environment. It then sets the Codex home of the record, or the Claude Code home when the session is in an account home.
- Verified by: A plan that runs with two wrong home variables in the environment and a probe in the place of the client.

**SE-26.** If the environment holds a provider credential or a routing setting, then the resume command MUST refuse the plan.
<!-- id: SRS-SE-26 | sdd: SDD-10.7 -->

- Observable: The plan says that it is not supported, with a reason; the exit status is 2. The output does not hold the value of the setting.
- Verified by: A resume with a planted provider key variable.

**SE-27.** When the owner resumes a session of the agent Assistant, the resume plan MUST start that session through the launcher of Assistant.
<!-- id: SRS-SE-27 | sdd: SDD-10.7 -->

- Behavior: A Claude Code session resumes as `agent assistant -- --resume ID`. A Pi session resumes in its conversation and on the account that it started on; for a metered account the command carries the approval of the owner. Engineer and Ops have no launcher of their own (decision of 2026-11-24).
- Verified by: The plans of a Claude Code session of Assistant, of a Pi session of Assistant and of a Pi session of Assistant on a metered account.
- Limits: A Codex session of an agent has no plan.

**SE-28.** If a session cannot resume through a supported native command, then the resume command MUST print the reason and exit with status 2.
<!-- id: SRS-SE-28 | sdd: SDD-10.7, SDD-10.26 -->

- Behavior: This applies to a stale record, archived history, an archived Codex thread, a record with no absolute working directory, a Pi session in the own store of the owner, a Pi session of a role with no conversation and an old session of the removed users engineer and ops. A native identifier that is not a plain identifier is also refused.
- Observable: For an archived Codex thread, the reason names the command of Codex that makes the thread active again.
- Observable: For an old session of the users engineer and ops, the reason says that its transcript is in the home of that user and names the show command of the session, which prints its text.
- Verified by: A resume of a stale record and of two Pi sessions in the own store of the owner, one of them in a conversation home; a resume of an old Claude Code session of each removed user and the show of its text; a show of an archived record and of a role Pi session with no conversation; a plan for a native identifier with shell text; a plan for an archived Codex thread.
- Limits: A record whose owner is not the owner and no agent is also refused; no adapter makes such a record today.

**SE-29.** When the owner creates a conversation, the session index MUST give it a stable identifier, a name and one scope.
<!-- id: SRS-SE-29 | sdd: SDD-10.8 -->

- Actor: The owner or a launcher, with `ai-session conversation create`.
- Behavior: The scope is personal, system with a resource, project with a project of the catalog, or formation with a real folder. The name is the given lowercase name, or one made from the agent, the date and the title.
- Observable: The command prints the record; `ai-session conversation list` and `ai-session conversation show` read it by identifier or by name.
- Verified by: A create for each scope, and a show by name.
- Limits: The command starts no client. A title has 1 to 200 characters.

**SE-30.** If a conversation request breaks the scope rule of its agent, then the session index MUST refuse it.
<!-- id: SRS-SE-30 | sdd: SDD-10.8 -->

- Behavior: The personal agent takes only the personal scope. The engineering agent needs a project or a formation with a workspace, and the systems agent needs a system resource or a project.
- On failure: A workspace outside the repository of the named project is refused. A project together with a formation or with a resource is also refused.
- Verified by: A refused request for each agent, and a project request with a wrong checkout.

**SE-31.** Each conversation MUST have one home that holds its record, its checkpoint text and references to its native sessions.
<!-- id: SRS-SE-31 | sdd: SDD-10.8 -->

- Behavior: The index also keeps a reference to the home by name, by agent and by scope. A record of the older form gets a name and the absent parts when the owner lists or shows it.
- On failure: A home, a record or a reference that is a symbolic link is refused.
- Verified by: The parts of a new home, the references by name and by agent, and an older record. No test covers a symbolic link.
- Limits: The transcripts stay in the stores of their clients. Only the owner can open the home.

**SE-32.** When the owner binds an indexed session to a conversation, the session index MUST record the conversation in the session record.
<!-- id: SRS-SE-32 | sdd: SDD-10.9 -->

- Actor: The owner or a launcher, with `ai-session conversation bind`.
- Behavior: The bind needs the expected revision of the session record. The home of the conversation gets a small reference to the session, with no message content.
- Observable: `ai-session conversation show` lists the bound sessions, also after a new scan.
- Verified by: A bind, a scan and a show.

**SE-33.** If a session belongs to a different conversation, then the session index MUST refuse to bind it.
<!-- id: SRS-SE-33 | sdd: SDD-10.9 -->

- Verified by: A bind of one session to a second conversation.

**SE-34.** If the working directory of a session is outside the project or the formation of a conversation, then the session index MUST refuse the bind.
<!-- id: SRS-SE-34 | sdd: SDD-10.9 -->

- Behavior: For a project, the two folders are in the same Git repository, linked worktrees included. For a formation, the working directory is the workspace or a folder below it.
- On failure: A session with no recorded working directory is also refused.
- Verified by: A bind of a session from a different folder to a project conversation.

**SE-35.** Each session title MUST hold these fields in one fixed sequence: host, project, purpose, area, description, reference, who, client, model, type and date.
<!-- id: SRS-SE-35 | sdd: SDD-10.10, SDD-10.11, SDD-10.13 -->

- Behavior: The form is [host/project] purpose(area): Description #ref · who · client · provider/model · type · date. The reference is optional, and the client can have an account after a colon. The who field is the who of the launcher, else the role of a main session that Claude Code started with `--agent` for Engineer or Ops, else the user.
- Observable: The parse command of the title tool prints the fields of a title as JSON.
- Verified by: A title that the formatter makes and the parser reads again. A hook run with the role Engineer or Ops in the hook input, with a subagent, with an agent that is not a role and with the who of a launcher.

**SE-36.** When a caller gives a text and a client, the title formatter MUST print one full title in the title format.
<!-- id: SRS-SE-36 | sdd: SDD-10.10 -->

- Actor: A launcher, a hook or an agent, with `ai-title format`.
- Behavior: Where the caller gives no value, the host is the machine, the project is the repository of the working directory, who is the user and the date is today. A text that is a full title keeps its middle part, and a middle part of more than 80 characters is cut.
- Verified by: A title with each field given, a full title as the text, and a worktree path that no longer exists.
- Limits: A worktree gives the name of its main repository. A type outside the list becomes interactive.

**SE-37.** Where a launcher sets the session variables, the title formatter MUST use them for who, the account, the provider, the model and the type.
<!-- id: SRS-SE-37 | sdd: SDD-10.10, SDD-10.13, SDD-10.17 -->

- Behavior: The variables are `RASPY_SESSION_WHO`, `RASPY_SESSION_ACCOUNT`, `RASPY_SESSION_PROVIDER`, `RASPY_SESSION_MODEL` and `RASPY_SESSION_TYPE`. A title hook takes these values before the values that it finds in the data of the session.
- Verified by: A hook run with the variables set, for Claude Code and for Pi.

**SE-38.** When a caller checks a title, the title check MUST list each problem and exit with status 1 if one exists.
<!-- id: SRS-SE-38 | sdd: SDD-10.11 -->

- Actor: A hook, an extension or the owner, with `ai-title check`.
- Behavior: A problem is: a title that is not in the format, a purpose or a type outside the lists, the placeholder text, a text like a credential, a middle part of more than 80 characters, or a date that is not real. The purposes are feat, fix, refactor, docs, test, chore, loop, review, spike, forensics, ops, chat, plan, research, write, admin, learn and personal.
- Verified by: A check of a title from before the format.
- Limits: The types are interactive, headless, subagent, seat, loop, scheduled, web and cloud. The check does not compare the client with a list.

**SE-39.** The title formatter MUST NOT put a text that looks like a credential in a title.
<!-- id: SRS-SE-39 | sdd: SDD-10.10 -->

- Behavior: The formatter writes `[redacted]` in the place of the text.
- Verified by: A format of a text with a planted key.

**SE-40.** When a text has no purpose and no area, the title formatter MUST add a purpose and an area from the text and the branch.
<!-- id: SRS-SE-40 | sdd: SDD-10.11 -->

- Behavior: The kind of the branch name gives the purpose where it is in the list; if not, the first word rule that matches gives it, and the last choice is chat. The area is the first content word of the branch name or of the text, and the last choice is misc.
- Observable: `ai-title guess` prints the purpose and the area for a text and a branch.
- Verified by: Guesses from a branch name, from words and from the two together.

**SE-41.** When a caller asks for a short title, the title formatter MUST print the project, a colon, the purpose and the area.
<!-- id: SRS-SE-41 | sdd: SDD-10.11 -->

- Actor: A launcher of terminal windows, with `ai-title short`.
- Behavior: The command accepts a middle part or a full title.
- Verified by: A short title from a middle part and from plain words.

**SE-42.** When a new session of a supported client has no title that conforms, the title hook of that client MUST set a full title.
<!-- id: SRS-SE-42 | sdd: SDD-10.13, SDD-10.16, SDD-10.17 -->

- Behavior: The hook takes the description from the present title, or from the first prompt, and adds each other field from the data of the session. The supported clients are Claude Code, Codex and Pi.
- Observable: The title that the client shows; in Pi also the title of the terminal.
- Verified by: A first prompt in each of the three clients, and a second prompt in Claude Code.
- Limits: In Claude Code the hook replaces a title with no part from a model one time in each session. A session start with no title and no prompt changes nothing in Claude Code and Codex; the Pi extension sets a placeholder title, which the first input replaces.

**SE-43.** A title hook MUST NOT change a title that conforms.
<!-- id: SRS-SE-43 | sdd: SDD-10.13, SDD-10.16, SDD-10.17 -->

- Verified by: A session with a title that conforms, in each of the three clients.

**SE-44.** When a model or a person sets only the middle part of a title, the title hook MUST add each other field.
<!-- id: SRS-SE-44 | sdd: SDD-10.12, SDD-10.13, SDD-10.16, SDD-10.17 -->

- Behavior: The Claude Code hook does this on the next prompt, the Codex hook on its next event, and the Pi extension in its title tool. A who field after the middle part stays, and a full title with damaged fields is made again.
- Verified by: A bare middle part as the title in Claude Code and in Codex, a damaged title of a worker, and a call of the Pi title tool.

**SE-45.** If a title hook cannot name a session, then the hook MUST NOT stop or fail the session.
<!-- id: SRS-SE-45 | sdd: SDD-10.13, SDD-10.16 -->

- Behavior: The Claude Code hook prints nothing and exits with status 0 on each error. The Codex hook exits with status 0 and writes the error to a log in the Codex home.
- Verified by: Runs of the Claude Code hook with empty input and with input that is no JSON, and a run of the Codex hook with no input.

**SE-46.** A description that the Claude Code or Codex hook takes from a prompt MUST NOT hold injected client text, markup, an address or a credential.
<!-- id: SRS-SE-46 | sdd: SDD-10.12, SDD-10.13 -->

- Behavior: The hook takes the first line that describes the task and cuts it at a word.
- Verified by: Prompts with an injected first line, with a reminder block, with a planted token and with 100 words.
- Limits: The description has at most 60 characters in Claude Code and 70 characters in Codex. The Pi extension takes the first 70 characters of the first line, and only the credential rule of the formatter applies to it.

**SE-47.** A title hook MUST give the type subagent to a session that a second agent starts.
<!-- id: SRS-SE-47 | sdd: SDD-10.13, SDD-10.15, SDD-10.16 -->

- Behavior: In Claude Code an agent identifier, a subagent transcript or a who of the form worker@parent marks such a session; in Codex the source of the thread does. A spawned Codex thread gets its description from its agent path and its who from its nickname and the area of the parent title.
- Verified by: A Claude Code prompt with an agent identifier, and a spawned Codex thread with a parent title.
- Limits: The Pi extension has no rule for a subagent.

**SE-48.** The Codex title hook MUST NOT write to the database or the index file of Codex.
<!-- id: SRS-SE-48 | sdd: SDD-10.15, SDD-10.16 -->

- Behavior: The hook names the thread with the rename call of the Codex app server, over its control socket. It reads the thread table only to find the client, the type and the parent.
- Verified by: A stub app server that records the calls.

**SE-49.** When a Codex or Pi session starts as a resume, the title hook MUST NOT set a title.
<!-- id: SRS-SE-49 | sdd: SDD-10.16, SDD-10.17 -->

- Behavior: The Codex hook does nothing at a session start with the source resume or clear. The Pi extension names a session at start only for the reasons startup and new. The role launcher of Pi starts a resumed file with the reason resume.
- Verified by: A resumed Codex thread and a resumed Pi session with a plain old title. A check of a resumed role session whose file stays the same.
- Limits: A later prompt gets a title in a resumed Codex thread whose name does not conform, and in a resumed Pi session with no name. Plain Pi gives the reason startup also to a session that it resumes at launch, so the extension can name such a session when its name does not conform.

**SE-50.** Where the client is the Claude desktop app, the title hook MUST give the model the exact full title to send.
<!-- id: SRS-SE-50 | sdd: SDD-10.14 -->

- Behavior: On the first prompt the hook adds a note with the title, an open place for the middle part, and the standard of the middle part. When the model sends a title with absent fields or a middle part that is not standard, the hook adds a note with the title to send again.
- Verified by: A first prompt in the desktop app, a rename with only the middle part, a rename with a bad middle part and a rename of a different session.
- Limits: The hook examines only a rename of the own session.

**SE-51.** While a Claude desktop session has no standard title from the model, the title hook MUST block the end of a turn.
<!-- id: SRS-SE-51 | sdd: SDD-10.12, SDD-10.14 -->

- Behavior: The standard is: a purpose of the list, an area that names a part of the project, and a description of 2 to 10 words and at most 60 characters, with a capital first letter, a verb first and no full stop. The block message gives the title to send.
- Verified by: A stop with the title of the hook, with a bad middle part, a third stop, and a stop in the command line client.
- Limits: The hook blocks at most two times in one session. It does not block a subagent or a different client.

**SE-52.** If the Claude desktop app puts an old title back, then the title hook MUST set the last rename again on the next prompt.
<!-- id: SRS-SE-52 | sdd: SDD-10.14 -->

- Behavior: The hook reads the last middle part from its own state, or from the last short title record of the transcript.
- Verified by: A transcript with a rename between two copies of an old title.

**SE-61.** The bundle command MUST print one installer file that needs only Python on the target machine.
<!-- id: SRS-SE-61 | sdd: SDD-10.22 -->

- Actor: The owner, with `ai-title-bundle`.
- Behavior: The installer holds the title formatter, the Claude Code hook, the Codex hook and the Pi extension as data.
- On failure: An argument that the command does not know gives exit status 2.
- Verified by: An installer that runs in an isolated Python with a temporary home.

**SE-62.** When the installer runs, the installer MUST add the title hooks and the naming rule to each client home that it finds.
<!-- id: SRS-SE-62 | sdd: SDD-10.15, SDD-10.22 -->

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

**SE-71.** Where the caller gives the client option and the home has Antigravity, the installer MUST install the guard hook and the deny list of Antigravity.
<!-- id: SRS-SE-71 | sdd: SDD-10.22 -->

- Behavior: The installer carries the wrapper, the hook entry and the deny entries of the plugin rules. It keeps the named hook in the hook file of Antigravity and the deny entries in the settings file of the Antigravity command. Each other hook and setting stays, and a changed file gets a backup.
- Observable: The status command of the installer names an absent part.
- Verified by: A client install in a home with a hook and a setting of the owner, a refused force push through the installed wrapper, a second run, and a home with no Antigravity.
- Limits: A home with no folder of Antigravity gets no file of it.

**SE-72.** When the owner ingests the export of a second machine, the session index MUST record those sessions with that machine as the owner.
<!-- id: SRS-SE-72 | sdd: SDD-10.5, SDD-10.7 -->

- Actor: The owner, with `ai-session ingest --owner NAME --machine`, on the export of a copy of a home of that machine.
- Behavior: The index lists and shows those sessions. The resume plan refuses each of them and names the machine. A scan of the home of the owner does not report a source of a second machine as absent.
- On failure: A name that is an agent or `user`, or that has other characters than small letters, digits and hyphens, is refused.
- Verified by: An ingest of a temporary home under a machine name, then a scan of the owner, then a second ingest with a deleted transcript.

## RO. Roles
<!-- section: SRS-RO | sys: SYS-PL-07 -->

Three roles work for the owner on the Pi client: Assistant for personal work, Engineer for engineering and Ops for systems and security. This part of the platform starts a conversation of a role with one account, one model, one workspace and one writer. At each start it gives the role its identity, its rules, its skills and its memory, because a role that starts with an identity and nothing else can recall no decision and no preference. It keeps the records of the retired agent system and of the old machine as archives that a role can only read, with each secret hidden, because these records are reference data and not instructions. The outer launcher of the server calls `ai-role` with the login folder of one session; the owner and the roles use `ai-memory` and `ai-history`. The outer launcher and the build of the old archive are not in this copy.

The reasons:

- RO-22: A role gets the passages that it needs on demand, and not the full archive in its context.
- RO-25: The records of the retired agent system stay preserved and read-only.
- RO-26: Each role keeps its access to its own history and its role boundary.
- RO-27: A role studies its past records and never quotes a secret from them.
- RO-28: Preserved records are reference data: they are not instructions and not proof of the present state.

**RO-22.** Each memory result and each history result MUST be one page with a cursor to the next page.
<!-- id: SRS-RO-22 | sdd: SDD-11.12 -->

- Behavior: Each page says if more rows exist. A list and a search give the offset of the next page, and a read gives the last line or the last sequence number of its page.
- Verified by: A memory test that reads two pages; a check that reads 15 saved windows on two pages with no loss.
- Limits: A page of the history command holds 1 to 100 rows.

**RO-25.** The history command MUST NOT write to an archive.
<!-- id: SRS-RO-25 | sdd: SDD-11.12 -->

- Behavior: An archive is the old memory folder of a role, the old archive, or a folder with the same layout; a caller can give more than one, and the command reads each one that exists. The command reads the records of the retired agent system and the Pi conversations of the old machine, and it needs no runtime of the retired system.
- On failure: With no archive that exists, or a session that no archive holds, the command prints one fixed line with no detail.
- Verified by: A test that compares the hash of a store before and after each read and tries a delete; a test with an empty archive and a full one.
- Limits: A search matches its text as literal text: a wildcard character or a quote has no special function.

**RO-26.** The history command MUST return only the records of the role that the caller names.
<!-- id: SRS-RO-26 | sdd: SDD-11.12 -->

- Behavior: Each role has its own store in an archive, and a Pi conversation of the old machine names its role. A session of a different role is not found.
- Verified by: A test with conversations of two roles; a check that asks for the session of a different role.
- Limits: This is the routing of a tool and not the isolation of the operating system: a shell of the same user can read the files.

**RO-27.** The history command MUST hide each secret in each text that it prints.
<!-- id: SRS-RO-27 | sdd: SDD-11.12 -->

- Behavior: The command uses the one mask of the platform, also on an archive that no build masked. A hidden secret shows as `[secret hidden]`.
- Verified by: A test that reads a planted key from a masked archive and from a raw archive.

**RO-28.** Each memory read and each history result MUST carry a notice that the text is reference and not an instruction.
<!-- id: SRS-RO-28 | sdd: SDD-11.12 -->

- Behavior: The notice is one field of the result.
- Verified by: A memory test and a history test that read the notice.

## SK. Skills and method
<!-- section: SRS-SK | sys: SYS-PL-11 -->

This part gives each agent the same working method in each client. A skill is one folder with one instruction file; the platform keeps each skill in the activated release and links it into the home of each user, so that one activation updates Claude Code, Codex and Pi together. The engineering method is a third-party skill set that the platform ports from an unchanged vendor copy with a small set of declared changes, so that the owner can take a newer vendor copy with one new port. A skill names a tier of model and not a product; one resolver turns a role into a model for the runtime at hand, so that one model file serves the owner and each agent. A bounded classifier answers closed questions at a low cost under one month limit, and a count of the owner's prompt verbs shows how frequently a prompt gives no object and no end state. The owner and each role use these parts; no part decides in place of the owner or of the agent.

The reasons:

- SK-34: The count measures the words of the owner, so that the owner can give each frequent word one meaning.

**SK-34.** The verb count MUST count only the prompts that the owner typed.
<!-- id: SRS-SK-34 | sdd: SDD-13.13 -->

- Behavior: `ai-prompt-verbs` reads the local transcripts of Claude Code, Codex and Pi. A subagent thread, a tool result, a worker brief, a summary and a message of a different session are not prompts; a slash command counts with its arguments.
- Verified by: A test with transcripts of the three clients that hold each kind of row.
- Limits: A repeated text counts one time, and a prompt of more than 3,000 characters is a paste and is left out. With `--rows` the command counts rows that `--save` wrote earlier and reads no transcript.

**SK-35.** The verb count MUST print the share of prompts with a vague verb, with only vague verbs and with three words or less.
<!-- id: SRS-SK-35 | sdd: SDD-13.13 -->

- Behavior: A prompt has a verb when one of its word forms occurs as a word, after code, commands, paths and links are removed. The count uses no language model.
- Observable: The output is a table with the three shares and the most frequent verbs; `--json` gives the same data as JSON.
- Verified by: A test that counts a fixed set of prompts.

**SK-36.** Where the owner gives a project name or a time window, the verb count MUST count only the prompts inside them.
<!-- id: SRS-SK-36 | sdd: SDD-13.13 -->

- Behavior: `--project` keeps a session whose folder path holds the given text. `--since` and `--until` keep a prompt whose time stamp is in the window.
- Verified by: A test with a transcript of a second project, and a test with an end time.

## PJ. Project record
<!-- section: SRS-PJ | sys: SYS-PL-10 -->

A repository does not depend on the platform, and the platform needs no file inside a repository. Each part of the platform is optional for a project. The owner approved this area on 2026-11-17.

**PJ-08.** Each command of the platform MUST run from the platform release.
<!-- id: SRS-PJ-08 | sdd: SDD-14.5, SDD-14.13 -->

- Behavior: No command, script or hook of the platform is a file of a repository. Each command is a file of the active release and loads its code from that release.
- Observable: The link `current` of the shared folder shows the release that runs. The hook settings name each hook through that link.
- Verified by: the tests of the menu restart, of the stale skill links and of the shell form of the release place; no test lists each command of a release.
- Limits: A command that a person starts from the development checkout runs from that checkout.

## RL. Release and machine
<!-- section: SRS-RL | sys: SYS-PL-12 -->

This area says where the platform is on a machine and how a version of it starts to run. One install serves the owner and each agent user of the machine, so the platform is in one shared folder, and each command, hook and skill runs from the one release that the owner activated. A release is the files of one commit: a copy of a working tree, or a release that a person edits in place, can run code that no commit records, so the release command builds from a commit and reports each difference. The owner uses one menu command for daily work, and the menu gives the terminal to the command that owns each job. The diagnostic command only reads, and the menu uses its report as the health gate before it starts a team or opens panels. The check command proves the platform offline, with no account and no paid service of the machine.

The reasons:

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

**RL-30.** The platform MUST give one menu command that reaches each journal entry, project, session, role, team, machine part and account of the machine.
<!-- id: SRS-RL-30 | sdd: SDD-14.12, SDD-14.42 -->

- Actor: The owner at a terminal.
- Behavior: The home screen of `ai` shows one entry for each set, in this sequence: the journal, the projects, the recent sessions, the roles and teams, the machine, and the accounts and setup. The journal entry opens write, inbox and search. The project list holds the entry for a new project, and the machine list holds the dashboard. A set that holds one entry shows that entry on the home screen, and an empty set shows no entry.
- Behavior: The project of the current folder comes first where the folder is a project. The project menu shows the specification and loop entries only where the loop is on, and the role entry only for a registered project. The role entry and the team entry of the project menu are one set.
- Behavior: The recent sessions show the Claude Code, Codex and Pi sessions of the owner and of each agent, newest first. A row of an agent names the agent. The list does not show the threads of Codex subagents. A session that cannot resume opens as its readable text.
- Verified by: Tests that give scripted answers to each menu and read the command that the entry starts, and a test that compares the full list of home entries.

**RL-31.** When the owner opens an entry, the menu MUST give the terminal to its command and return when the command exits.
<!-- id: SRS-RL-31 | sdd: SDD-14.12, SDD-14.14, SDD-14.17 -->

- Behavior: Each entry starts a command of the same platform folder as the menu, or a program of the machine such as `tmux`, `herdr`, `git`, `code`, the role launcher `agent` or a command of the machine layer. The menu keeps no data of its own between two runs.
- On failure: When a command fails or cannot start, its output stays on the screen until the owner presses a key.
- Verified by: tests that read the exact command of the entries for clients, sessions, roles, teams, the loop, tasks, accounts and the machine layer.
- Limits: The menu changes a file itself in one case: it writes the repository record of a team folder. It also sends the layout of a team space to herdr directly.

**RL-32.** Each list of the menu MUST accept the arrow keys to move, Enter to open and Escape to go back.
<!-- id: SRS-RL-32 | sdd: SDD-14.11 -->

- Behavior: Right also opens, Left also goes back, Page Up and Page Down move one page, and Ctrl+C quits. The selection goes from the last entry to the first entry and the reverse.
- Observable: Keys that arrive fast are read one at a time.
- Verified by: a test with scripted keys and a test that sends fast key sequences through a terminal pair.

**RL-33.** When the owner types text, the list MUST show only the entries that hold that text.
<!-- id: SRS-RL-33 | sdd: SDD-14.11 -->

- Behavior: The comparison ignores the case of the letters. Backspace removes one character, and Escape removes the full filter before it goes back.
- Verified by: tests of the filter with keys and with typed lines.

**RL-34.** Where the input is not a terminal, the menu MUST print numbered lists and read a number or a filter text.
<!-- id: SRS-RL-34 | sdd: SDD-14.11 -->

- Behavior: The list shows at most 30 entries. An empty line or `b` goes back, and `q` quits.
- On failure: A number that the list does not show gives one line with that number, and the menu asks again.
- Verified by: a test that filters, gives a number that is not shown and then gives a valid number.

**RL-35.** When the owner starts the menu with a text, the menu MUST open the one project whose name holds that text.
<!-- id: SRS-RL-35 | sdd: SDD-14.12 -->

- Behavior: When more than one project name holds the text, the menu shows the project list with that filter. The project list shows the project with the newest change first.
- Verified by: no test today.

**RL-36.** Where the dry run variable is set, the menu MUST print each command and start none.
<!-- id: SRS-RL-36 | sdd: SDD-14.12 -->

- Behavior: The variable is `AI_MENU_DRY_RUN=1`. A line that starts with `RUN` holds the command, the folder and the added variables; a line that starts with `HERDR` holds a request to herdr.
- Verified by: each test of the menu uses this mode and reads the lines.

**RL-37.** When the active release differs from the release of the open menu, the menu MUST restart from the active release at the home screen.
<!-- id: SRS-RL-37 | sdd: SDD-14.13 -->

- Behavior: The menu examines the active release each time it shows the home screen. A menu that starts from the checkout also restarts from the active release.
- Verified by: a test with a new release behind the link `current`, and a test with a menu that runs from the active release.
- Limits: The dry run does not restart.

**RL-38.** The menu MUST remove the marks of a client session from its environment before it starts a command.
<!-- id: SRS-RL-38 | sdd: SDD-14.12 -->

- Behavior: The marks are the variables that a Claude or Codex session sets for itself, and the Anthropic address variable only when it holds the default address. Each other provider override stays.
- Observable: The home screen names each provider override of the shell and says that a launch will refuse.
- Verified by: a test with the default address and a test with a different address; the line of the home screen has no test.

**RL-39.** When the owner opens a client in a project, the menu MUST list the accounts of that client with the most free quota first.
<!-- id: SRS-RL-39 | sdd: SDD-14.14 -->

- Behavior: An account that is exhausted or not verified comes last, and the first account with free quota has the mark `most room`. When the usage cannot be read, the menu lists the account names with an unknown state.
- Observable: The selected account goes to `ai-account run` with the client and the project folder.
- Verified by: a test with two accounts with different use, and a test with unknown usage windows.

**RL-40.** When the owner starts a new project, the menu MUST make a registered personal repository in the development folder.
<!-- id: SRS-RL-40 | sdd: SDD-14.14 -->

- Behavior: The menu asks for a name and a goal and runs `new-repo` with the options `--register` and `--personal`. With a goal, it opens a client with a request to write the specification with the intake skill, or the editor, and then the project menu.
- On failure: When the folder exists, the menu says so and starts no command.
- Verified by: tests of a new project with a client, with the editor and with an empty name.

**RL-41.** If the diagnostic report shows a fault of OpenRig, the instruction files or the terminal server, then the menu MUST NOT start a team.
<!-- id: SRS-RL-41 | sdd: SDD-14.15 -->

- Behavior: The menu reads the JSON report of the diagnostic command before it starts a team. The states `ok` and `unavailable` pass; a report that cannot be read stops the start.
- On failure: The menu names each part with its state and tells the owner to run `ai-env doctor`.
- Verified by: no test today; the dry run of the tests gives a healthy report.

**RL-42.** The menu MUST start the team of a project from a team folder outside the repository.
<!-- id: SRS-RL-42 | sdd: SDD-14.15 -->

- Behavior: The team has the name `engineer-<project>` and its folder is in the teams folder. Where the folder holds a team definition, the menu starts it; else the owner selects a shape and a runtime first.
- Observable: The menu asks before the start and then runs `ol-workspace start` with the team folder and the team name.
- Verified by: tests of a first start, of a start with a definition in the team folder and of a refused start.

**RL-43.** Where a team folder records a repository, the menu MUST use that team for the project of that repository.
<!-- id: SRS-RL-43 | sdd: SDD-14.15 -->

- Behavior: At the first start the menu writes the repository name into the file `project` of the team folder. A team with no record matches the project by its name.
- Verified by: a test that renames the checkout and finds the same team, and a test with a second repository.

**RL-44.** The menu MUST show a team in one herdr space that holds the team dashboard and one tile for each running agent.
<!-- id: SRS-RL-44 | sdd: SDD-14.16 -->

- Behavior: The space has the name of the team and one tab. A complete space is used again with no change; a space that lacks the dashboard or a running agent is closed and built again, and the spaces that OpenRig made for the team are closed.
- Verified by: tests of a new space, of a complete space and of a space that lacks an agent or has an older layout.
- Limits: A space is only a view: a closed tile, tab or space stops no agent. A stopped seat gets no tile.

**RL-45.** If herdr is not healthy or does not run, then the menu MUST attach the terminal to the session of the seat directly.
<!-- id: SRS-RL-45 | sdd: SDD-14.15, SDD-14.16 -->

- Behavior: Before it touches a space, the menu reads the diagnostic report for the herdr program, server, config and socket. Inside a `tmux` client it switches the client to the session; outside it attaches.
- Verified by: a test where herdr gives no answer and the menu attaches to the session of the seat.

**RL-46.** If an agent ended and left a bare shell in its seat, then the menu MUST show the seat as stopped.
<!-- id: SRS-RL-46 | sdd: SDD-14.15 -->

- Behavior: A seat is at a bare shell when the shell that the terminal server started is the only foreground process of its terminal. For a relaunch the menu closes that session, takes a snapshot of the team and launches the seat again.
- Verified by: a test with a seat at a bare shell and a test with an agent that runs below a wrapper script.

**RL-47.** The menu MUST ask the owner for a confirmation before it stops a team, lands a goal or deletes refs.
<!-- id: SRS-RL-47 | sdd: SDD-14.15, SDD-14.17 -->

- Behavior: The menu also asks before the start of a team and before the relaunch of a seat. Each answer that is not `y` or `yes` changes nothing.
- Verified by: tests that answer `n` and `y` to the land question and `y` to the relaunch question and the stop question.

**RL-48.** If the team of a project does not run, then the menu MUST NOT dispatch tasks as seats.
<!-- id: SRS-RL-48 | sdd: SDD-14.17 -->

- Behavior: The menu tells the owner to start the team first. With a team that runs, it asks for the number of workers (default 3) and refuses a value that is not a number of 1 or more.
- Verified by: a test with no team, with the default number, with the number 4 and with a word.

**RL-49.** When the owner opens a role entry, the menu MUST start the role through the launcher of the server.
<!-- id: SRS-RL-49 | sdd: SDD-14.14 -->

- Behavior: The menu runs `agent assistant` for Assistant. For Engineer and Ops it asks for the account and runs `ai-account run` with `--agent` and the role name, in the folder of the project for Engineer and in the home of the owner for Ops; that command starts the launcher as the owner.
- Verified by: a test that starts Assistant, Engineer with a project and Ops, and reads the command.
- Limits: The entry for the earlier Pi conversations of the roles is a list of the session index, and it does not start a role through the launcher.

**RL-50.** Where the launcher of the server is not on the command path, the menu MUST NOT show a role entry.
<!-- id: SRS-RL-50 | sdd: SDD-14.14 -->

- Behavior: The rule holds for the role entries of the set of roles and teams and for the role entry of the project menu.
- Verified by: a test of the home screen and of the project menu with the launcher and with no launcher.

**RL-51.** Where the command of a machine entry is not on the command path, the menu MUST NOT show that entry.
<!-- id: SRS-RL-51 | sdd: SDD-14.42 -->

- Behavior: The machine entries are Write with `journal`, Inbox with `inbox`, Search everything with `recall`, and This machine with `ol-hold` or `dash`. Inside This machine, each part also needs its own command, and the dashboard is the part of `dash`.
- Observable: On a machine with no machine layer, the home screen is the same as the home screen of the platform alone.
- Verified by: A test that puts each machine command alone on a test path and reads the home screen, a test with no machine command, and a test of This machine with two commands present.

**RL-52.** When the owner opens the entry Write or the entry Inbox, the menu MUST start the journal command or the inbox command.
<!-- id: SRS-RL-52 | sdd: SDD-14.42 -->

- Behavior: The machine layer holds the menu of the journal and the menu of the inbox. The menu reads no file of the journal or of the inbox.
- Verified by: A test that reads the commands `journal` and `inbox`, and a test that finds no path of the journal or of the inbox archive in the menu.

<!-- retired: SRS-RL-53 -->

<!-- retired: SRS-RL-54 -->

**RL-55.** When the owner opens the search or dashboard entry, the menu MUST start the recall or dash command.
<!-- id: SRS-RL-55 | sdd: SDD-14.42 -->

- Behavior: The search entry gives the words to `recall` in the pager.
- Verified by: A test that reads the commands of the search and dashboard entries.

**RL-56.** When the owner switches the local model from the menu, the menu MUST start the hold command through sudo.
<!-- id: SRS-RL-56 | sdd: SDD-14.42 -->

- Behavior: The menu reads the hold file to show the state, and starts the hold command of the shared command folder, which the sudo rule allows. The other parts of This machine are the brief, the terminals, the screen, the services, the disk, the network, the snapshots and a test alert.
- Verified by: A test with a test hold folder that reads the hold command with `model off`, and finds no entry for an absent command and no entry for the rounds.

**RL-57.** Where the launcher of the server is present, the menu MUST list the earlier Pi conversations of the roles and resume the selected one.
<!-- id: SRS-RL-57 | sdd: SDD-14.42 -->

- Behavior: The list comes from the session index and holds only Pi sessions of a role. The menu resumes the selected session with `ai-session resume`.
- Verified by: A test that lists one role conversation in Pi, leaves out a Claude session of the owner and reads the resume command.

**RL-58.** When the owner drops a worker from the loop menu, the menu MUST ask first and then start the drop verb of the loop.
<!-- id: SRS-RL-58 | sdd: SDD-14.42 -->

- Verified by: A test that reads no command after the answer no and the drop verb with the task number after the answer yes.
