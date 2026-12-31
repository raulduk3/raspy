# The rules that a machine adds

The guard of raspy holds the rules that are the same for each person and each client. A machine can add its own rules, for example "no restart of a service from an agent session". The rules of the machine stay outside raspy, and the guard runs them for each client: Claude Code, Codex, Pi and Antigravity.

## A rule of the command guard

A rule is one program with a name that ends in `.rule`. The guard looks in two folders, in this sequence, and runs the files of a folder in the sequence of their names:

| Folder | For |
| --- | --- |
| `/etc/raspy/guard.d` | Each user of the machine. |
| `~/.config/raspy/guard.d` | One user. |

The rules of raspy run first. A rule of a machine can add a refusal. It cannot permit a command that raspy refuses.

| The rule gets | What it is |
| --- | --- |
| Standard input | The text of the command, as the client gave it. |
| `RASPY_GUARD_CWD` | The folder of the command. |
| `RASPY_GUARD_TIER` | The tier of the repository, 0 to 4. |

| The rule answers | Result |
| --- | --- |
| Status 0 | The command is permitted, and the next rule runs. |
| Status 2 | The command is refused. The standard output is the reason, in one line. |
| A different status, or the file cannot run | The command is refused, and the message names the file. |

A broken rule thus stops each command, so that you see the fault. Keep a rule short: it runs before each shell command, and Codex and Pi stop the guard after 20 to 30 seconds.

An example, `~/.config/raspy/guard.d/10-services.rule`:

```bash
#!/usr/bin/env bash
if grep -Eq '(^|[;&|] *)(sudo +)?systemctl +(restart|stop)\b'; then
  echo 'a restart of a service belongs to the owner'
  exit 2
fi
```

Make it executable, then test it:

```bash
printf '%s' '{"tool_input": {"command": "systemctl restart web"}}' | hooks/pre-tool-use-guard.sh
```

Run the line in the folder of this plugin. The guard prints the reason and exits with 2.

No variable moves the two folders, because a project or a session could then turn a rule off. An agent with your user rights can still edit the folder in your home. Put a rule that must hold for each session into `/etc/raspy/guard.d`.

## The check at a stop

`hooks/check-once.sh` reads `/etc/raspy/check.sh`, a Bash file, before it selects the check. The variable `RASPY_CHECK_RULES` names a different file. The file can do two things:

- set `RASPY_CHECK`, the command of the check. The file `~/.config/raspy/env.d/<folder>.sh` of a repository wins over it;
- define the function `raspy_check_busy`. When it exits with 0, the check does not start, and its output is the reason. Use it when two checks at the same time collide.

## Different clients

| Client | Where a machine adds more |
| --- | --- |
| Codex | A second file in `~/.codex/rules`. `ai-guardrails` owns `default.rules` only. |
| Claude Code | A hook of your own in your settings. Set `RASPY_HOOKS=settings` when your settings also hold the hooks of raspy; see [second-machine.md](second-machine.md). |
| Antigravity | A named hook of your own in `~/.gemini/config/hooks.json`. |
| Pi | An extension of your own in `~/.pi/agent/settings.json`. |
