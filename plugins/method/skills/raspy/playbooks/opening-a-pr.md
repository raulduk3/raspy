### Opening a PR

Run this at the end of a playbook that changes files. The skill `implement` ends a goal with the same table. The tier decides if a pull request exists. Find the tier first: the line of the repository in `~/.config/raspy/repos.conf`, else the line `Source control tier: N` of `AGENTS.md` in the repository root, else tier 3. A folder with no Git is tier 0.

The base is the branch that receives the work: the branch in the `repos.conf` line, else `develop` at tier 3 where that branch exists, else the default branch.

| Tier | Kind | What you do |
| --- | --- | --- |
| 0 | No Git | No commit and no branch. Tell the owner which files changed. |
| 1 | Solo trunk | No pull request. At tier 1 one change is made on the base. A goal with parallel issues uses one local goal branch that is never pushed, and the base then moves to it by a fast-forward. You can push the base. |
| 2 | Personal shared | Push the one goal branch and open one pull request. The owner merges. |
| 3 | Protected company | Push the one goal branch one time and open one draft pull request. On a bare repository with no forge, make the push only. The owner merges. |
| 4 | Fork | Never push upstream. Stay on the `local/*` patch branch. |

With no remote at tiers 2 and 3, stop at the finished branch. Tell the owner the name of the branch and the commands that merge it: `git switch <base>`, then `git merge --no-ff <branch>`.

- **Commits.** Commit small and often in your own worktree. A correction is a new commit. One goal has one branch.
- **Text.** Write in plain technical English (ASD-STE100). The title is `type(scope): subject`, with type `feat`, `fix`, `docs`, `refactor`, `test`, `chore` or `perf`. Run the skill `no-comments` before review.
- **Description.** Write a briefing, not a history. Where the repository has a pull request template (for example `.github/pull_request_template.md`), use its sections. With no template, use these sections in sequence and omit an empty one: `## Why`, `## Scope`, `## Tradeoffs`, `## Blast Radius`, `## Verification`. A performance change gives one primary number with its unit.
- **Forge.** Use the command of the forge (for example `gh` on GitHub) only when the tier requires it. Make one call for each fact, and ask only for the fields that you need. Do not poll CI. Post no status comment. Edit the description.
