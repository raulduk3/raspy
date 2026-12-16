# loop

One goal on one branch with workers. The goal gets one branch. Each ready task gets a worker in a detached slot. A finished task folds into the goal branch as one squash commit. The goal lands once, as the tier of the repository says. The plugin also reads and writes task files, runs a goal as a forge, and makes new repositories from templates.

The tool needs Bash, Git, Python 3 and `jq`. It uses no Python package outside the standard library.

## What the plugin adds

| Part | What it does |
| --- | --- |
| `bin/raspy-loop` | The loop command. It starts `skills/loop/scripts/loop.sh`. |
| `bin/raspy-forge` | One goal as a forge: workers commit, one orchestrator checks a batch with one full check and folds it. See [docs/forge.md](docs/forge.md). |
| `bin/new-repo` | Make a repository from `templates/`, with the tier in `AGENTS.md`, and register it for the loop. |
| `bin/ghx` | Run one `gh` command under the identity of the repository (its line in `repos.conf`). It starts `skills/loop/scripts/ghx`. |
| `skills/loop` | Run the loop of a goal: start, dispatch, fold and land. The scripts of the loop are in `skills/loop/scripts`. |
| `skills/new-repo` | Start a new project with `new-repo`, then give the goal to `intake`. |
| `skills/adopt-repo` | Bring an existing repository into the platform: examine it, then write its project record, its first specification and its instruction file, each after the owner accepts the proposal. It uses `raspy-project` (plugin `rules`) and `raspy-spec` (plugin `spec`). |
| `skills/setup-rig` | Shape the OpenRig team of a project: a named shape (build, review, solo) and the runtime of each seat. It uses `rig-shape`, a command of the machine layer; without that command the skill cannot write a team. |
| `schemas/task` | The JSON schema of a task file (`docs/tasks/<N>.json`). |
| `templates` | The files of a new repository: instructions, the empty specification, the task folder, the checks and the CI. |
| `github/rulesets` | The branch rules that `new-repo --github` applies. |
| `runbooks` | The procedures for the bot account, an incident, a new repository and a release. |
| `systemd` | A user timer that runs `raspy-loop tidy --apply` for each registered repository once a day. |
| `pi/worker-limits.mjs` | A Pi extension: the turn and token limits of a headless Pi worker. |

## Commands

```
raspy-loop tier <path|owner/repo>
raspy-loop status <owner/repo>
raspy-loop start <owner/repo> <type/slug>
raspy-loop go <owner/repo>
raspy-loop fold <owner/repo> <N>
raspy-loop land <owner/repo>
raspy-loop tasks <owner/repo> list|next|check|new
raspy-forge init <repo> --rig <folder> --write
new-repo <directory> --register [--personal] [--tier N]
ghx <owner/repo> <gh arguments>
```

The head of `skills/loop/scripts/loop.sh` lists each verb and who can use it. `raspy-forge --help` lists the forge commands.

## What the plugin uses

The plugin uses three plugins of this marketplace. It finds them in `$RASPY_HOME/plugins`, or in the folder two levels above the plugin when `RASPY_HOME` is not set. In a release install (`<root>/releases/<name>` and a link `<root>/current` to it), that folder is named `<root>/current` in the paths that the loop writes into settings files and briefs:

- `rules`: the tier record (`raspy_rules.tiers`), the project record (`raspy_rules.projectrecord`) and the check at a stop (`hooks/check-once.sh`).
- `sessions`: the session title (`ai-title` on the command path).
- `spec`: the names of the specification documents (`raspy_spec.specnames`).

Some steps call a command of a different tool on the command path. Each one is optional. When it is not there, the step stops with a message that names it:

- `ai-account`: the account of a headless worker. Without it, `go`, `resume` and `tick` start no worker.
- `pstack-model`: the model of a worker. Without it, set `LOOP_MODEL`.
- `ol-workspace` and `rig`: a worker as a seat of a running OpenRig team (`LOOP_SEAT_RIG`).
- `LOOP_PISEAT`: the path of the Pi seat module of the team tools, for a headless Pi worker (`LOOP_RUNTIME=pi`).

## Settings

The registry of the repositories is `~/.config/raspy/repos.conf` (`RASPY_REPOS`). The state of the loop is in `~/.local/state/raspy/loop` (`LOOP_STATE_DIR`). The state of the forge is in `~/.local/state/raspy/forge` (`RASPY_FORGE_STATE`).

`RASPY_TIME_ZONE` gives the zone of the dates of the loop: the day of the plan and the cycle report, and the times of the lines `STATUS`, `GO` and `TICK`. `new-repo` also writes it into the schedule of the Dependabot file of a new repository. The default is `Etc/UTC`.

| Setting | Default | What it gives |
| --- | --- | --- |
| `RASPY_OWNER_NAME` | `The owner` | The name of the owner that `new-repo` writes into `AGENTS.md` (and, at tiers 1, 2 and 4, into `CONTRIBUTING.md`) of a new repository, for example "NAME runs this command". |
| `RASPY_RIG_AGENTS` | `/opt/dev-platform/current/integrations/openrig/agents` | The folder of the OpenRig agent files `control` and `overseer` that `raspy-forge init --write` names in `rig.yaml`. The files are not in this plugin. |
| `~/.config/raspy/roles.json` | `engineer` | The name of the engineering role on this machine, read through `raspy_rules.roles` of the plugin `rules`. `new-repo` names it, with a capital letter, in its last message. |

## The specification of the plugin

The plugin has its own specification in the form of the plugin `spec`: [docs/spec/SRS.md](docs/spec/SRS.md) holds 182 requirements and 6 system requirements, and [docs/spec/SDD.md](docs/spec/SDD.md) holds 49 design items with their code and tests. Check it from the root of the raspy tree:

```
plugins/spec/bin/raspy-spec check --no-fetch --layout single --root plugins/loop
```

## Names that will change

The state folder, the settings folder and each variable `RASPY_NAME` had the name `dev-platform` (`DEV_PLATFORM_NAME`) before, and so did the folder `raspy` in a Git folder, the identifiers `raspy/task@1` and `raspy.forge@1`, and the 1Password item `raspy bot GitHub token`. For one release a tool reads the older name where the machine does not have the new one, and it writes the new name. An identifier in stored data is the exception: the older identifier is read with no time limit. The commands `raspy-spec`, `raspy-loop`, `raspy-forge`, `raspy-project` and `raspy-private` had the prefix `dev-` before. For one release each older name is a link to the command.

## Tests

```
python3 -m unittest discover -s tests -p 'test_*.py'
```
