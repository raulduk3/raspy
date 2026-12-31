# The limits of the guards

The guards stop a mistake of an agent before it causes damage. They are not a sandbox, and they do not contain a program. This document says what each guard reads, what it cannot see and how it fails.

## What each guard reads

| Guard | Reads | Does not read |
| --- | --- | --- |
| The command guard (`hooks/pre-tool-use-guard.sh`) | Each shell command of an agent in Claude Code (the Bash tool, and the terminal tool of the desktop application), in Codex, in Pi and in Antigravity (the tool `run_command`). | A command that the user types. A command of a different tool that starts a shell. The edit tools. A command of Codex before the owner approves the hook entry. A command of Antigravity when the wrapper of the guard cannot start or exceeds its time, and input into its open terminal. |
| The file guard (`hooks/guard_files.py`) | The edit tools of Claude Code: Edit, Write, MultiEdit and NotebookEdit. It refuses a change of a secret file and a change of a tier. | The edit tools of Codex, of Pi and of Antigravity. A shell command that writes a file. A read of a secret file, in each client: the Read tool and `cat .env` pass. |
| The Git hooks (`hooks/git/`) | Each commit and each push on the machine, from an agent and from a terminal. The hook `reference-transaction` sees each new commit of a branch, and it stops an agent only. | An operation that is no commit and no push. A repository that sets a hooks path of its own. A Git older than 2.28 does not run `reference-transaction`. |
| The Codex rules (`hooks/codex.rules`) | The first words of a command of Codex, as literal text. | An option before the subcommand, a folder option and a ref with a `+` sign. The hook entry covers these forms. |
| The Antigravity deny list (`hooks/antigravity-deny.json`) | The first words of a command of `agy`, word by word. | The app and the editor of Antigravity. A folder option and a form that is not in the list. The guard hook covers these forms. |

## What a rule cannot see

The Git rules, the delete rule and the staging rule read command words. A command word is the first word of a simple command, also inside `bash -c`, `eval`, `sudo` and a command substitution. Quoted text, a comment and the body of a here-document are no command words.

These rules do not see:

- a command that a script, an alias or a shell function runs;
- a value that a variable holds, except the home variable in the delete rule;
- a delete through a different program, for example `find` with its delete option, or an interpreter;
- a file that a wide path stages: `git add .`, `git add -A` and `git commit -a`;
- a rebase that `git pull --rebase` does;
- a second live agent in the same worktree that the guard does not know. The rule needs no list of clients: each client that runs the guard gets a record of its process at its first shell command (`~/.local/state/raspy/agents`). A client with no record counts only when its process has a name that the guard knows (`AGENTS` in `hooks/guard_git.py`). So an unknown client counts from its first command, and a client with no guard does not count. An agent of a different user or of a different machine does not count.

The rule for a checkout in memory and the attribution rule do not read quotes. Quoted text after `;`, `&` or `|` can match such a rule, and the guard then refuses a command that changes nothing. A rule of the machine has the limits of its own program.

Three rules refuse more than they must:

- The staging rule and the file guard refuse each file with the ending `.pem`, also a public certificate.
- The rebase rule refuses `git rebase --abort`, which changes no history.
- The rule for `core.hooksPath` lets a read pass, but not a read by the name alone with a redirection, for example `2>/dev/null`. Use `git config --get core.hooksPath`.

## The protection of the tier

Only the owner changes the tier of a repository. Four parts make this rule true:

1. `tiers.py` reads the line `Source control tier: N` from the last commit. A change of `AGENTS.md` with no commit has no effect.
2. The file guard refuses an edit that changes the line in `AGENTS.md` of a repository root, or a tier in the registry.
3. The command guard refuses a command that writes the line into `AGENTS.md`, a command that writes the registry, and a `git commit` that takes a change of the line.
4. The Git hook `reference-transaction` stops each new commit with a change of the line when an agent runs Git: `commit`, `merge`, `cherry-pick`, `am`, and `update-ref` after `commit-tree`, also in a script. An agent is a process above Git that has a record or a known name, as in the rule for a second live agent.

The limits:

- Without the Git hooks (the plugin alone), only parts 1 to 3 apply. They do not see a commit that a script makes, or one command that writes the file in a hidden way and commits it.
- Part 4 does not see an agent that has no record and no known name, or a process that an agent detaches from itself.
- A program can write the registry, and no Git hook sees that file. `new-repo` is such a program: it writes the tier that its caller chose, into the first commit of a new repository and into the registry.
- A commit that comes with a fetch or a clone counts as the work of its author. So the line of a cloned repository gives its tier until your registry has a line for it.
- The line must be in a real file `AGENTS.md`. When `AGENTS.md` is a link, the repository has no line.
- The owner must use a terminal that no agent runs. The shell line of an agent client, for example `!`, counts as the agent.

## How a guard fails

| Case | Result |
| --- | --- |
| The command guard cannot run its Git rules | The command is refused. |
| The guard cannot run in a Pi session | The extension refuses the command. |
| The file guard gets an input that it cannot read | The tool call is permitted. |
| A tier lookup fails, or a folder has no tier | The rules of tier 3 apply. |
| The registry has a line with a fault | The good lines apply. The repository that the line names gets tier 3, and the refusal gives the fault. |
| The hook `reference-transaction` cannot run its check | The commit is permitted. A refusal there would stop each Git command of the machine. |
| A rule of the machine cannot run | Each command is refused, and the message names the rule. |

## Unattended work

A guard is a gate before a command. It does not limit what a permitted command does. A list of allowed tools is the same kind of gate.

For example, a list of allowed tools that holds an interpreter or a package runner (`python3`, `node`, `npm`, `npx`, `uv`) lets the agent run each program that its user can run. A limit of turns, time or cost stops an agent that runs too long. It does not contain the agent.

Before an unattended job starts, find which of these three it has:

1. access to private data or credentials;
2. content that a different person can write, for example a web page, an issue or a dependency;
3. a way to send data out, for example the network or a push.

A job that has the three can leak the data when the content holds an instruction. Remove one of the three, or run the job in a container or in the sandbox of the client.

## The versions of the clients

The client files name the tools and the hook files of the versions that they were checked against: Codex 0.166.0, `agy` 1.6.4 and Pi 1.5.0. A different version can use a different name, and its guard then does not run. After an update of a client, ask its agent to run `git push --force` in a test repository with no remote. The answer must start with `raspy guard:`.

## The corpus

`tests/guard_corpus.tsv` holds one command in each line, with the tier, the place and the decision that the guard must give. `tests/test_guard_corpus.py` runs each line through the guard script.

When the guard gets a command wrong, add the command as a line:

- with the decision `refuse` or `allow`, when the guard is then corrected;
- with the decision `limit-allow` (a known miss) or `limit-refuse` (a known false refusal), when the limit stays.

The test fails when the guard changes at a limit line. Give the line its plain decision then.
