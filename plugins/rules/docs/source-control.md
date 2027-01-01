# Source control

Each repository has one tier: a number from 0 to 3. The tier sets the refs (the branches and tags) that an agent makes, the way a change gets into the base branch, and the use of the Git host (the service that holds the remote repository, for example GitHub). It is the same for each agent and each client.

## Tiers

| Tier | Kind | Refs | Landing |
| --- | --- | --- | --- |
| 0 | No git | None | None |
| 1 | Solo trunk: one person, one branch | None. Work on the base. | An agent can fast-forward the base and push `main` or `master`. A push of `develop` is refused. |
| 2 | Personal shared | One goal branch | One pull request. The owner merges. |
| 3 | Shared project | One goal branch | One push, then one draft pull request, or one push to a bare repository. The owner or the project merges. No tool or model attribution. |

Use tier 1 for a repository where you work alone and push the base branch yourself.

Tier 3 is for each project that you share: public or company, yours or of other people. The project does not need raspy. For a project of other people:

- Put the tier into your registry, not into a file of the project. With no line, a Git repository has tier 3 already, unless its own `AGENTS.md` gives a tier.
- The goals and the issues stay outside the project, with the tracker `private`.
- The contribution rules of the project win over the form of raspy.
- The branch goes to your fork where you cannot push to the project.

The playbook `opening-a-pr` of the plugin `raspy-skills` gives the steps. An older registry line with `tier=4` (a fork) counts as tier 3.

## Where the tier comes from

`lib/raspy_rules/tiers.py` finds the tier in this sequence:

1. the line of the repository in the registry, `~/.config/raspy/repos.conf`;
2. the line `Source control tier: N` in `AGENTS.md` in the root of the repository, with N from 1 to 3, as the last commit holds it;
3. the default: tier 3 for a Git checkout, tier 0 for a folder with no Git.

Only the owner changes a tier, and the guards enforce this rule. An agent cannot write or commit the line, or write the registry. To set the tier, write the line and commit it in a terminal that no agent runs:

```bash
echo 'Source control tier: 1' >> AGENTS.md && git add AGENTS.md && git commit -m 'docs: Set the source control tier'
```

A line with no commit has no effect. [guard-limits.md](guard-limits.md) gives the limits of this protection.

Before you work in a repository of a different person, read its `AGENTS.md`: its line gives the tier when your registry has no line for the repository. A line in your registry wins.

### The line in AGENTS.md

The line starts at the start of a line of the file. Text can follow the number:

```
Source control tier: 1
```

`new-repo` of the plugin `raspy-skills` writes this line into each repository that it makes.

### The line in the registry

The registry is a text file with one line for each repository. Make the folder `~/.config/raspy` and the file when they do not exist. An example for a local folder:

```
me/project ~/code/project tier=1
```

The form is `owner/repo checkout [base] [key=value ...]`:

| Field | Meaning |
| --- | --- |
| `owner/repo` | The name of the repository, with one slash. For a repository with no remote, use a name of your choice, for example `me/project`. |
| `checkout` | The path of the folder. It can start with `~`. It holds no space. |
| `base` | The base branch. Optional. The skills read it. |
| `tier=0` to `tier=3` | The tier. With no such key, tier 3. |
| `off=git`, `off=check`, `off=git,check` | Turn a guardrail off for this repository: the Git rules, or the check at a stop. |
| `tracker=files`, `tracker=github`, `tracker=private` | The place of the goals and the issues. `private` is a folder outside the repository. With no value, tier 3 has `private` and each other tier has `files`. The skills read it. |

The guards read the path, `tier` and `off`. A line can hold more: a word `local`, `owner` or `bot` after the checkout, and other keys. The reader ignores them, so a line of an older release stays good.

A line with a fault is not read. `tiers.py` prints the fault with the file and the line number, and each refusal that depends on the tier gives it also. The good lines still apply. A repository that the line with the fault names gets tier 3, also when its `AGENTS.md` gives a different tier. The fault changes no other repository.

### Find the tier of a folder

```bash
python3 lib/raspy_rules/tiers.py <path>
```

Run it in the folder of this plugin. It prints one `key=value` line for each fact. `tier` is the tier, `source` is `repos.conf`, `AGENTS.md`, `default` or `fault`, and `note` is the sentence that a refusal gives.

## Rules for each agent

The session entry (the skill `develop`) lists the rules R1 to R10 and defines the words. In short: find the tier first, make the fewest refs, never amend, rebase or force-push, write commit, pull request and issue text in ASD-STE100, and use the Git host only when the tier requires it.

A branch with a name `wip/*` is never pushed. Rename it to `type/slug` before a push.

## Three layers of enforcement

1. **Client guards.** The guards of Claude Code, Codex, Pi and Antigravity refuse a push of a protected branch at tiers 2 and 3, a force push, a rewrite of history, a merge into a protected ref, a `gh api` merge, and the deletion of the branch or worktree of another session. In a worktree where another live agent works, they also refuse a command that moves HEAD or the index. Read other refs with `git show` and `git diff`.
2. **Global Git hooks** (`hooks/git/`). They refuse a push of a protected ref at tiers 2 and 3, a force push, a push of a `wip/*` ref, and at tier 3 a commit with the attribution of a tool, of each maker. They work for each local client and for a terminal, so they also apply to a push that you type. Only `ai-guardrails install` turns them on; the plugin alone does not.
3. **Server rules.** Branch rules on the Git host or the bare repository can refuse the same pushes for cloud agents. You set them there; no part of raspy makes them.

## The full check at a stop

The hook `hooks/stop-check.sh` runs the full check through `hooks/check-once.sh` when a session stops in a tree with changes or commits that are not pushed. Claude Code has this hook; in a different client the agent runs the check itself (rule R7). A tree that passed before costs nothing.

The full check is the one command that examines the whole repository: `bin/check`, else the script `check` of `package.json` (with bun, pnpm or yarn when the repository has its lock file, else with npm), else `scripts/check`. A repository with none of them has no check, and the hook does nothing. The file `~/.config/raspy/env.d/<folder>.sh` can give a different command (`export RASPY_CHECK=...`) and the variables that the check needs. A machine can add its own rules for the check; see [machine-rules.md](machine-rules.md).
