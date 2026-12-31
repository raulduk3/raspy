# Source control

Each repository has one tier: a number from 0 to 4. The tier sets the refs (the branches and tags) that an agent makes, the way a change gets into the base branch, and the use of the forge (the service that holds the remote repository, for example GitHub). It is the same for each agent and each client.

## Tiers

| Tier | Kind | Refs | Landing |
| --- | --- | --- | --- |
| 0 | No git | None | None |
| 1 | Solo trunk: one person, one branch | None. Work on the base. | An agent can fast-forward the base and push `main` or `master`. A push of `develop` is refused. |
| 2 | Personal shared | One goal branch | One pull request. The owner merges. |
| 3 | Protected company | One goal branch | One push, then one draft pull request, or one push to a bare repository. The owner merges. No tool or model attribution. |
| 4 | Fork | One `local/*` patch branch | Never push upstream. |

Use tier 1 for a repository where you work alone and push the base branch yourself.

The guards have the same rules at tiers 2 and 4. The rule "never push upstream" of tier 4 is an instruction to the agent; no guard knows which remote is the upstream.

## Where the tier comes from

`lib/raspy_rules/tiers.py` finds the tier in this sequence:

1. the line of the repository in the registry, `~/.config/raspy/repos.conf`;
2. the line `Source control tier: N` in `AGENTS.md` in the root of the repository, with N from 1 to 4;
3. the default: tier 3 for a Git checkout, tier 0 for a folder with no Git.

Only the owner changes a tier. An agent does not write these lines without the word of the owner.

Before you work in a repository of a different person, read its `AGENTS.md`: its line gives the tier when your registry has no line for the repository. A line in your registry wins.

### The line in AGENTS.md

The line starts at the start of a line of the file. Text can follow the number:

```
Source control tier: 1
```

`new-repo` of the plugin `implement` writes this line into each repository that it makes.

### The line in the registry

The registry is a text file with one line for each repository. Make the folder `~/.config/raspy` and the file when they do not exist. An example for a local folder:

```
me/project ~/code/project local tier=1
```

The form is `owner/repo checkout local|owner|bot [base] [key=value ...]`:

| Field | Meaning |
| --- | --- |
| `owner/repo` | The name of the repository, with one slash. For a repository with no remote, use a name of your choice, for example `me/project`. |
| `checkout` | The path of the folder. It can start with `~`. It holds no space. |
| `local`, `owner` or `bot` | Who uses the forge for this repository: nobody (`local`), the account of the owner, or an account of a program. |
| `base` | The base branch. Optional. |
| `tier=0` to `tier=4` | The tier. With no such key, tier 3. |
| `off=git`, `off=check`, `off=git,check` | Turn a guardrail off for this repository: the Git rules, or the check at a stop. |
| `forge=github\|bare\|none`, `tracker=files\|github` | Facts for the skills. No guard reads them. |

No guard reads the mode or the base either. The guards use the path, `tier` and `off`.

A line with a fault is not read. `tiers.py` prints the fault with the file and the line number, and each refusal that depends on the tier gives it also. The good lines still apply. While the registry has a fault, a repository with no good line gets tier 3, also when its `AGENTS.md` gives a different tier, because the fault can hide its line.

### Find the tier of a folder

```bash
python3 lib/raspy_rules/tiers.py <path>
```

Run it in the folder of this plugin. It prints one `key=value` line for each fact. `tier` is the tier, `source` is `repos.conf`, `AGENTS.md`, `default` or `fault`, and `note` is the sentence that a refusal gives.

## Rules for each agent

The session entry (the skill `develop`) lists the rules R1 to R10 and defines the words. In short: find the tier first, make the fewest refs, never amend, rebase or force-push, write commit, pull request and issue text in ASD-STE100, and use the forge only when the tier requires it.

A branch with a name `wip/*` is never pushed. Rename it to `type/slug` before a push.

## Three layers of enforcement

1. **Client guards.** The guards of Claude Code, Codex, Pi and Antigravity refuse a push of a protected branch at tiers 2 to 4, a force push, a rewrite of history, a merge into a protected ref, a `gh api` merge, and the deletion of the branch or worktree of another session. In a worktree where another live Claude Code or Codex process works, they also refuse a command that moves HEAD or the index. Read other refs with `git show` and `git diff`.
2. **Global Git hooks** (`hooks/git/`). They refuse a push of a protected ref at tiers 2 to 4, a force push, a push of a `wip/*` ref, and at tier 3 a commit with an AI attribution trailer. They work for each local client and for a terminal, so they also apply to a push that you type. Only `ai-guardrails install` turns them on; the plugin alone does not.
3. **Server rules.** Branch rules on the forge or the bare repository can refuse the same pushes for cloud agents. You set them there; no part of raspy makes them.

## The full check at a stop

The Stop hook of Claude Code (`hooks/stop-check.sh`) runs the full check through `hooks/check-once.sh` when a session stops in a tree with changes or commits that are not pushed. A tree that passed before costs nothing.

The full check is the one command that examines the whole repository: `bin/check`, else the script `check` of `package.json`, else `scripts/check`. A repository with none of them has no check, and the hook does nothing. The file `~/.config/raspy/env.d/<folder>.sh` can give a different command (`export RASPY_CHECK=...`) and the variables that the check needs.
