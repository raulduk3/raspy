# rules

The rules of each agent session. The plugin gives each repository a source control tier, and the hooks apply the rules of that tier to each agent and each commit. It also holds the project record, which is the source of the settings of a project, and a small classifier for closed questions.

The tool needs Python 3, Bash and Git. It uses no package outside the standard library. The plugin `spec` of this marketplace must be installed beside it: the project record reads the names of the specification files from it, and the guard and the commit hook call its tool.

## What the plugin adds

| Part | What it does |
| --- | --- |
| `bin/raspy-project` | The project record: show, examine, connect, set, sync and import the settings of a project, and the brief at the start of a session. `set` changes settings of a record after the owner confirms them, and each new value needs a reason (`--reason`). The record keeps the reason of each setting. `examine` only reads: it gives each setting of a folder with its value and its reason, and the facts of the repository. |
| `bin/ai-guardrails` | Equip one home with the skills of the plugins and of a platform release, the session entry, the Codex rules, the guard entry of Codex, the Git hooks, the Pi guard, and the rules, the skills, the guard hook and the deny list of Antigravity. With `--release none` it equips a home from raspy alone, and `--values DIR` gives the values of the owner. Where no managed settings hold the hooks of Claude Code, it writes them into `~/.claude/settings.json`. |
| `bin/ai-jev` | A classifier for closed questions (rank, verify, route, complete) with a monthly limit. |
| `bin/raspy-private` | The private check of a public repository: it fails on a home path of a person, a private network address, an account address or a word of the word list of the owner. It prints only the place of a hit. |
| `lib/raspy_rules/tiers.py` | The source control tier of a repository, from its line in `repos.conf`. The hooks call it. |
| `hooks/pre-tool-use-guard.sh` | A hook before each shell command. It refuses a command that the tier forbids, for example a push of a protected branch. |
| `hooks/guard_git.py` | The Git rules of the guard. |
| `hooks/guard_files.py` | The file rules of the guard: a delete of a home folder or a system folder, the staging of a file with a secret name, and, as a hook of the edit tools of Claude Code, a change of an existing secret file. |
| `hooks/git/` | Git hooks for `core.hooksPath`: `pre-push`, `pre-commit` and `commit-msg`. |
| `hooks/stop-check.sh`, `hooks/check-once.sh` | At a stop, run the full check of a changed tree one time. |
| `hooks/session-length.sh` | Stop a session that is too long. |
| `hooks/post-tool-use-format.sh` | Format an edited file with the formatter of the repository. |
| `hooks/notify.sh` | Send a notice when a session waits or fails. |
| `hooks/hooks.json` | The hooks of the plugin for Claude Code. |
| `hooks/claude-settings.hooks.json` | The same hooks for a machine that installs the tree at `/opt/raspy/current`, for the managed settings of Claude Code. |
| `hooks/antigravity-hooks.json`, `hooks/antigravity-guard.py`, `hooks/antigravity-deny.json` | The guard hook of Antigravity, its wrapper around the command guard, and the deny list of its command `agy`. `ai-guardrails install` puts the hook and the list into a home. |
| `hooks/codex-hooks.json`, `hooks/codex.rules` | The guard entry for the hooks file of Codex, and the command rules for Codex. `ai-guardrails install` puts the two into a home. |
| `pi/` | The guard extension (`seat-guard.mjs`) and the session length limit for Pi, with their offline checks (`check-*.mjs`). |
| `schemas/jev/` | The schemas of the classifier questions. |
| `skills/develop` | The session entry: how each session finds its context, the output format, and the source control tiers with the rules R1 to R11. It names the owner, the roles and the machine by general terms. `owner-words.md` beside it shows the form of a word list. |
| `docs/source-control.md` | The tiers and their rules. |
| `docs/guard-limits.md` | What each guard reads, what it cannot see and how it fails; the rule for unattended work; how to add a line to the guard corpus. |
| `docs/second-machine.md` | How a second machine (a laptop, a machine of a different person) gets the same skills, session entry and guards, and the rule of one hook owner on each machine. |
| `docs/roles.md` | The three general roles, and the files that give a role its name, its text and its skills on one machine. |
| `templates/agents/` | An example of a role table and of a role file with no identity. |

## The session entry and the values of a machine

`ai-guardrails install` writes one marked block into the global instruction file of each client. The block joins a public part and the parts of one machine, in this sequence:

1. The session entry: `skills/develop/SKILL.md` of this plugin. A release that holds its own `skills/develop/SKILL.md` keeps that file.
2. The values of the machine: `skills/develop/machine.md` of the release, when the release holds it. This short file gives the name for each general term of the entry (the owner, the engineering role, the operations role, the personal role) and the rules that only that machine has.
3. The commit rule and the session title rule.
4. The words of the owner: `skills/develop/owner-words.md` of the release, when the release holds it.

Claude Code gets an include for each file. Codex and Pi get the text. Antigravity reads the file of Codex through the link `~/.gemini/AGENTS.md`.

## The controls at each entry

An agent session starts in Claude Code, in Codex, in Pi or in Antigravity (the app, the editor and the command `agy`). Each of them must send each shell command to the same guard script, `hooks/pre-tool-use-guard.sh`. The script also holds the delete rule and the staging rule of `hooks/guard_files.py`, so the four clients get these two rules. The Git hooks apply to each commit and each push, from an agent and from a terminal.

| Entry | Control | How it gets there |
| --- | --- | --- |
| Claude Code: each call of the Bash tool and of the terminal tool of the desktop application | The guard script, as a `PreToolUse` hook. | The managed settings of the machine, made from `hooks/claude-settings.hooks.json`. Without them, `hooks/hooks.json` of the enabled plugin. |
| Claude Code: each call of an edit tool | `hooks/guard_files.py`, as a `PreToolUse` hook: it refuses a change of an existing file with a secret name. The specification guard of the plugin `spec` runs at the same entry. | The same settings as the guard script. Codex, Pi and Antigravity have no control at this entry. |
| Codex: each call of a shell tool | The guard script, as the `PreToolUse` entry of `~/.codex/hooks.json`. The command rules `hooks/codex.rules` are a second layer. | `ai-guardrails install` adds the entry and the rules link, and corrects an entry that names a different path. Codex runs the entry only after the owner approves it in the hook review of Codex. |
| Pi: each call of the `bash` tool or the `powershell` tool | The extension `pi/seat-guard.mjs`. It sends the command to the guard script and refuses the call when the script refuses it or cannot run. | `ai-guardrails install` puts the extension into the `extensions` list of `~/.pi/agent/settings.json`. The launcher of a seat writes it into the Pi agent folder of the seat. |
| Antigravity: each call of the tool `run_command` | The wrapper `hooks/antigravity-guard.py`, as the `PreToolUse` hook `raspy-guard` of `~/.gemini/config/hooks.json`. It gives the command to the guard script. For `agy`, the deny list is a second layer. Antigravity runs the command when the wrapper cannot start or exceeds its time. | `ai-guardrails install` adds the hook and the deny entries, in a home with no role. |
| Git: each commit and each push | `hooks/git/` (`pre-commit`, `commit-msg`, `pre-push`). | `ai-guardrails install` sets the global `core.hooksPath`, when the home sets no path of its own. |

`ai-guardrails status` prints one line for each control of Codex, Pi, Antigravity and Git that a home does not have, and exits with 1.

The command guard reads shell commands only, and the file guard reads the edit tools of Claude Code only. [docs/guard-limits.md](docs/guard-limits.md) gives the limits of each guard. A command that the user types (a terminal, or a `!` command of Pi) does not go to the guard; the Git hooks still apply to it.

## Settings

The settings of a project are in its record, `~/.config/raspy/projects/<name>.json`. Change a record with `raspy-project set <name> KEY=VALUE`. The tiers come from `~/.config/raspy/repos.conf`; `raspy-project sync` writes it from the records.

`RASPY_HOME` names the raspy tree that holds the plugins. With no value, each command uses the tree that holds this plugin. In a release install (`<root>/releases/<name>` and a link `<root>/current` that resolves to it), that tree is named `<root>/current` (`paths.stable_tree`), so `ai-guardrails` writes paths into a home that survive the next install: the Git hooks path, the Codex rules link, the guard entry of the Codex hooks file, the Pi guard, the title hook link and the naming document. A checkout or a plugin cache keeps its own path.

| Setting | Default | What it gives |
| --- | --- | --- |
| `~/.config/raspy/roles.json` | the generic names `assistant`, `engineer`, `ops` | The name of each role on this machine, for example `{"assistant": "NAME", "engineer": "NAME", "ops": "NAME"}`. A name is a lowercase slug; a bad entry keeps the generic name. `lib/raspy_rules/roles.py` is the one reader: the choice of `ai-guardrails --role`, the plugin `sessions` and `new-repo` of the plugin `implement` use it. A shell command runs `python3 roles.py ROLE`. |
| `RASPY_MACHINE_SHARE`, `RASPY_MACHINE_HOME`, `RASPY_MACHINE_CHECKOUT` | none | The places of a machine layer: its shared folder, its active release (default: the link `current` of the shared folder) and the checkout of the owner. A line `NAME=VALUE` in `/etc/raspy/machine` gives the same value; a variable wins over the file. With neither, the machine has no machine layer, and `paths.share()`, `paths.install()` and `paths.checkout()` give `None`. |
| `RASPY_SERVER_HOST` | `server` | The host name of the server, as a client machine reaches it. The error of `ai-jev` when the proxy cannot be reached and the remote rule of `ai-title-bundle` (plugin `sessions`) name it. `paths.server_host()` reads it. |

### Files of the plugin sessions

`ai-guardrails install` takes three files of the plugin `sessions` by path, from `<home>/plugins/sessions/`. `<home>` follows the rule of the commands: `RASPY_HOME`, else the tree that holds this plugin. These are file paths of an optional plugin, not imports: the plugin `rules` imports no code of `sessions`.

- `hooks/codex-session-title.py`: the Codex title hook, linked into `~/.codex/hooks`.
- `pi/session-title.mjs`: the Pi title extension, copied to `~/.pi/agent/extensions/session-title.ts`.
- `docs/session-naming.md`: the document that the naming rule of the session-entry block names.

Without the plugin `sessions`, the install prints one line for each absent hook or extension, and the naming rule names the document in words.

## The specification of the tool

The plugin has its own specification in the form of the plugin `spec`: [docs/spec/SRS.md](docs/spec/SRS.md) holds 11 system requirements and 162 requirements, and [docs/spec/SDD.md](docs/spec/SDD.md) holds 58 design items with their code and tests. Many items are shared with other parts of the platform: the text describes the whole behavior, and the trace comments name only the paths of this plugin. Check it with `../spec/bin/raspy-spec check --layout single` in this folder.

## Tests

```
python3 -m unittest discover -s tests -p 'test_*.py'
node pi/check-seat-guard.mjs
node pi/check-session-length.mjs
```
