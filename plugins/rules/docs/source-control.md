# Source control

Each repository has one tier in `~/.config/raspy/repos.conf`. The tier sets the refs, the landing and the forge use for each agent and each client.

A line of the registry is `owner/repo checkout local|owner|bot [base] tier=N [forge=github|bare|none] [tracker=files|github] [off=git,check]`. Find the tier of a folder: `python3 lib/raspy_rules/tiers.py <path>` in this plugin. A repository with no line follows tier 3. `off=` turns a guardrail off for one repository: `git` (the Git rules) or `check` (the check at a stop).

## Tiers

| Tier | Kind | Refs | Landing |
| --- | --- | --- | --- |
| 0 | No git | None | None |
| 1 | Solo trunk | None. Work on the base. | An agent can fast-forward and push the base. |
| 2 | Personal shared | One goal branch | One pull request. The owner merges. |
| 3 | Protected company | One goal branch | One push, then one draft pull request, or one push to a bare repository. The owner merges. No tool or model attribution. |
| 4 | Fork | One `local/*` patch branch | Never push upstream. |

## Rules for each agent

The session entry (the skill `develop`) lists the rules R1 to R10. In short: find the tier first, make the fewest refs, never amend, rebase or force-push, write commit, pull request and issue text in ASD-STE100, and use the forge only when the tier requires it.

A desktop session uses a `wip/*` branch. Never push it. Rename it to `type/slug` before a push.

## Three layers of enforcement

1. **Global git hooks** (`hooks/git/`). They refuse a push of a protected ref at tiers 2 to 4, a force push, a push of a `wip/*` ref, and at tier 3 a commit with an AI attribution trailer. They work for each local client and for a terminal.
2. **Server rules.** Branch rules on the forge or the bare repository refuse the same pushes for cloud agents.
3. **Client guards.** The guards of Claude Code, Codex, Pi and Antigravity refuse a merge into a protected ref, a `gh api` merge, and the deletion of the branch or worktree of another session. In a worktree where another live Claude Code or Codex process works, they also refuse a command that moves HEAD or the index. Read other refs with `git show` and `git diff`.

## The full check at a stop

The Stop hook of Claude Code (`hooks/stop-check.sh`) runs the full check through `hooks/check-once.sh` when a session stops in a tree with changes or commits that are not pushed. A tree that passed before costs nothing.

The check is `bin/check`, else the script `check` of `package.json`, else `scripts/check`. The file `~/.config/raspy/env.d/<folder>.sh` can give a different command (`export RASPY_CHECK=...`) and the variables that the check needs.
