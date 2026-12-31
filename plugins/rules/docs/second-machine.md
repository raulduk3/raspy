# Equip a home from a clone

This page tells you how to give a home the skills, the session entry and the guards for Claude Code, Codex, Pi, Antigravity and Git. One clone of raspy and one command do the work. You need no root access and no other program of raspy.

For Claude Code alone you do not need this page: the plugin `rules` has its own hooks. See the README of the plugin.

Some owners have a machine layer: a private repository that installs raspy for each user of one machine, for example a server, and gives it their names and rules. No part of raspy makes one. This page calls such a machine "the server" and each different machine "a second machine".

## What the machine gets

| Part | Place | Readers |
| --- | --- | --- |
| A link for each skill of each plugin | `~/.claude/skills`, `~/.agents/skills` | Claude Code; Codex and Pi read `~/.agents/skills`; Antigravity reads it through the link `~/.gemini/config/skills` |
| The session entry, the values of the owner and the two rules | A marked block in `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.pi/agent/APPEND_SYSTEM.md`; the link `~/.gemini/AGENTS.md` to the file of Codex | Claude Code, Codex, Pi, Antigravity |
| The hooks of Claude Code, with `RASPY_HOOKS=settings` | `~/.claude/settings.json` | Claude Code |
| The command rules and the guard entry of Codex | `~/.codex/rules/default.rules`, `~/.codex/hooks.json` | Codex |
| The guard hook of Antigravity and the deny list of `agy` | `~/.gemini/config/hooks.json`, `~/.gemini/antigravity-cli/settings.json` | Antigravity |
| The Git hooks | The global `core.hooksPath` | Git |

A skill starts by its bare name: `/raspy` in Claude Code, `$raspy` in Codex, `/skill:raspy` in Pi.

## What you need

| Need | Why |
| --- | --- |
| Git, Python 3 and Bash | The commands of the plugins use them. |
| A clone of raspy that stays in its place | Each link and each include points into the clone. |
| The values folder of the owner (optional) | It gives the names for the general terms of the session entry, and the words of the owner. With no folder, the entry keeps its general terms. |

The values folder holds two files: `machine.md` and `owner-words.md`. `machine.md` is free text: the names for the general terms of the session entry, the report folder and the projects folder of the machine, and rules that only this machine has. `owner-words.md` has the form of `skills/develop/owner-words.md` of the plugin. Make the two files in a folder of your choice, for example `~/.config/raspy/values`. An owner with a machine layer keeps them there, in `skills/develop/`, and copies that folder. Do not put it in the clone of raspy: raspy is public.

## Steps

1. Clone raspy to a folder that stays:

```bash
git clone https://github.com/raulduk3/raspy.git ~/dev/raspy
```

   The folder is your choice. The steps below use `~/dev/raspy`.

2. Equip your home. Without a values folder, omit `--values` and its path:

```bash
~/dev/raspy/plugins/rules/bin/ai-guardrails install --release none --values ~/.config/raspy/values
```

3. Check the result. The command prints nothing when the home is complete:

```bash
~/dev/raspy/plugins/rules/bin/ai-guardrails status --release none --values ~/.config/raspy/values
```

4. On a new version of raspy, pull the clone and run step 2 again:

```bash
git -C ~/dev/raspy pull
```

The command changes nothing when the home is already complete, so you can run it again at any time.

Codex reports a new or changed guard entry. Approve it one time in the hook review of Codex.

Run the command from the clone, not from the plugin. After `/plugin install rules@raspy` the Bash tool of Claude Code also finds a command `ai-guardrails`, in the plugin cache. That copy prints one line and changes nothing.

The command writes the files of each client, also of a client that you do not have. The Git hooks then apply to each repository of the machine and to a push that you type in a terminal: a repository with no tier refuses a push of `main`. Give each repository of yours its tier; see [source-control.md](source-control.md).

## Hooks: one owner on each machine

Claude Code runs a hook of a settings file and the same hook of a plugin two times. So each machine has one owner of its hooks:

| Machine | Owner of the hooks | How the plugins know |
| --- | --- | --- |
| The server | The managed settings, which the machine layer writes | The managed settings set `RASPY_HOOKS=settings`. |
| A second machine, equipped as above | `~/.claude/settings.json` | The command sets `RASPY_HOOKS=settings` there. |
| A machine with only the plugins | The plugins | The variable is not set, so the hooks of the plugins run. |

A repository that `new-repo` made names the marketplace raspy and the plugins rules, implement and method in its `.claude/settings.json`. Claude Code downloads no plugin for a project file. On a machine with no install of raspy, install each plugin one time in the repository:

```bash
claude plugin marketplace add raulduk3/raspy
claude plugin install method@raspy
```

Do the same for `rules@raspy` and `implement@raspy`. On a machine whose settings own the hooks, these plugins add their skills, and their hooks do nothing.

The title hook of the sessions comes from the plugin `sessions` (`hooks/hooks.json`).

## A cloud session and the chat of the desktop application

A cloud session and the chat of the desktop application read no file of the machine. They read the plugins of the claude.ai account of the user. Add the marketplace and the plugins in the account:

1. Add the marketplace `raulduk3/raspy`.
2. Turn on the plugins `rules`, `implement` and `method`.

There a skill starts by the name of the plugin and the skill, for example `/method:raspy`. In a cloud session the hooks of the plugin rules run, because no settings file of a machine owns them.

## The options of the command

| Option | Value | Meaning |
| --- | --- | --- |
| `--release` | `none` | Equip from raspy alone, with no release of a machine layer. |
| `--release` | A folder | The release of a machine layer (the server). |
| `--values` | A folder | The folder with `machine.md` and `owner-words.md`. The default is `skills/develop` of the release. |
| `--home` | A folder | The home to equip. The default is your home. |
| `--role` | A name | Only with a release: the home of a role gets its row of the role table. |
