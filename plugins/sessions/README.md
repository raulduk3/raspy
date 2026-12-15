# sessions

The sessions of coding agents on one machine: a title in one format for each session, one index of the Claude Code, Codex and Pi sessions, an account resolver with its usage record, and the menu `ai`, which starts the commands of the other tools.

The tool needs Python 3. It uses no package outside the standard library. The Pi extension needs Node.

## What the plugin adds

| Part | What it does |
| --- | --- |
| `bin/ai` | The menu. It hands the terminal to the command that does the job and comes back when that command stops. It shows an entry only when the command of the entry is on the command path. |
| `bin/ai-title` | Formats and checks a session title. See [docs/session-naming.md](docs/session-naming.md). |
| `bin/ai-title-bundle` | Writes one installer of the session titles for a machine without the tools. It needs the plugin `rules`. |
| `bin/ai-session` | The session index: scan, list, show, resume and the handoff of a session. See [docs/session-index.md](docs/session-index.md). |
| `bin/ai-work` | The catalog of the projects, and the loop controls of a project through `raspy-loop` of the plugin `loop`. |
| `bin/ai-account` | The account registry and the resolver: which account a new session gets. |
| `bin/ai-usage` | What each account has left, from the one usage record. |
| `bin/ai-prompt-verbs` | Counts the verbs in the prompts of the owner. |
| `hooks/session-title.py` | The Claude Code hook that gives each new session a title. `hooks/hooks.json` registers it. |
| `hooks/codex-session-title.py` | The same hook for Codex. Register it in the hooks file of Codex. |
| `pi/session-title.mjs` | The same function for Pi. Copy it to `~/.pi/agent/extensions/session-title.ts`. |
| `skills/development-workspace` | Find and enter a project, and continue existing work. |

## Commands

```
ai                       the menu
ai TEXT                  the project whose name holds TEXT
ai-title format 'fix(ui): Align the captions' --client claude-desktop
ai-title check TITLE
ai-session scan
ai-session list
ai-work projects
ai-account status
ai-usage
```

Each command gives its arguments with `--help`. `AI_MENU_DRY_RUN=1 ai` prints each command that the menu would start, and starts none.

## Other plugins and the machine

The plugin uses the base modules of the plugin `rules` (`raspy_rules`). A command finds them in `plugins/rules/lib` of the same tree, or of the tree that `RASPY_HOME` names. `ai-title-bundle` also packs the guard and the Git hooks from the plugin `rules`. It stops with a message when they are not there.

`ai-title-bundle` adds the words of the owner and, with `--client`, the STE writing standard. These are personal files of the session entry, `owner-words.md` and `ste100.md`, and are not in a plugin. `RASPY_SESSION_ENTRY` names the folder that holds them. Without the variable or a file, the bundle has no owner words (or no writing standard) and writes a note to stderr.

The menu finds the commands of the other plugins and of the machine by their names on the command path: `raspy-loop` and `new-repo` (plugin `loop`), `rig`, `rig-shape` and `dev-workspace` (the teams), `ai-env`, `ai-jev`, `ol-login`, `agent` and the commands of the journal. A machine that does not have a command does not show its entries.

These parts are not in the plugin and stay with the machine:

- The sign-in commands and the store of the logins. `ai-account` and `ai-usage` read only what the sign-in commands record.
- The real account list. The registry reads its template from `config/accounts.json` of the installed platform release (`RASPY_MACHINE_HOME`), or from the file that `RASPY_ACCOUNTS_TEMPLATE` names. The tests use `tests/support/accounts.json`.
- The role files. The menu, the title hook, the session index (`ai-session ingest --owner`, the resume of an agent session) and the conversations (`ai-session conversation create --agent`) use the generic role names `engineer`, `assistant` and `ops`. A machine gives its own names in `~/.config/raspy/roles.json`, for example `{"engineer": "NAME", "assistant": "NAME", "ops": "NAME"}`. Then these commands accept the names of the machine in place of the generic names. They read the file through `raspy_rules.roles` of the plugin `rules`.
- The old account identifiers. `registry.RENAMED` changes two old identifiers of the generic list to the new ones when `merge` reads the machine copy of the registry. A machine whose registry or saved selection holds other old identifiers keeps its own map of them and changes them in its own files. The plugin does not read such a map.

## Settings and state

| Name | What it is |
| --- | --- |
| `~/.config/raspy/repos.conf` | The registered projects (`RASPY_REPOS`). |
| `~/.config/raspy/accounts.json` | The account bindings of the menu. |
| `~/.config/raspy/account-selection.json` | The account that the owner selected for each provider. |
| `~/.config/raspy/roles.json` | The role names of the machine. Optional. |
| `OL_HOLD` | The folder of the hold switches that the menu `ai` reads (`local-model`, `stream`). The default is `/var/lib/dev-server/hold`. `OL_CHAT` gives the chat folder in the same way. |
| `RASPY_LAUNCH_USER` | The user that `ai-account run` gives to the launcher (`agent USER CWD -- ARGS`). The default is the user that runs the command. |
| `RASPY_SERVER_HOST` | The host name of the server in the remote rule of `ai-title-bundle --client` (`ssh HOST`). The default is `dev-server`. |
| `RASPY_SESSION_ENTRY` | The folder of the personal session entry, with `owner-words.md` and `ste100.md`, for `ai-title-bundle`. Optional. |
| `~/.local/state/raspy/` | The session index. |
| `/var/lib/dev-server/accounts`, `/var/lib/dev-server/usage` | The sign-in records and the usage record of the machine. A user can move them with `OL_ACCOUNTS_STATE` and `OL_USAGE_DIR`; root cannot. |

## Names that will change

The state folder, the settings folder and each variable `RASPY_NAME` had the name `dev-platform` (`DEV_PLATFORM_NAME`) before, and so did the folders `raspy-naming` of the naming installer and the type `raspy-binding` of the binding entry in a Pi session file. For one release a tool reads the older name where the machine does not have the new one, and it writes the new name. An identifier in stored data is the exception: the older identifier is read with no time limit. An install of the naming installer with the older name gets the present names when the installer runs again.

## Two owners of the title hook

On a machine where `ai-title-bundle` installed the title hooks into the user settings, do not also turn on the hooks of this plugin. Each hook then runs two times for each event.

## The specification of the plugin

The plugin has its own specification in the form of the plugin `spec`: [docs/spec/SRS.md](docs/spec/SRS.md) holds 145 requirements and 9 system requirements, and [docs/spec/SDD.md](docs/spec/SDD.md) holds 46 design items with their code and tests. The items keep the identifiers of the specification that they came from. Check it from the root of the repository:

```
plugins/spec/bin/raspy-spec check --no-fetch --layout single --root plugins/sessions
```

## Tests

```
python3 -m unittest discover -s tests -p 'test_*.py'
```

The tests are offline. Tests that need the plugin `rules` or the plugin `loop` skip when that plugin is not in the tree.
