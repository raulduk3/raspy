### Opening a PR

Run this at the end of a playbook that changes files. The skill `implement` ends a goal with the same table. The tier decides if a pull request exists. Find the tier first: the line of the repository in `~/.config/raspy/repos.conf`, else the line `Source control tier: N` of `AGENTS.md` in the repository root, else tier 3. A folder with no Git is tier 0.

The base is the branch that receives the work: the branch in the `repos.conf` line, else `develop` at tier 3 where that branch exists, else the default branch.

| Tier | Kind | What you do |
| --- | --- | --- |
| 0 | No Git | No commit and no branch. Tell the owner which files changed. |
| 1 | Solo trunk | No pull request. At tier 1 one change is made on the base. A goal with parallel issues uses one local goal branch that is never pushed, and the base then moves to it by a fast-forward. You can push the base. |
| 2 | Personal shared | Push the one goal branch and open one pull request. The owner merges. |
| 3 | Shared project | Push the one goal branch one time and open one draft pull request. On a bare repository with no Git host, make the push only. The owner or the project merges. |

With no remote at tiers 2 and 3, stop at the finished branch. Tell the owner the name of the branch and the commands that merge it: `git switch <base>`, then `git merge --no-ff <branch>`.

#### A project of other people

Tier 3 works for each project, public or company. The project does not need raspy, a specification or a line of it.

1. Read `CONTRIBUTING.md`, `AGENTS.md` and the pull request template of the project first. Their rules for the base, the branch name, the commits, the language, the sign-off and the checks win over the form of this playbook.
2. Add no file of raspy to the project: no tier line, no `docs/tasks/`, no specification. The tier goes into `repos.conf` of the owner, and the tracker is `private`.
3. Cut the branch from the base of the project, after a fetch. Push it to the project where the owner can write there, else to the fork of the owner. With no fork, ask before you make one.
4. Other people see the pull request. Show its title and description to the owner, and open it after the yes.
5. Stop and tell the owner where the project needs a step that raspy refuses: a rebase, a force push, or a line that says that a tool helped. The owner does that step.

#### The form

- **Commits.** Commit small and often in your own worktree. A correction is a new commit. One goal has one branch.
- **Text.** Write in plain technical English (ASD-STE100). The title is `type(scope): subject`, with type `feat`, `fix`, `docs`, `refactor`, `test`, `chore` or `perf`. Run the skill `no-comments` before review.
- **Description.** Write a briefing, not a history. Where the repository has a pull request template (for example `.github/pull_request_template.md`), use its sections. With no template, use these sections in sequence and omit an empty one: `## Why`, `## Scope`, `## Tradeoffs`, `## Blast Radius`, `## Verification`. A performance change gives one primary number with its unit.
- **Git host.** Use the command of the Git host (for example `gh` on GitHub) only when the tier requires it. Make one call for each fact, and ask only for the fields that you need. Do not poll CI. Post no status comment. Edit the description.
