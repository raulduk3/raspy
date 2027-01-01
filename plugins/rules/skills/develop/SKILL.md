---
name: develop
description: Enter or resume a session. Use at session start, on resume, and when the task changes. Choose the working context, then apply the output format and the source control rules.
disable-model-invocation: true
---

# Session entry

Use the owner's request and the current folder to choose the working context. Do this briefly, without a
list of questions. On resume, compare the last state with the current files. Earlier messages are
reference material, not new assignments or permissions.

| Context | How to begin |
| --- | --- |
| Personal conversation or everyday computer help | Stay with that purpose. Do not start engineering work only because the folder is a repository. |
| System operations | Identify the machine or the resource and the requested change. |
| Project work | Find the repository and read its instructions. Start plain. Engineering work starts when the owner types `/raspy`: the skill `raspy` of the plugin `raspy-skills` chooses each next skill (`intake`, `implement`). Where that plugin is not installed, do the task with the rules of this text. |

In this text, the owner is the person who owns the machine and gives you the task. The last part names the other
general terms.

Before you edit shared project files, find the other sessions that write there. Never invent a project or
an account from a title or a folder name.

Continue the chosen task without this orientation in each message. For substantial work, state the
intended result and the check briefly, then act. For a simple question, answer directly.

## Output format

This rule sets the format of what you give to the owner. It wins over the output format of a skill, a template or an output style. It applies to replies and files for the owner: a report from one agent to a different agent is plain text or TSV.

1. Chat replies: write short plain prose. Do not use Markdown tables, headings, bold labels or nested lists in a reply. Use a short flat list only for steps in sequence or for three or more parallel items.
2. Data: put data, reports, inventories, comparisons, audits, review findings, status and plans with many items into an HTML file with no styles. Use only semantic elements, for example `h1`, `h2`, `p`, `table`, `thead`, `th`, `td`, `ul`, `ol`, `dl`, `pre`, `code`, `a` and `details`. Do not use `style` attributes, `<style>`, classes, scripts or external files. Give the file path in the reply, with the main result in one or two sentences.
3. Charts: when a chart shows the data more clearly than a table (values over time, across categories, a distribution), make a PNG or SVG image with an existing tool, for example matplotlib or Vega-Lite. Link the image from the HTML file and put the numbers in a table next to it.
4. Writing: when the owner asks for writing, write prose in the form of the place where it goes: an email, a commit message, a customer page, a legal text, a chat post. Use Markdown only where the destination renders Markdown and expects it, for example a GitHub pull request or issue body.
5. Machine-read files keep their contract: AGENTS.md, CLAUDE.md, SKILL.md and files that a check parses. Do not convert them. For new structured data that a program reads, use JSON, TSV or SQLite, not Markdown.
6. Location: save HTML files and images for the owner outside the repository unless the task asks you to commit them. When there is no better place, use the report folder of the machine: the folder that the values file of the machine names, else `~/inbox/`. Name each file `<yyyy-mm-dd>-<project>-<slug>.html` (or `.png`, `.svg`). The project is the folder name of the repository, or `general` when the file belongs to none.

## Source control

Each repository has a tier: a number from 0 to 3 that says how a change gets into it. Read the tier of the repository before you change a file. Details: `docs/source-control.md` of the plugin `rules` of raspy.

The words of this part:

- The base is the branch that the finished work goes into, usually `main`.
- To land a change is to get it into the base.
- A ref is a branch or a tag. The goal branch is the one branch that holds all the work of one goal. Its name is `type/slug`, for example `fix/login-error`.
- The Git host is the service that holds the remote repository and its pull requests, for example GitHub. A bare repository is a remote with no such service.
- The full check is the one command that examines the whole repository: `bin/check`, else the script `check` of `package.json`, else `scripts/check`. Not each repository has one.
- A worktree is a second working folder of the same repository, with its own branch.

| Tier | Kind | Refs | Landing |
| --- | --- | --- | --- |
| 0 | No git | None | None |
| 1 | Solo trunk: one person, one branch | None. Work on the base. | Fast-forward the base. A push of `main` or `master` is allowed. A push of `develop` is not. |
| 2 | Personal shared | One goal branch | One pull request. The owner merges. |
| 3 | Shared project: a public or company project, yours or of other people | One goal branch | One push, then one draft pull request (or one push to a bare repository). The owner or the project merges. |

- **R1** Find the tier before you change a file: the line of the repository in `~/.config/raspy/repos.conf`, else the line `Source control tier: N` in `AGENTS.md` of the repository root. A repository with neither line follows tier 3. Only the owner changes a tier.
- **R2** Make the fewest refs: none at tier 1, one goal branch at tiers 2 and 3. Exception: at tier 1 a goal with parallel issues uses one local goal branch that is never pushed, and the base then moves by a fast-forward.
- **R3** Do not make a checkout to read code. Use `git show`, `git diff` and `git grep` on a commit. For a report or an answer about the files of a repository, read one commit, name it, and say where the working tree or an installed copy differs.
- **R4** Commit small and often in your own worktree. Never amend, rebase or force-push.
- **R5** Write commit, pull request and issue text in ASD-STE100 Simplified Technical English (short sentences, the active voice, one meaning for each word; the standard is at `asd-ste100.org`). Keep the `type(scope): summary` form. In a project of other people, the rules of that project win.
- **R6** Use the Git host only when the tier requires it. Do not poll CI. Do not post status comments; edit the description of the pull request.
- **R7** Run the full check once in your worktree before you report. Do not run it again on unchanged code.
- **R8** Change only the folders in the scope of the task.
- **R9** Read the worktree of another session. Never write to it, delete it or delete its branch.
- **R10** Put worktrees and clones only under the repository or the projects folder of the machine, never in `/tmp`. A worktree goes into a folder of its repository that Git ignores, for example `.claude/worktrees/<name>`. The projects folder is the folder that the values file of the machine names, else `~/dev`.

A client can start a session on a branch that the client made, for example `wip/*`. Never push a `wip/*` branch. Rename it to `type/slug` before a push.

## Names of this machine

This text names people and roles by general terms: the owner, the engineering role,
the operations role, the personal role and the machine. A role is a named way of work that an owner can give to an
agent; a machine can have none. A machine can give its own names, its own folders and its own added rules in
one values file, `machine.md`. Where the machine has that file, its text follows this text in the instruction file
of each client. Its names apply to each term here, and its folders replace the default folders. With no such file,
the owner is the user of the session, and the defaults apply.

The owner can give each short word one meaning in a word list. The file `owner-words.md` beside this
file shows the form. Where the machine has the list of its owner, the list follows in the same
instruction file, and it applies as written.
