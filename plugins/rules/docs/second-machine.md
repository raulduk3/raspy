# Equip a home from a clone

A client with a plugin install of raspy needs no installer. Claude Code is such a client: install the plugin `rules`, and its hooks guard each session. The other clients get the guard and the session entry from the command `ai-guardrails`, which also turns on the Git hooks. You need no root access.

## The parts

| Part | What it writes |
| --- | --- |
| `codex` | The guard entry in `~/.codex/hooks.json`, the link `~/.codex/rules/default.rules`, and the session entry as a marked block in `~/.codex/AGENTS.md`. |
| `pi` | The guard extension in the `extensions` list of `~/.pi/agent/settings.json`, and the block in `~/.pi/agent/APPEND_SYSTEM.md`. |
| `antigravity` | The hook `raspy-guard` in `~/.gemini/config/hooks.json`, the deny list of `agy` in `~/.gemini/antigravity-cli/settings.json`, the link `~/.gemini/config/skills`, and `~/.gemini/AGENTS.md`: a link to the file of Codex, or the block when there is no part `codex`. |
| `git` | The global `core.hooksPath`, when it is not set. |
| `commands` | A link in `~/.local/bin` for each command of each plugin, for example `raspy-spec`: the skills name the commands by their bare name. A command that the path gives already gets no link. |

Each client part also makes a link for each skill in `~/.agents/skills`.

The command writes no file for a client that the machine does not have. A client is there when its folder is in the home (`~/.codex`, `~/.pi/agent`, `~/.gemini/antigravity*`) or, for Codex and Antigravity, when its command is on the path. The command keeps each other setting, each hook, each link and each line that is yours.

## Steps

You need Git, Python 3 and Bash, and a clone of raspy that stays in its place: each link and each entry points into the clone.

1. Clone raspy. The folder is your choice:

```bash
git clone https://github.com/raulduk3/raspy.git ~/dev/raspy
```

2. Equip your home:

```bash
~/dev/raspy/plugins/rules/bin/ai-guardrails install
```

   To select a part, name it. This example equips Codex, links the commands and leaves Git as it is:

```bash
~/dev/raspy/plugins/rules/bin/ai-guardrails install codex commands
```

3. Check the result. The command prints nothing when the home is complete:

```bash
~/dev/raspy/plugins/rules/bin/ai-guardrails status
```

4. On a new version of raspy, pull the clone and run step 2 again:

```bash
git -C ~/dev/raspy pull
```

Codex reports a new or changed guard entry. Approve it one time in the hook review of Codex.

When `~/.local/bin` is not on the command path, the command says so and gives the line for the profile of your shell.

The Git hooks apply to each repository of the machine and to a push that you type in a terminal: a repository with no tier refuses a push of `main`. Give each repository of yours its tier; see [source-control.md](source-control.md).

Run the command from the clone, not from the plugin. The Bash tool of Claude Code also finds a command `ai-guardrails` in the plugin cache. That copy prints one line and changes nothing.

## Your names, folders and words

The session entry uses general terms, such as "the owner". A values folder gives them your names. It can hold two files, and each one is optional:

- `machine.md`: free text with the names, the report folder, the projects folder and the rules of this machine;
- `owner-words.md`: the meaning of your short words, in the form of the example `skills/develop/owner-words.md`.

Make the folder outside the clone, because raspy is public, and name it in each call:

```bash
~/dev/raspy/plugins/rules/bin/ai-guardrails install --values ~/.config/raspy/values
```

Rules that a guard must enforce on your machine have their own place: [machine-rules.md](machine-rules.md).

## The hooks of Claude Code: one owner

Claude Code runs a hook of a settings file and the same hook of a plugin two times. So one of them owns the hooks. With the plugins alone, the plugins own them and you do nothing. If you write the hooks of raspy into a settings file, for example the managed settings of a machine with many users, set `RASPY_HOOKS=settings` in the `env` part of that file. Each hook of a plugin of raspy then does nothing.

## A cloud session

A cloud session reads no file of the machine. For a client with cloud sessions and plugins, add the marketplace `raulduk3/raspy` in the account and turn on the plugins that you use. The branch rules of the Git host are the guard of each other cloud agent.

## The options

| Option | Meaning |
| --- | --- |
| `codex`, `pi`, `antigravity`, `git`, `commands` | The parts. With none, each client that the machine has, `git` and `commands`. |
| `--values` | The folder with `machine.md` and `owner-words.md`. |
| `--home` | The home to equip. The default is your home. |
