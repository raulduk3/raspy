### Opening a PR

Run this at the end of each other playbook. A pull request exists only where the tier asks for one. Read the tier first, from the line of the repository in `~/.config/raspy/repos.conf`.

| Tier | What you do |
| --- | --- |
| 1 | No pull request, no branch. Commit on `main`. |
| 2 | No pull request. Write the description in `.worker-pr.md`. The owner lands the goal branch. |
| 3 | Push the goal branch one time. Open one draft pull request. With no forge, push one time to the bare repository. The owner merges. |
| 4 | Never push upstream. Stay on the `local/*` patch branch. |

- **Commits.** Commit small and often in your own worktree. A correction is a new commit. One goal has one branch.
- **Text.** Write in plain technical English (ASD-STE100). The title is `type(scope): subject`, with type `feat`, `fix`, `docs`, `refactor`, `test`, `chore` or `perf`. Run the skill `no-comments` before review.
- **Description.** Write a briefing, not a history. Use these sections in sequence and omit an empty one: `## Why`, `## Scope`, `## Tradeoffs`, `## Blast Radius`, `## Verification`. A performance change gives one primary number with its unit.
- **Forge.** Use `gh` only when the tier requires it. Make one call for each fact, with `--json` and `-q`. Do not poll CI. Post no status comment. Edit the description.
