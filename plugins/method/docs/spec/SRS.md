# Software Requirements Specification

What the engineering method of the platform must do, stated as requirements a reader can verify.

## Document control

| Field               | Value |
| ------------------- | ----- |
| Product             | method, a plugin of raspy |
| Scope               | The port of the vendor skill set, its overlays, the model resolver and the scripts of the ported skills. The chapter SY holds the system requirement. The section SK holds the requirements and names the system requirement as its owner. |
| Authority           | This document decides what the plugin does in its areas. Where code and this document disagree, one is wrong; say which. |
| Companion documents | [SDD.md](SDD.md) states how each requirement is met; `sdd: none` marks an item with no SDD item. |
| Change control      | A change edits the exact lines. Git records the change. |

## Normative language

- "must" states a requirement.
- "must not" states a prohibition.

## Conventions

- Each requirement is one sentence on a `**XX-nn.**` line.
- A trace comment follows it: `<!-- id: SRS-XX-nn | sdd: SDD-x.y or none -->`.
- The items keep the identifiers and the text that they had before the method became a plugin. A number that is absent is an item of a different part. A text can name a part that is not in this plugin: the item describes the whole platform, and this plugin holds the part that its SDD items name.
- In an item, "the platform" is the plugins of raspy together with the machine that installs them.

## SY. System requirements

The plugin gives each agent one engineering method. The requirement of this chapter says what the plugin is for. The section below names it as its owner.

**PL-11.** The platform MUST give each agent the same working method in each client.
<!-- id: SYS-PL-11 -->

## SK. Skills and method
<!-- section: SRS-SK | sys: SYS-PL-11 -->

This part gives each agent the same engineering method in each client. The method is a third-party skill set that the platform ports from an unchanged vendor copy with a small set of declared changes, so that the owner can take a newer vendor copy with one new port. A skill names a tier of model and not a product; one resolver turns a role into a model for the runtime at hand, so that one model file serves the owner and each agent. Some ported skills hold a script; the items of these scripts state what an agent can expect from them. The owner and each role use these parts; no part decides in place of the owner or of the agent.

The reasons:

- SK-12: The text of the vendor stays as written, so the owner takes a newer vendor copy with one new port and one read of the difference.
- SK-14: The vendor copy is never edited, and some vendor playbooks conflict with the source control tiers.
- SK-15: The license of the vendor asks for its copyright line and its permission text in each copy.
- SK-16: A skill keeps its own choice of strength and effort for each role, and the model file of the machine names the products.
- SK-18: One model file serves the owner and each agent in each client, so a caller names a role and not a product.
- SK-21: One file serves each user and each client of the machine, and a user changes one line with no copy of the file.
- SK-23: A panel and the two overseers of a rig get a second opinion from a second model family.
- SK-25: OpenRouter is the centre of the platform, and the subscriptions are the fallback for a client that runs only those.
- SK-39: The removal of a worktree stays a step that a person approves.
- SK-41: Copied code that nothing calls is not kept in the platform; the vendor copy and the Git history hold it.
- SK-47: A home links a skill by its name, and a person starts it by that name, so a move of the skills changes no name and no flag.
- SK-48: The method is public, and the names of one machine stay in the repository of that machine.

**SK-12.** The port MUST build each ported skill from the vendor copy and the overlay files, with only the declared changes.
<!-- id: SRS-SK-12 | sdd: SDD-13.6 -->

- Behavior: The declared changes are: the platform name of the front door skill, the folder name as the skill name, a tier slug for each model name, one line that points to the platform map, the left-out paths, and a Codex setting file in each skill whose front matter has the flag that stops a start by the model. Each other file, a script included, is a byte copy.
- Observable: `pstack-port` prints the count of the skills that it wrote and the names of the parked skills, and writes the list of the ported skills.
- Verified by: A test that compares each ported skill with a new port, and a test that each ported skill points to the platform map.
- Limits: A parked skill is not ported. A skill that left the vendor copy loses its folder.

**SK-13.** If a skill differs from a new port, then the port check MUST exit with 1 and name that skill.
<!-- id: SRS-SK-13 | sdd: SDD-13.6 -->

- Behavior: `pstack-port --check` builds a port in a temporary folder and compares each file and the list of the ported skills. It changes no file.
- Observable: With no difference the check prints the count of the skills and exits with 0.
- Verified by: The port test, which the check of the repository runs.

**SK-14.** Where an overlay holds a file of a vendor skill, the port MUST use the overlay file in place of the vendor file.
<!-- id: SRS-SK-14 | sdd: SDD-13.7 -->

- Behavior: An overlay replaces a full file, and the platform line of the skill says that the copy is adapted. The overlays hold the model setup skill, the writing skill and the TypeScript skill with no invocation flag, and, for the engineering mode, seven playbooks, the worktree audit script and the package file of its scripts.
- Verified by: The port test, and a test that reads the model setup skill for the paths of the platform.
- Limits: Four playbooks are stubs that point to the development loop: Shipping, Babysit, Autopilot-full and Autopilot-stack. Three follow the tier of the repository: Opening a PR, Refactoring and Multi-phase plan.

**SK-15.** The vendor copy MUST state its source, its commit and its license.
<!-- id: SRS-SK-15 | sdd: SDD-13.6 -->

- Behavior: The port only reads the vendor copy. The plugin holds the license text of the vendor in the vendor copy and in a notice file.
- Verified by: A test that reads the license file, the notice file and the commit line of the vendor copy.

**SK-16.** A ported skill MUST name a model only by a tier slug.
<!-- id: SRS-SK-16 | sdd: SDD-13.6 -->

- Behavior: The port replaces each model name of the vendor with a slug of the form `<tier>[.<n>]-<effort>`, for example `judgment-max` or `implementation-xhigh`.
- Verified by: A test that looks for a product name in each Markdown file of each ported skill.
- Limits: The model setup skill names example products, because it sorts the detected families into tiers.

**SK-17.** If a platform skill has the name of a new ported skill, then the port MUST stop and write no skill.
<!-- id: SRS-SK-17 | sdd: SDD-13.6 -->

- On failure: The port names the skill on the error stream.
- Verified by: A test with a skill of a different plugin that has the name of a vendor skill.

**SK-18.** When a caller names a role or a tier slug, the model resolver MUST print one model and one effort for the named runtime.
<!-- id: SRS-SK-18 | sdd: SDD-13.9 -->

- Actor: A skill, the loop, the role launcher, a Pi seat and the advice tool.
- Behavior: `pstack-model resolve '<role>' --runtime <name>` prints the model, a tab and the effort: the first family of the tier that the runtime can run. The effort is the last part of the slug (max, xhigh, high, medium, low) or empty.
- Verified by: Tests of the roles and the slugs for each runtime, of a panel role with `--all`, and of the two words for the parent model.
- Limits: A concrete model name passes through with no tier. With `--all` the resolver prints one line for each slug of the role line, and `inherit` stands for the model of the parent chat unless `--no-inherit` is given.

**SK-19.** The model resolver MUST print only a model that the named runtime can run.
<!-- id: SRS-SK-19 | sdd: SDD-13.9 -->

- Behavior: The Claude runtime runs only a Claude family, the Codex runtime only a Codex family, and the OpenRouter runtime only an OpenRouter family. The Pi runtime runs an OpenRouter family, a Pi provider and the OpenAI subscription, and never a Claude family.
- Verified by: Tests for each runtime, with a tier that holds only subscription families for the Pi runtime and for the OpenRouter runtime.
- Limits: With no named runtime, each family passes.

**SK-20.** If no model of the line runs on the named runtime, then the model resolver MUST print nothing and exit with 1.
<!-- id: SRS-SK-20 | sdd: SDD-13.9 -->

- Behavior: Before it stops, the resolver tries the default line of the role when the line of the owner gave no model.
- On failure: A caller, for example the start of a Pi seat, refuses to start and names the role.
- Verified by: A test with a Codex model for the Claude runtime, and a test with a parent word that the caller refuses.

**SK-21.** The model resolver MUST take each line from the user's file, else from the machine's file, else from the defaults.
<!-- id: SRS-SK-21 | sdd: SDD-13.8 -->

- Behavior: A line of the user's file replaces only the same tier line or role line. Each user of the machine reads the same machine file.
- Observable: `pstack-model source '<role>'` prints the file that states the line, or `default`.
- Verified by: Tests with a machine file, with a user file that replaces one line, with no file, and with a second user.

**SK-22.** If a line of a model file has a wrong form, then the model resolver MUST report it and ignore it.
<!-- id: SRS-SK-22 | sdd: SDD-13.8 -->

- Behavior: A line has the form `key: value`. An empty line and a comment line are permitted.
- On failure: The resolver prints the file and the line number on the error stream, and the other lines apply.
- Verified by: A test with a line that has no colon and a line that has no value.

**SK-23.** A tier slug with a family number MUST resolve to the family of that number among the families that the runtime runs.
<!-- id: SRS-SK-23 | sdd: SDD-13.9 -->

- Behavior: `judgment.2-max` is the second family of the judgment tier in the sequence of the tier line.
- Verified by: A test of a panel role for all runtimes and for the Claude runtime, and a test of the two overseer roles of a rig.
- Limits: When the runtime runs fewer families than the number, the count starts again at the first family.

**SK-24.** When the owner asks to show the model lines, the model resolver MUST print each line in force with its source file.
<!-- id: SRS-SK-24 | sdd: SDD-13.8 -->

- Behavior: `pstack-model show` prints each tier line and each role line, a tab, and the path of the file or `default`.
- Verified by: A test with one line in the machine file and one default line.

**SK-25.** Each tier of the default model file MUST list its OpenRouter families before the subscription families.
<!-- id: SRS-SK-25 | sdd: SDD-13.8 -->

- Behavior: Each role of the default file resolves for the Pi runtime and for the OpenRouter runtime. The model setup skill shows the same default file as `pstack-model defaults` prints.
- Verified by: Tests of the default tiers with no file, a test of each default role for the two runtimes, and a test that compares the setup skill with the defaults.
- Limits: The start lines of the three general roles name the OpenAI subscription and do not resolve for the OpenRouter runtime.

**SK-26.** Each tier slug that a ported skill names MUST resolve to a model with the default model file.
<!-- id: SRS-SK-26 | sdd: SDD-13.9 -->

- Behavior: The slugs come from the port. The default tiers are `judgment`, `implementation`, `mechanical` and `overseer`.
- Verified by: A test that collects each slug from the Markdown files of the ported skills and resolves it.

**SK-37.** The decision log helper MUST append each decision as one row of a tab-separated file.
<!-- id: SRS-SK-37 | sdd: SDD-13.14 -->

- Actor: An agent that follows the show-me-your-work skill.
- Behavior: A row has a time stamp in UTC and five cells: phase, decision, why, evidence and result. The helper writes the header on first use and never truncates the file.
- On failure: With a wrong count of arguments the helper prints its usage and exits with 1.
- Verified by: A run of the helper with a cell that holds a tab and a cell that starts with `=`.
- Limits: A tab or a line break in a cell becomes a space. A cell that starts with `=`, `+`, `-` or `@` gets a quote mark in front, so that a spreadsheet does not read it as a formula.

**SK-38.** If a plan file breaks the plan form, then the plan check MUST print each fault with its line and exit with 1.
<!-- id: SRS-SK-38 | sdd: SDD-13.15 -->

- Actor: An agent that follows the Multi-phase plan playbook of the engineering mode.
- Behavior: The check reads one Markdown plan and examines its sections, the blocks of each pull request section, its check boxes and its punctuation. It prints one summary line for each pull request section.
- Observable: A fault has the form `file:line: message` on the error stream, and a plan with no fault gives the exit code 0.
- Verified by: A run of the check on a good plan and on a plan with a missing block.

**SK-39.** The worktree audit MUST print one row for each linked worktree with a proposed bucket.
<!-- id: SRS-SK-39 | sdd: SDD-13.15 -->

- Actor: An agent that follows the Worktree cleanup playbook of the engineering mode.
- Behavior: A row has the size, the age, the merge state, the uncommitted work, the remote state, the pull request, the last chat and the path. The audit deletes no worktree and changes no file of a worktree.
- Verified by: A run of the audit in a repository with one clean worktree and one changed worktree.
- Limits: The buckets are `hold-wip`, `hold-open-pr`, `verify-recent-chat`, `safe` and `review`. The platform copy reads file times on Linux and on macOS.

**SK-40.** The orchestration command MUST keep the state of one orchestrated program as plain files in one store folder.
<!-- id: SRS-SK-40 | sdd: SDD-13.16 -->

- Actor: The coordinator and the workers of the Orchestrate playbook of the engineering mode.
- Behavior: The store holds the work units, the verification records, the inbox pointers, the decision gates, the standing orders and the frontier. One process writes at a time: a lock file names the holder, and `--force` takes the lock.
- Observable: `orch status` writes a status file and prints a summary, and `--json` prints full rows.
- On failure: A usage fault or a store fault gives the exit code 1, and a record that is not found gives 2.
- Verified by: The vendor tests of the store and of the command, which run with `bun test`.
- Limits: `orch frontier set` needs the `gt` command, which the platform does not install.

**SK-41.** Where the port lists a path of a vendor skill as left out, the port MUST NOT copy that path.
<!-- id: SRS-SK-41 | sdd: SDD-13.6 -->

- Behavior: The left-out list is one of the declared changes of the port. It holds the pull request watcher of the engineering mode, which no playbook of this platform calls.
- Observable: The port check passes while the path is absent from the ported skill and present in the vendor copy.
- On failure: If the vendor copy does not hold a left-out path, the port stops with an error and writes no skill.
- Verified by: A test that looks for each left-out path in the vendor copy, in the ported skill and in the text of each file of the ported skill.

**SK-47.** Each ported skill MUST keep its listed name and the invocation flag of its source file.
<!-- id: SRS-SK-47 | sdd: SDD-13.6 -->

- Behavior: A home links a skill by its name, and a person starts it with a slash and that name. The list of the ported skills holds 46 names; the front door skill has the platform name `raspy`. The flag that stops a start by the model comes from the front matter of the vendor file or of the overlay file.
- Observable: Each ported skill has the flag, except the writing skill and the TypeScript skill, whose overlays remove it. The model setup skill has no flag in the vendor copy, and its overlay adds one.
- Verified by: A test that compares the skill folders with the list, and reads the name and the flag of each front matter.
- Limits: A newer vendor copy can add or remove a skill; the list and the test then change with the port.

**SK-48.** The overlays and the platform map MUST name the owner, the roles and the machine only by general terms.
<!-- id: SRS-SK-48 | sdd: SDD-13.7 -->

- Behavior: The general terms are the owner, the general role names and the machine layer. A path of a skill is a path of the home or of the install of raspy.
- Verified by: The private check of the repository, and a test that reads the stub playbooks and each Markdown file of the ported skills.
- Limits: The vendor copy keeps its text. A command of a machine layer is named by its command name.
