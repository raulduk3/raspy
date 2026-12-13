# rules

The rules of each agent session. The plugin gives each repository a source control tier, and the hooks apply the rules of that tier to each agent and each commit. It also holds the project record, which is the source of the settings of a project, and a small classifier for closed questions.

The tool needs Python 3, Bash and Git. It uses no package outside the standard library. The plugin `spec` of this marketplace must be installed beside it: the project record reads the names of the specification files from it, and the guard and the commit hook call its tool.

## What the plugin adds

| Part | What it does |
| --- | --- |
| `bin/dev-project` | The project record: show, connect, sync and import the settings of a project, and the brief at the start of a session. |
| `bin/ai-guardrails` | Equip one home with the skills of the plugins and of a platform release, the session entry, the Codex rules, the Git hooks and the Pi guard. |
| `bin/ai-jev` | A classifier for closed questions (rank, verify, route, complete) with a monthly limit. |
| `bin/dev-private` | The private check of a public repository: it fails on a home path of a person, a private network address, an account address or a word of the word list of the owner. It prints only the place of a hit. |
| `lib/raspy_rules/tiers.py` | The source control tier of a repository, from its line in `repos.conf`. The hooks call it. |
| `hooks/pre-tool-use-guard.sh` | A hook before each shell command. It refuses a command that the tier forbids, for example a push of a protected branch. |
| `hooks/guard_git.py` | The Git rules of the guard. |
| `hooks/git/` | Git hooks for `core.hooksPath`: `pre-push`, `pre-commit` and `commit-msg`. |
| `hooks/stop-check.sh`, `hooks/check-once.sh` | At a stop, run the full check of a changed tree one time. |
| `hooks/session-length.sh` | Stop a session that is too long. |
| `hooks/post-tool-use-format.sh` | Format an edited file with the formatter of the repository. |
| `hooks/notify.sh` | Send a notice when a session waits or fails. |
| `hooks/hooks.json` | The hooks of the plugin for Claude Code. |
| `hooks/claude-settings.hooks.json`, `hooks/codex-hooks.json`, `hooks/codex.rules` | The same hooks for a machine that installs the tree at `/opt/raspy/current`, and the rules for Codex. |
| `pi/` | The guard and the session length limit for Pi. |
| `schemas/jev/` | The schemas of the classifier questions. |
| `skills/develop` | The session entry: how each session finds its context, the output format, and the source control tiers with the rules R1 to R11. It names the owner, the roles and the machine by general terms. `owner-words.md` beside it shows the form of a word list. |
| `docs/source-control.md` | The tiers and their rules. |
| `docs/roles.md` | The three general roles, and the files that give a role its name, its text and its skills on one machine. |
| `templates/agents/` | An example of a role table and of a role file with no identity. |

## The session entry and the values of a machine

`ai-guardrails install` writes one marked block into the global instruction file of each client. The block joins a public part and the parts of one machine, in this sequence:

1. The session entry: `skills/develop/SKILL.md` of this plugin. A release that holds its own `skills/develop/SKILL.md` keeps that file.
2. The values of the machine: `skills/develop/machine.md` of the release, when the release holds it. This short file gives the name for each general term of the entry (the owner, the engineering role, the operations role, the personal role) and the rules that only that machine has.
3. The commit rule and the session title rule.
4. The words of the owner: `skills/develop/owner-words.md` of the release, when the release holds it.

Claude Code gets an include for each file. Codex and Pi get the text.

## Settings

The settings of a project are in its record, `~/.config/dev-platform/projects/<name>.json`. Change a record with `dev-project`. The tiers come from `~/.config/dev-platform/repos.conf`; `dev-project sync` writes it from the records.

`RASPY_HOME` names the raspy tree that holds the plugins. With no value, each command uses the tree that holds this plugin. In a release install (`<root>/releases/<name>` and a link `<root>/current` that resolves to it), that tree is named `<root>/current` (`paths.stable_tree`), so `ai-guardrails` writes paths into a home that survive the next install: the Git hooks path, the Codex rules link, the Pi guard, the title hook link and the naming document. A checkout or a plugin cache keeps its own path.

| Setting | Default | What it gives |
| --- | --- | --- |
| `~/.config/dev-platform/roles.json` | the generic names `assistant`, `engineer`, `ops` | The name of each role on this machine, for example `{"assistant": "NAME", "engineer": "NAME", "ops": "NAME"}`. A name is a lowercase slug; a bad entry keeps the generic name. `lib/raspy_rules/roles.py` is the one reader: the choice of `ai-guardrails --role`, the plugin `sessions` and `new-repo` of the plugin `loop` use it. A shell command runs `python3 roles.py ROLE`. |
| `DEV_PLATFORM_SERVER_HOST` | `dev-server` | The host name of the server, as a client machine reaches it. The error of `ai-jev` when the proxy cannot be reached and the remote rule of `ai-title-bundle` (plugin `sessions`) name it. `paths.server_host()` reads it. |

### Files of the plugin sessions

`ai-guardrails install` takes three files of the plugin `sessions` by path, from `<home>/plugins/sessions/`. `<home>` follows the rule of the commands: `RASPY_HOME`, else the tree that holds this plugin. These are file paths of an optional plugin, not imports: the plugin `rules` imports no code of `sessions`.

- `hooks/codex-session-title.py`: the Codex title hook, linked into `~/.codex/hooks`.
- `pi/session-title.mjs`: the Pi title extension, copied to `~/.pi/agent/extensions/session-title.ts`.
- `docs/session-naming.md`: the document that the naming rule of the session-entry block names.

Without the plugin `sessions`, the install prints one line for each absent hook or extension, and the naming rule names the document in words.

## Names that will change

The state folder, the settings folder and the environment variables keep the older name `dev-platform` in this version (`~/.local/state/dev-platform`, `DEV_PLATFORM_*`). A later version moves them.

## The specification of the tool

The plugin has its own specification in the form of the plugin `spec`: [docs/spec/SRS.md](docs/spec/SRS.md) holds 11 system requirements and 151 requirements, and [docs/spec/SDD.md](docs/spec/SDD.md) holds 52 design items with their code and tests. Many items are shared with other parts of the platform: the text describes the whole behavior, and the trace comments name only the paths of this plugin. Check it with `../spec/bin/dev-spec check --layout single` in this folder.

## Tests

```
python3 -m unittest discover -s tests -p 'test_*.py'
```
