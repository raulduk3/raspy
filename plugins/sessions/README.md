# sessions

The plugin gives each session of a coding agent a title in one format. The format is the same for Claude Code, Codex, Pi and Antigravity. A setting selects the fields of the title.

```
[host/project] purpose(area): Description #ref · who · client · provider/model · type · YYYY-MM-DD
```

The title shows the provider and the model as information only. The plugin requires no provider, no model and no client, and it assumes none. When a client reports no model, the title has no model field.

The plugin needs Python 3 only, and Node for the Pi extension. It uses no package outside the standard library and no other plugin.

## Parts

| Part | What it does |
| --- | --- |
| `bin/ai-title` | Formats and checks a title, and installs the title hooks. See [docs/session-naming.md](docs/session-naming.md). |
| `hooks/session-title.py` | The Claude Code hook. `hooks/hooks.json` registers it for `SessionStart`, `UserPromptSubmit`, `Stop` and `PostToolUse` on the rename tool of the desktop app. A machine that registers the hooks in `settings.json` sets `RASPY_HOOKS=settings`; then the registration of the plugin does nothing. |
| `hooks/codex-session-title.py` | The Codex hook. It sets the name of a thread through the control socket of the app-server. |
| `pi/session-title.mjs` | The Pi extension. It also gives the agent a `session_title` tool. |
| `hooks/antigravity-session-title.py` | The Antigravity hook. It sets the title of a conversation through the local conversation service of the client. |

## Install

Claude Code loads the hook when you install the plugin. Codex, Pi and Antigravity have no plugin install, so one command puts the hooks into your home. The same command puts one rule for the model into the instruction file of each client:

```
plugins/sessions/bin/ai-title install
plugins/sessions/bin/ai-title status
```

| Client | File that `ai-title install` writes | Condition |
| --- | --- | --- |
| Codex | `~/.codex/hooks.json`: one command hook for each of `SessionStart`, `UserPromptSubmit`, `PostToolUse` and `Stop` | The folder `~/.codex` exists. |
| Pi | `~/.pi/agent/extensions/session-title.ts`: a copy of `pi/session-title.mjs` that holds the path of `ai-title` | The folder `~/.pi/agent` exists. |
| Antigravity | `~/.gemini/config/hooks.json`: the named hook `raspy-title` with `SessionStart` and `PreInvocation` | The folder `~/.gemini` exists. |
| Each client | The title rule, as one marked block: `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.pi/agent/APPEND_SYSTEM.md`, `~/.gemini/AGENTS.md` | The folder of the client exists (`~/.claude`, `~/.codex`, `~/.pi/agent`, `~/.gemini`). |

- The command keeps each other hook, each other key and each other line of a file. A second run changes nothing.
- The rule tells the model to change only the middle part of a title. The marks are `<!-- raspy session title: begin (managed by ai-title install) -->` and `<!-- raspy session title: end -->`. A block of an older install between such marks is replaced.
- A Codex title hook of a different copy stays when its file exists. Codex asks you to review a new hook before it runs.
- `--home DIR` selects a different home. `--client claude`, `--client codex`, `--client pi` or `--client antigravity` selects one client. For `claude` the command writes the rule only.
- `ai-title status` changes nothing. It exits 1 when a client that has a home has a part that is not correct.
- The commands in the files name this plugin by path. Set `RASPY_HOME` to a stable path of the tree when the path of the plugin changes with each release.

## The fields of a title

For one person with one machine and one client, `host`, `who`, `client` and `type` are the same in each title. Select the fields that have a meaning for you:

| Setting | Title |
| --- | --- |
| no setting, or `full` | `[laptop/my-app] fix(ui): Align the captions · sam · claude-cli · anthropic/sonnet-5-6 · interactive · 2026-12-31` |
| `short` | `[my-app] fix(ui): Align the captions` |
| `project,date` | `[my-app] fix(ui): Align the captions · 2026-12-31` |
| `none` | `fix(ui): Align the captions` |

Set it in one of two places. The variable wins.

- The variable `RASPY_TITLE_FIELDS`, for example in the `env` block of `~/.claude/settings.json`: `{"env": {"RASPY_TITLE_FIELDS": "short"}}`.
- The file `~/.config/raspy/title.json`: `{"fields": "short"}` or `{"fields": ["project", "date"]}`.

The names of the fields are `host`, `project`, `who`, `client`, `model`, `type` and `date`. The sequence in the title is always the same. A name that is no field is ignored. `ai-title fields` prints the active fields.

In the Claude desktop app, the hook asks the model for a better middle part, and it blocks the end of a turn, two times at most in a session, until the model sets one. To stop the block, set `RASPY_TITLE_STOP_BLOCK=0`, or `"stop_block": false` in `~/.config/raspy/title.json`.

The Claude Code hook keeps small state files in `~/.local/state/raspy-naming/titled/`. It removes the files that are older than 30 days.

## Subcommands of `ai-title`

| Subcommand | What it does |
| --- | --- |
| `format WHAT --client CLIENT [--cwd DIR] [--who W] [--host H] [--project P] [--date D] [--account A] [--provider P] [--model M] [--type T] [--purpose P] [--branch B] [--from-prompt]` | Prints one title with the selected fields. Each client name is permitted. `--from-prompt`: `WHAT` is the raw text of a prompt. |
| `check TITLE [--json]` | Exit 1 and a list of problems when the title does not have the selected form. |
| `parse TITLE` | Prints the fields of a title as JSON. A field that the title does not hold is `null`. |
| `fields` | Prints the fields that a title has on this machine. |
| `guess TEXT [--branch B]` | Prints the guessed purpose and area. |
| `name WHAT [--model M] [--who W]` | Sets the title of the Antigravity conversation of this shell. |
| `install [--home DIR] [--client C]` | Puts the title hooks and the title rule into the homes of the clients. |
| `status [--home DIR] [--client C]` | Shows the title parts of those homes. |

## Tests

```
python3 -m unittest discover -s plugins/sessions/tests
node plugins/sessions/pi/check-session-title.mjs
```

Each test uses a temporary home or a local stand-in for a client. No test starts a client.
