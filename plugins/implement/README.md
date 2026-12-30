# implement

Build the tickets of one specification, and make a new repository from templates.

| Part | What it does |
| --- | --- |
| `skills/implement` | One short text: a subagent for each ready ticket in its own worktree, one integration branch, the full check after each join, one review at the end, one pull request. The owner merges. Adapted from the skills implement-spec and tdd by Matt Pocock (MIT). |
| `skills/new-repo`, `bin/new-repo` | Make a repository from `templates/`: instruction files, a check script, a version script and GitHub files. `--register` adds its line to `~/.config/raspy/repos.conf`. |
| `templates/` | The files of a new repository. |
| `github/rulesets/` | Branch rules for GitHub: `main` and `develop`. |
| `runbooks/new-repo.md` | The steps after `new-repo` for a repository on GitHub. |

The plugin has no program for workers, no task files and no land command. A goal lands through a pull request.

## Tests

```
python3 -m unittest discover -s tests -p 'test_*.py'
```
