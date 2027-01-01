# rules

The rules of each agent session. The plugin gives each repository a source control tier: a number from 0 to 4 that says how a change gets into the repository. The hooks apply the rules of that tier. The rules are the same for each client, each provider and each model. The plugin also holds the session entry and the installer for the clients with no plugin install.

The plugin needs Python 3, Bash and Git. It uses no package outside the standard library. It needs no other plugin. The session entry names the skill `raspy` of the plugin `raspy-skills` for engineering work, where that plugin is installed.

## Start: the plugin alone

In Claude Code:

```
/plugin marketplace add raulduk3/raspy
/plugin install rules@raspy
```

Start a new session. Then:

- Each session starts with a short text for the agent: the tier of the repository and what the guards refuse (`hooks/session-start.py`). The user can type `/rules:develop` for the full session entry.
- A hook refuses a forbidden command before it runs. The agent sees one line that starts with `raspy guard:`. Where the refusal depends on the tier, the line gives the tier, its source and how you change it.
- The guards refuse a change and a `git add` of a file with a secret name, for example `.env`. They do not refuse a read: `cat .env` runs.
- At a stop in a changed tree, the full check of the repository runs one time, when the repository has one.

A repository starts at tier 3, the strictest tier: no push of `main`, and no commit that names a tool as an author. If you work alone and push `main` yourself, put this line into `AGENTS.md` in the root of the repository, and commit it in a terminal:

```
Source control tier: 1
```

Only you change a tier. The line has an effect after the commit, and the guards refuse an agent that writes or commits it. [docs/source-control.md](docs/source-control.md) gives the tiers and the second place for the tier.

The plugin alone does not install the Git hooks and does not guard a different client. The installer `ai-guardrails` does that, from a clone of raspy: [docs/second-machine.md](docs/second-machine.md). The Git hooks also apply to a push that you type in a terminal, in each repository of the machine. The copy of `ai-guardrails` that the plugin puts on the command path refuses, because a plugin cache holds no tree that a home can point to.

## What the plugin adds

| Part | What it does |
| --- | --- |
| `bin/ai-guardrails` | From a clone of raspy, put the guard and the session entry into the home of each client that has no plugin install (Codex, Pi, Antigravity), turn on the Git hooks and link the commands. A person can select a part. |
| `bin/raspy-private` | The private check of a public repository: it fails on a home path of a person, a private network address, an account address or a word of the word list of the owner. It prints only the place of a hit. |
| `lib/raspy_rules/tiers.py` | The source control tier of a repository, from its line in `repos.conf`, else from `AGENTS.md`. The hooks call it. |
| `hooks/pre-tool-use-guard.sh` | A hook before each shell command. It refuses a command that the tier forbids, for example a push of a protected branch. |
| `hooks/guard_git.py` | The Git rules of the guard. |
| `hooks/guard_files.py` | The file rules of the guard: a delete of a home folder or a system folder, the staging of a file with a secret name, and, as a hook of the edit tools of Claude Code, a change of an existing secret file or of a tier. |
| `hooks/git/` | Git hooks for `core.hooksPath`: `pre-push`, `pre-commit`, `commit-msg` and `reference-transaction` (no agent commits a change of the tier). |
| `hooks/stop-check.sh`, `hooks/check-once.sh` | At a stop, run the full check of a changed tree one time. |
| `hooks/session-start.py` | At the start of a session with the plugin alone, give the agent the tier and the rules of the guards. |
| `hooks/hooks.json` | The hooks of the plugin for Claude Code. |
| `hooks/antigravity-hooks.json`, `hooks/antigravity-guard.py`, `hooks/antigravity-deny.json` | The guard hook of Antigravity, its wrapper around the command guard, and the deny list of its command `agy`. `ai-guardrails install` puts the hook and the list into a home. |
| `hooks/codex-hooks.json`, `hooks/codex.rules` | The guard entry for the hooks file of Codex, and the command rules for Codex. `ai-guardrails install` puts the two into a home. |
| `pi/` | The guard extension of Pi (`command-guard.mjs`), with its offline check. |
| `skills/develop` | The session entry: how each session finds its context, the output format, and the source control tiers with the rules R1 to R10. It names the owner, the roles and the machine by general terms. `owner-words.md` beside it shows the form of a word list. |
| `docs/source-control.md` | The tiers and their rules. |
| `docs/guard-limits.md` | What each guard reads, what it cannot see and how it fails; the rule for unattended work; how to add a line to the guard corpus. |
| `docs/second-machine.md` | The installer: its parts, its steps and its options. |
| `docs/machine-rules.md` | How a machine adds its own rules to the guard and to the check at a stop. |

## The session entry and the values of a machine

`ai-guardrails install` writes one marked block into the global instruction file of each client. The block holds, in this sequence:

1. the session entry: the path of `skills/develop/SKILL.md`, and its part "Output format" as text;
2. `machine.md` of the values folder (`--values`), when it is there: the names, the folders and the rules of one machine;
3. the commit rule;
4. `owner-words.md` of the values folder, when it is there.

Claude Code gets the rules of the guard at each start from the plugin, and the full session entry with `/rules:develop`.

## The controls at each entry

An agent session starts in Claude Code, in Codex, in Pi or in Antigravity (the app, the editor and the command `agy`). Each of them must send each shell command to the same guard script, `hooks/pre-tool-use-guard.sh`. The script also holds the delete rule and the staging rule of `hooks/guard_files.py`, so the four clients get these two rules. The Git hooks apply to each commit and each push, from an agent and from a terminal.

| Entry | Control | How it gets there |
| --- | --- | --- |
| Claude Code: each call of the Bash tool and of the terminal tool of the desktop application | The guard script, as a `PreToolUse` hook. | `hooks/hooks.json` of the enabled plugin. |
| Claude Code: each call of an edit tool | `hooks/guard_files.py`, as a `PreToolUse` hook: it refuses a change of an existing file with a secret name. | The same file. Codex, Pi and Antigravity have no control at this entry. |
| Codex: each call of a shell tool | The guard script, as the `PreToolUse` entry of `~/.codex/hooks.json`. The command rules `hooks/codex.rules` are a second layer. | `ai-guardrails install` adds the entry and the rules link, and corrects an entry that names a different path. Codex runs the entry only after the owner approves it in the hook review of Codex. |
| Pi: each call of the `bash` tool or the `powershell` tool | The extension `pi/command-guard.mjs`. It sends the command to the guard script and refuses the call when the script refuses it or cannot run. | `ai-guardrails install` puts the extension into the `extensions` list of `~/.pi/agent/settings.json`. |
| Antigravity: each call of the tool `run_command` | The wrapper `hooks/antigravity-guard.py`, as the `PreToolUse` hook `raspy-guard` of `~/.gemini/config/hooks.json`. It gives the command to the guard script. For `agy`, the deny list is a second layer. Antigravity runs the command when the wrapper cannot start or exceeds its time. | `ai-guardrails install` adds the hook and the deny entries. |
| Git: each commit and each push | `hooks/git/` (`pre-commit`, `commit-msg`, `pre-push`). | `ai-guardrails install` sets the global `core.hooksPath`, when the home sets no path of its own. |

`ai-guardrails status` prints one line for each part that a home does not have, and exits with 1. The parts are the skill links, the session-entry blocks and the controls of Codex, Pi, Antigravity and Git.

The command guard reads shell commands only, and the file guard reads the edit tools of Claude Code only. [docs/guard-limits.md](docs/guard-limits.md) gives the limits of each guard. A command that the user types (a terminal, or a `!` command of Pi) does not go to the guard; the Git hooks still apply to it.

## Settings

A repository can have one line in `~/.config/raspy/repos.conf`: its name, its path, its base branch and keys such as the tier. You write the line, or `new-repo --register` of the plugin `raspy-skills` adds it. [docs/source-control.md](docs/source-control.md) gives the form of the line and an example. A file `~/.config/raspy/env.d/<folder>.sh` can give the check command of a repository.

`RASPY_HOME` names the raspy tree that holds the plugins. With no value, each command uses the tree that holds this plugin. In a release install (`<root>/releases/<name>` and a link `<root>/current` that resolves to it), that tree is named `<root>/current` (`paths.stable_tree`), so `ai-guardrails` writes paths into a home that survive the next install: the Git hooks path, the Codex rules link, the guard entry of Codex, the Pi guard and the Antigravity hook. A checkout or a plugin cache keeps its own path.

| Setting | Default | What it gives |
| --- | --- | --- |
| `RASPY_REPOS` | `~/.config/raspy/repos.conf` | A different registry file. |
| `RASPY_HOOKS` | none | With `settings`, the hooks of the plugins do nothing: a settings file holds them. |
| `RASPY_CHECK_RULES` | `/etc/raspy/check.sh` | A different file with the rules of the machine for the check at a stop. |

## Tests

```
python3 -m unittest discover -s tests -p 'test_*.py'
node pi/check-command-guard.mjs
```
