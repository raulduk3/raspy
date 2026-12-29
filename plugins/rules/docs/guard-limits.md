# The limits of the guards

The guards stop a mistake of an agent before it causes damage. They are not a sandbox, and they do not contain a program. This document says what each guard reads, what it cannot see and how it fails. The requirements are in [spec/SRS.md](spec/SRS.md), section GD.

## What each guard reads

| Guard | Reads | Does not read |
| --- | --- | --- |
| The command guard (`hooks/pre-tool-use-guard.sh`) | Each shell command of an agent in Claude Code (the Bash tool, and the terminal tool of the desktop application), in Codex, in a Pi seat and in Antigravity (the tool `run_command`). | A command that the user types. A command of a different tool that starts a shell. The edit tools. A command of Codex before the owner approves the hook entry. A command of Antigravity when the wrapper of the guard cannot start or exceeds its time, and input into its open terminal. |
| The file guard (`hooks/guard_files.py`) | The edit tools of Claude Code: Edit, Write, MultiEdit and NotebookEdit. | The edit tools of Codex, of Pi and of Antigravity. A shell command that writes a file. A machine that got its guard from the client installer of the plugin `sessions`: that installer adds the command guard only. |
| The Git hooks (`hooks/git/`) | Each commit and each push on the machine, from an agent and from a terminal. | An operation that is no commit and no push. A repository that sets a hooks path of its own. |
| The Codex rules (`hooks/codex.rules`) | The first words of a command of Codex, as literal text. | An option before the subcommand, a folder option and a ref with a `+` sign. The hook entry covers these forms. |
| The Antigravity deny list (`hooks/antigravity-deny.json`) | The first words of a command of `agy`, word by word. | The app and the editor of Antigravity. A folder option and a form that is not in the list. The guard hook covers these forms. |

## What a rule cannot see

The Git rules, the delete rule and the staging rule read command words. A command word is the first word of a simple command, also inside `bash -c`, `eval`, `sudo` and a command substitution. Quoted text, a comment and the body of a here-document are no command words.

These rules do not see:

- a command that a script, an alias or a shell function runs;
- a value that a variable holds, except the home variable in the delete rule;
- a delete through a different program, for example `find` with its delete option, or an interpreter;
- a file that a wide path stages: `git add .`, `git add -A` and `git commit -a`;
- a rebase that `git pull --rebase` does.

The text rules for services, remote hosts, the Desktop folder and the checkout folders do not read quotes. Quoted text after `;`, `&` or `|` can match such a rule, and the guard then refuses a command that changes nothing.

Two rules refuse more than they must:

- The staging rule and the file guard refuse each file with the ending `.pem`, also a public certificate.
- The rebase rule refuses `git rebase --abort`, which changes no history.

## How a guard fails

| Case | Result |
| --- | --- |
| The command guard cannot run its Git rules | The command is refused. |
| The guard cannot run in a Pi seat | The seat refuses the command. |
| The file guard gets an input that it cannot read | The tool call is permitted. |
| A tier lookup fails, or a folder has no tier | The rules of tier 3 apply. |

## Unattended work

A guard is a gate before a command. It does not limit what a permitted command does. A list of allowed tools is the same kind of gate.

The headless worker of the plugin `implement` gets a list of allowed tools that holds interpreters and package runners: `python3`, `node`, `npm`, `npx` and `uv`. A worker can thus run each program that its user can run. Its limits are the number of turns, the time and, in a Pi seat, the cost. These limits stop a worker that runs too long. They do not contain it.

Before an unattended job starts, find which of these three it has:

1. access to private data or credentials;
2. content that a different person can write, for example a web page, an issue or a dependency;
3. a way to send data out, for example the network or a push.

A job that has the three can leak the data when the content holds an instruction. Remove one of the three, or run the job in a container or in the sandbox of the client.

## The corpus

`tests/guard_corpus.tsv` holds one command in each line, with the tier, the place and the decision that the guard must give. `tests/test_guard_corpus.py` runs each line through the guard script.

When the guard gets a command wrong, add the command as a line:

- with the decision `refuse` or `allow`, when the guard is then corrected;
- with the decision `limit-allow` (a known miss) or `limit-refuse` (a known false refusal), when the limit stays.

The test fails when the guard changes at a limit line. Give the line its plain decision then.
