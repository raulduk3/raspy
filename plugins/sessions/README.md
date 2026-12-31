# sessions

The plugin has two parts. They do not use each other.

1. **Session titles.** Each session of a coding agent (Claude Code, Codex and Pi) gets a title. A setting selects the fields of the title. An Antigravity session keeps its automatic title.
2. **Account commands.** A reader of an account registry, a resolver that selects the account of a new session, and a view of the usage of each account. This part holds no registry, no sign-in command, no writer of the usage record and no launcher. A machine layer supplies them.

A person does not need the account commands to use the titles. A person with one machine and one account for each client has no use for the account commands.

## What each part needs

| Command or file | Python 3 | The plugin `rules` | A machine layer |
| --- | --- | --- | --- |
| `bin/ai-title`, `hooks/session-title.py`, `hooks/codex-session-title.py` | yes | no | no |
| `pi/session-title.mjs` | yes (it calls `ai-title`), and Node | no | no |
| `bin/ai-title-bundle` | yes | yes: it stops with one line when `rules` is absent | no |
| `bin/ai-account`, `bin/ai-usage` | yes | no. With `rules`, the commands also find the template of a machine layer. | yes |

The tools use no package outside the standard library.

`rules` is the plugin beside this plugin in one tree: `<tree>/plugins/rules`. `RASPY_HOME` names the tree; with no value, a command uses the tree that holds this plugin.

## Session titles

| Part | What it does |
| --- | --- |
| `bin/ai-title` | Formats and checks a session title. See [docs/session-naming.md](docs/session-naming.md). |
| `hooks/session-title.py` | The Claude Code hook that gives each new session a title. `hooks/hooks.json` registers it for `SessionStart`, `UserPromptSubmit`, `Stop` and `PostToolUse` on the rename tool of the desktop app. A machine that registers the hooks in `settings.json` sets `RASPY_HOOKS=settings`; then the registration of the plugin does nothing. |
| `hooks/codex-session-title.py` | The same hook for Codex. Claude Code does not register it. `ai-guardrails install` of the plugin `rules` links it into `~/.codex/hooks`. |
| `pi/session-title.mjs` | The same function for Pi. `ai-guardrails install` copies it to `~/.pi/agent/extensions/session-title.ts`. |
| `bin/ai-title-bundle` | Writes one installer for a second machine that does not have the tree. The plain form carries the title files. The form `--client` is for a client machine of one server: it also carries the guard and the Git hooks of `rules`, sets the global `core.hooksPath`, and adds a rule that sends engineering work to the server (`RASPY_SERVER_HOST`). |

### The fields of a title

The full form has eight fields, and it is the default:

```
[host/project] purpose(area): Description #ref · who · client · provider/model · type · YYYY-MM-DD
```

For one person with one machine, one account and one client, `host`, `who`, `client` and `type` are the same in each title. Select the fields that have a meaning for you:

| Setting | Title |
| --- | --- |
| no setting, or `full` | `[laptop/my-app] fix(ui): Align the captions · sam · claude-cli · anthropic/sonnet-5-6 · interactive · 2026-12-31` |
| `short` | `[my-app] fix(ui): Align the captions` |
| `project,date` | `[my-app] fix(ui): Align the captions · 2026-12-31` |
| `none` | `fix(ui): Align the captions` |

Set it in one of two places. The variable wins.

- The variable `RASPY_TITLE_FIELDS`, for example in the `env` block of `~/.claude/settings.json`: `{"env": {"RASPY_TITLE_FIELDS": "short"}}`.
- The file `~/.config/raspy/title.json`: `{"fields": "short"}` or `{"fields": ["project", "date"]}`.

The names of the fields are `host`, `project`, `who`, `client`, `model`, `type` and `date`. The sequence in the title is always the same. A name that is no field is ignored. `ai-title fields` prints the active fields. The document gives the meaning of each field.

In the Claude desktop app, the hook asks the model for a better middle part, and it blocks the end of a turn, two times at most in a session, until the model sets one. To stop the block, set `RASPY_TITLE_STOP_BLOCK=0`, or `"stop_block": false` in `~/.config/raspy/title.json`.

The hook keeps small state files in `~/.local/state/raspy-naming/titled/`. It removes the files that are older than 30 days.

### Subcommands of `ai-title`

| Subcommand | What it does |
| --- | --- |
| `format WHAT --client CLIENT [--cwd DIR] [--who W] [--host H] [--project P] [--date D] [--account A] [--provider P] [--model M] [--type T] [--purpose P] [--branch B] [--from-prompt]` | Prints one title with the selected fields. `--from-prompt`: `WHAT` is the raw text of a prompt. |
| `check TITLE [--json]` | Exit 1 and a list of problems when the title does not have the selected form. |
| `parse TITLE` | Prints the fields of a title as JSON. A field that the form does not hold is `null`. |
| `fields` | Prints the fields that a title has on this machine. |
| `guess TEXT [--branch B]` | Prints the guessed purpose and area. |
| `short WHAT --project P [--purpose P]` | Prints a tmux window name `project:purpose(area)`. |

## Account commands

These commands need a machine layer: a set of tools of one machine that is not in raspy. Without it, each command ends with one line that names the absent items. The machine layer supplies:

| Item | Default place | Variable (the older name with the prefix `OL_` stays good) |
| --- | --- | --- |
| The account registry: JSON `{"version": 2, "accounts": [...]}`. An entry has `id`, `provider`, `kind` (`subscription`, `api-key`, `oauth`, `local`) and `clients` (from `claude`, `codex`, `pi`, `agy`, `gh`, `key`, `local`), and can have `default`, `expected_identity`, `quota_source`, `billing`, `places` and `service`. Never a credential. | `/var/lib/raspy/accounts/registry.json`, else a template | `RASPY_ACCOUNTS_STATE`, `RASPY_ACCOUNTS_REGISTRY`; `RASPY_ACCOUNTS_TEMPLATE` names a template |
| One sign-in record for each account and client: `ID.CLIENT.json` with `verified`, `identity`, `identity_checked`, `checked_at`, `note`. A sign-in command writes it. | beside the registry | `RASPY_ACCOUNTS_STATE` |
| The credential store. The plugin never reads it. | `/etc/raspy/accounts` | `RASPY_ACCOUNTS_STORE` |
| One usage reading for each account: `ID.json` with `captured` and windows such as `five_hour` with `used_percentage` and `resets_at`. | `/var/lib/raspy/usage` | `RASPY_USAGE_DIR` |
| The launcher `agent USER CWD -- ARGS` on `PATH`. It starts a client with its credential. It reads `RASPY_LAUNCH_MODEL` and `RASPY_LAUNCH_ACCOUNT` (older names: `OL_MODEL`, `OL_ACCOUNT`). | - | `RASPY_LAUNCH_USER` names the user |

`tests/support/accounts.json` is a sample registry with no real account. With the plugin `rules`, the template is `config/accounts.json` of the release that `RASPY_MACHINE_HOME` names.

The account commands know a fixed set of clients: `claude`, `codex`, `pi`, `agy` and `gh`. `ai-account run` starts only `claude` or `codex`.

### Subcommands of `ai-account`

| Subcommand | What it does |
| --- | --- |
| `list` | Prints id, provider, kind, clients and the default mark of each account. |
| `status [--json]`, `monitor` | Prints, for each account and client, who is signed in, the verified mark and the quota. |
| `status ID` | Prints one account as JSON. |
| `options` | Prints each harness and each account that serves it, as JSON for a launch menu. |
| `session` | Prints the account whose identity is the email of the Claude session that runs the command. |
| `select ID`, `select --clear [--provider P]` | Saves or removes the named account of a provider in `~/.config/raspy/account-selection.json` (`RASPY_ACCOUNT_SELECTION`). |
| `resolve [--provider P] [--client C] [--account ID] [--who NAME] [--json] [--metered-ok]` | Prints the account that a new session gets. A named account is used or the command fails. With no name, the account with the most quota left. |
| `selected` | The same decision as `resolve`, as JSON. |
| `run --client claude\|codex --model M [--account ID] [--cwd DIR] -- ARGS` | Examines the environment and the client settings for a routing override, then starts the launcher `agent`. `--model` is necessary. |

`ai-usage [--json]` prints one row for each account with its state and its usage, and the last account switches. Where `~/.openrig` exists, it first copies newer readings of OpenRig seats into the usage record.

## Tests

```
python3 -m unittest discover -s tests -p 'test_*.py'
node pi/check-session-title.mjs
```
