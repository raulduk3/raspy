# raspy

Skills and small tools for work with coding agents (Claude Code, Codex, Pi and Antigravity). The skills follow pstack by Lauren Tan and the skills of Matt Pocock: each skill is one short text, and no program stands between the owner and the agent.

## Plugins

| Plugin | What it does |
| --- | --- |
| [`method`](plugins/method) | 31 skills. `raspy` is the entry: it takes a goal through `intake` and `implement`, and it sends one change to a playbook and to the skills for design, proof, writing and learning. |
| [`spec`](plugins/spec) | A specification tree for a project: requirements, design, code and tests in one chain, and a check (`raspy-spec`) that finds where they differ. |
| [`implement`](plugins/implement) | The skill `implement` builds the issues of one goal with subagents on one integration branch. The skill `new-repo` makes a repository from templates. |
| [`rules`](plugins/rules) | The rules of each agent session: a source control tier for each repository, a guard for shell commands and secret files, Git hooks, a check at a stop, and the session entry `develop`. |
| [`sessions`](plugins/sessions) | One title format for the sessions of Claude Code, Codex and Pi, and the account commands. |
| [`calc`](plugins/calc) | A calculator for agents: exact arithmetic, an exact solver for integer programs and signed receipts (`raspy-calc`). |

## The work in five steps

The owner types `/raspy` and a goal, and names no other skill.

1. Intake: the agent asks questions until no decision is open, then writes one goal and its issues on the tracker of the repository.
2. Choose: the owner says which issues to implement.
3. Implement: one subagent builds each issue in its own worktree, on one integration branch; an issue changes the specification, the code and the tests together.
4. Review: one review of the full diff and one run of the check.
5. Merge: the owner reads the pull request and merges it.

One change that needs no issues goes through the same skill.

## Install

In Claude Code, add the marketplace one time:

```
/plugin marketplace add raulduk3/raspy
```

Then install each plugin that you use:

```
/plugin install method@raspy
/plugin install spec@raspy
/plugin install implement@raspy
/plugin install rules@raspy
/plugin install sessions@raspy
/plugin install calc@raspy
```

`method`, `spec`, `implement` and `calc` need no other plugin. `sessions` uses the code of `rules`. The installer `ai-guardrails` of `rules` equips a home for Codex, Pi and Antigravity; see [plugins/rules/README.md](plugins/rules/README.md) and [plugins/rules/docs/second-machine.md](plugins/rules/docs/second-machine.md).

## Settings

The settings are in `~/.config/raspy`. The file `repos.conf` holds one line for each repository with its tier; see [plugins/rules/docs/source-control.md](plugins/rules/docs/source-control.md). The variables have the prefix `RASPY_`. `RASPY_HOME` names the raspy tree; with no value, each command uses the tree that holds its plugin.

## Layout

```
.claude-plugin/marketplace.json   the list of the plugins
plugins/NAME/                     one plugin: skills/, and where it has them bin/, lib/, hooks/, tests/, docs/
bin/check                         the check of the repository
.private-allow                    the exceptions of the private check
```

## Check

```
bin/check
```

The check first runs the private check (`raspy-private` of the plugin `rules`): it fails when a file, a path name or a new commit holds a home path of a person, a private network address, an account address or a word of the word list of the owner. The word list is a file outside the repository, and the file `.private-allow` gives the exceptions. Then the check runs, for each plugin, the syntax check of its shell scripts, its tests and its `.mjs` check files. Then it validates the marketplace and each plugin manifest. It needs Bash, Git and Python 3. It runs the `.mjs` files when the `node` command is present, and it validates the manifests when the `claude` command is present.

The workflow `.github/workflows/check.yml` runs the same check for a pull request into `main` and for each push of `main`. The owner can also start it by hand. It needs GitHub Actions on for the repository, with the actions that GitHub owns permitted.

## License

MIT. See [LICENSE](LICENSE).

The skills of the plugin `method` are adapted from pstack by Lauren Tan and from the skills of Matt Pocock, which are also MIT. Their copyright lines and the license text are in [plugins/method/NOTICE](plugins/method/NOTICE).
