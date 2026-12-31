# raspy

Skills and small tools for work with coding agents (Claude Code, Codex, Pi and Antigravity). The skills follow pstack by Lauren Tan and the skills of Matt Pocock: each skill is one short text, and no program stands between the owner and the agent.

raspy sets one development flow for each person and each client. It requires no provider and no model. It holds no account, no role and no setting of one machine: a machine layer can add those through the documented settings.

## Plugins

| Plugin | What it does |
| --- | --- |
| [`method`](plugins/method) | 31 skills. `raspy` is the entry: it takes a goal through `intake` and `implement`, and it sends one change to a playbook and to the skills for design, proof, writing and learning. |
| [`spec`](plugins/spec) | A specification tree for a project: requirements, design, code and tests in one chain, and a check (`raspy-spec`) that finds where they differ. |
| [`implement`](plugins/implement) | The skill `implement` builds the issues of one goal with subagents on one integration branch. The skill `new-repo` makes a repository from templates. |
| [`rules`](plugins/rules) | The rules of each agent session: a source control tier for each repository, a guard for shell commands and for a change of a secret file, Git hooks, a check at a stop, and the session entry `develop`. A machine can add its own rules. |
| [`sessions`](plugins/sessions) | One title format for the sessions of Claude Code, Codex, Pi and Antigravity. A setting selects the fields of a title. |
| [`calc`](plugins/calc) | A calculator for agents: exact arithmetic, an exact solver for integer programs and signed receipts (`raspy-calc`). |

## The work in five steps

The owner types `/raspy` and a goal, and names no other skill. From a plugin install the name can be `/method:raspy`.

1. Intake: the agent asks questions until no decision is open, then writes one goal and its issues on the tracker of the repository.
2. Choose: the owner says which issues to implement.
3. Implement: the session that coordinates (the overseer) starts one subagent for each issue in its own worktree, on one goal branch; an issue changes the specification, the code and the tests together. The tracker holds the state of each issue, so a new session can continue from it.
4. Review: one review of the full diff and one run of the check.
5. Merge: the owner reads the result and merges it. The tier of the repository says how: on the base with no pull request at tier 1, through one pull request at tiers 2 and 3.

One change that needs no issues goes through the same skill, with one playbook. A goal that is too large for one branch splits into goals; there is no plan file.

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

Each plugin works alone. A skill that can use a part of a different plugin (`raspy-calc`, `raspy-spec`, the guard) says what to do without it. To build with skills, `method` and `implement` are sufficient.

Claude Code loads the hooks of a plugin itself. Codex, Pi and Antigravity have no plugin install: from a clone, `ai-guardrails install` of `rules` puts the guard into their homes, and `ai-title install` of `sessions` puts the title hooks there. See [plugins/rules/README.md](plugins/rules/README.md), [plugins/rules/docs/second-machine.md](plugins/rules/docs/second-machine.md) and [plugins/sessions/README.md](plugins/sessions/README.md).

## Settings

No setting is necessary. A repository states its tier in one line of its `AGENTS.md`: `Source control tier: N`. With no such line a Git repository has tier 3, the strictest tier for work with a pull request; see [plugins/rules/docs/source-control.md](plugins/rules/docs/source-control.md). A machine with many repositories can keep a registry instead, `~/.config/raspy/repos.conf`, and its line wins. The variables have the prefix `RASPY_`. `RASPY_HOME` names the raspy tree; with no value, each command uses the tree that holds its plugin.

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
