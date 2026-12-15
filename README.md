# raspy

Small tools for work with coding agents (Claude Code, Codex and Pi). Each tool is a plugin in its own folder, with its commands, hooks, skills, tests and specification.

## Plugins

| Plugin | What it does |
| --- | --- |
| [`spec`](plugins/spec) | A specification tree for a project: requirements, design, code and tests in one chain. The command `raspy-spec` checks the tree and makes each change of a specification file. |
| [`rules`](plugins/rules) | The rules of each agent session. It gives each repository a source control tier, and its guard and Git hooks apply the rules of that tier. It also holds the project record (`raspy-project`) and a classifier for closed questions (`ai-jev`). |
| [`sessions`](plugins/sessions) | One title format and one index for the sessions of Claude Code, Codex and Pi. It also holds the account resolver with its usage record, and the menu `ai`. |
| [`loop`](plugins/loop) | One goal on one branch with a team of workers: task files and their schema, the goal forge (`raspy-loop`, `raspy-forge`), new repositories from templates (`new-repo`), and the adoption of an existing repository (the skill `adopt-repo`). |
| [`method`](plugins/method) | The engineering method: 46 skills that are ports of pstack by Lauren Tan, with `/raspy` as the front door. It also holds the port tool (`pstack-port`) and the model resolver (`pstack-model`). |

## Install

In Claude Code, add the marketplace one time:

```
/plugin marketplace add raulduk3/raspy
```

Then install each plugin that you use:

```
/plugin install spec@raspy
/plugin install rules@raspy
/plugin install sessions@raspy
/plugin install loop@raspy
/plugin install method@raspy
```

A plugin puts its commands on the command path of the session, and it adds its skills and its hooks.

The skills of the plugins are the working method: the session entry `develop` (plugin `rules`), the engineering mode `/raspy` with its playbooks and principles (plugin `method`), `intake`, `distill` and `spec-lint` (plugin `spec`), `loop`, `new-repo`, `adopt-repo` and `setup-rig` (plugin `loop`), and `development-workspace` (plugin `sessions`). The names of one machine are not in this repository: the session entry names the owner and the roles by general terms, and a machine gives its own names in one values file. See [plugins/rules/README.md](plugins/rules/README.md) and [plugins/rules/docs/roles.md](plugins/rules/docs/roles.md).

## How the plugins use each other

A plugin can use the code of a plugin below it, in this direction only:

```
loop  ->  sessions  ->  rules  ->  spec
```

Install the plugins that a plugin uses with it. `rules` needs `spec`; `sessions` needs `rules`; `loop` needs `sessions`, `rules` and `spec`. The plugin `loop` also starts `ai-account` and `ai-title` of `sessions` by name, so these commands must be on the command path.

The plugin `method` uses the code of no other plugin. The plugins `loop` and `sessions` start its command `pstack-model` by name, to get the model of a worker and of a session.

A command finds a plugin X that it uses in `<home>/plugins/X/lib`. `<home>` is the value of `RASPY_HOME` when it is set. Else it is the folder two levels above the plugin of the command, which is the root of this repository in a clone.

A machine can install raspy as `<root>/releases/<name>` with a link `<root>/current` to the active release. When the tree of a plugin is such a release folder and `<root>/current` resolves to it, the tree is named `<root>/current` in each path that a command writes into a home or a settings file: the Git hooks path, the links and the settings that `ai-guardrails` writes, and the paths that the loop writes. These paths then survive the next install. A checkout or a plugin cache keeps its own path.

Claude Code copies each plugin that it installs into its own cache folder, so in that case the folder two levels above a plugin is not a clone of this repository. Set `RASPY_HOME` to a clone of this repository when the plugins must use each other there.

## Hooks: one owner on each machine

A machine that is not the server gets the same skills, session entry and hooks with one command from a clone of this repository. See [plugins/rules/docs/second-machine.md](plugins/rules/docs/second-machine.md).

The plugins `rules` and `sessions` have hooks for Claude Code (`hooks/hooks.json`). Some machines install the same hooks through their settings files, for example with `ai-guardrails` or with the installer of `ai-title-bundle`. A settings file that holds the hooks of raspy also sets the variable `RASPY_HOOKS=settings` (the part `env` of `plugins/rules/hooks/claude-settings.hooks.json`). Each hook of a plugin starts with a check of this variable and does nothing when it is set. So a plugin that a project enables on such a machine adds its skills, and no hook runs two times.

## Settings and names

The settings of the tools are in `~/.config/raspy` for one user and in `/etc/raspy` for each user of the machine. Their state is in `~/.local/state/raspy`. Their variables have the prefix `RASPY_`. A machine layer gives its own places to the tools with the variables `RASPY_MACHINE_HOME`, `RASPY_MACHINE_SHARE` and `RASPY_MACHINE_CHECKOUT`. The README of each plugin lists the settings that it reads.

These names had the name `dev-platform` before: the folders `~/.config/dev-platform`, `~/.local/state/dev-platform` and `/etc/dev-platform`, a variable `DEV_PLATFORM_NAME`, the folder `dev-platform` in a Git folder, the folder `dev-platform-naming` of the naming installer, an identifier in stored data, the name of a secret, and the marks of a block in an instruction file. For one release a tool reads the older name where the machine does not have the new one, and it writes the new name. An identifier in stored data is the exception: the older identifier is read with no time limit. The default of the install folder of a machine layer stays `/opt/dev-platform` in this version. The commands `raspy-spec`, `raspy-loop`, `raspy-forge`, `raspy-project` and `raspy-private` had the prefix `dev-` before. For one release each older name is a link to the command. The variables `RASPY_SESSION_WHO`, `_TYPE`, `_PROVIDER`, `_MODEL` and `_ACCOUNT`, `RASPY_FORGE_RIG`, `_STATE` and `_LOOP`, `RASPY_LOOP_LAND` and `RASPY_LOOP_TIDY_UNIT` had the prefix `DEV_` before. For one release the older name is read when the new one is not set, and a launcher sets the two names. The generic folders of a machine have the name of the tools: `/var/lib/raspy`, `/etc/raspy` and `/usr/local/lib/raspy`. They had the generic name `dev-server` before; for one release a folder with that name is used where the new one is absent. The default host name of the server is `server`. The seat command of a machine layer is `ol-workspace` (`RASPY_WORKSPACE` names a different one); it had the name `dev-workspace` before, and that name is used where `ol-workspace` is not on the command path.

## Layout

```
.claude-plugin/marketplace.json   the list of the plugins
plugins/NAME/                     one plugin: bin/, lib/, hooks/, skills/, tests/, docs/
bin/check                         the check of the repository
.private-allow                    the exceptions of the private check
```

## Check

```
bin/check
```

The check first runs the private check (`raspy-private` of the plugin `rules`): it fails when a file, a path name or a new commit holds a home path of a person, a private network address, an account address or a word of the word list of the owner. The word list is a file outside the repository, and the file `.private-allow` gives the exceptions. Then the check runs, for each plugin, the syntax check of its shell scripts, its tests, its `.mjs` check files and the check of its specification. Then it validates the marketplace and each plugin manifest. It needs Bash, Git and Python 3. It runs the `.mjs` files when the `node` command is present, and it validates the manifests when the `claude` command is present.

The workflow `.github/workflows/check.yml` runs the same check for a pull request into `main` and for each push of `main`. The owner can also start it by hand. It needs GitHub Actions on for the repository, with the actions that GitHub owns permitted.

## License

MIT. See [LICENSE](LICENSE).

The plugin `method` holds pstack by Lauren Tan, which is also MIT. Its copyright line and its license text are in [plugins/method/NOTICE](plugins/method/NOTICE) and in `plugins/method/vendor/pstack/LICENSE`.
