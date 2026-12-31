# implement

Build the issues of one goal, and make a new repository from templates.

| Part | What it does |
| --- | --- |
| `skills/implement` | One short text: a subagent for each ready issue in its own worktree, one goal branch, the full check after each join, one review at the end. The tier decides the end: the base at tier 1, one pull request that the owner merges at tiers 2 and 3, the finished branch with no remote. Adapted from the skills implement-spec and tdd by Matt Pocock (MIT). |
| `skills/new-repo`, `bin/new-repo` | Make a repository from `templates/`: instruction files, a check script, a version script and GitHub files. `AGENTS.md` of the new repository states the source control tier and the issue tracker. The option `--register` is for a machine that has a registry of its repositories (`~/.config/raspy/repos.conf`). |
| `templates/` | The files of a new repository. |
| `github/rulesets/` | Branch rules for GitHub, for each tier: `main-tier1`, `main-tier2`, and `main` with `develop` at tier 3. |
| `runbooks/new-repo.md` | The command, the settings of GitHub that are done by hand, and the first change. |

The plugin has no program for workers and no land command. The issues are on the tracker of the repository: GitHub issues, or files in `docs/tasks/` (the skill `intake` of the plugin `method`).

## Tests

```
python3 -m unittest discover -s tests -p 'test_*.py'
```
