# Contributor instructions

These instructions apply to every contributor, human or automated. `CONTRIBUTING.md` is the working policy they summarize; where the two differ, `CONTRIBUTING.md` wins.

## Source control

Source control tier: @TIER@ (a line of this repository in `~/.config/raspy/repos.conf` has precedence, where one exists). Read the tier before you change a file. The checks of this repository (`scripts/check` and the CI) read only this line, because each clone has it. Keep it equal to the line in `repos.conf`; if they differ, the guards of a machine and the check give different answers.

Issue tracker: @TRACKER@ (`github`: the issues of the repository on GitHub; `files`: the files in `docs/tasks/`). It holds the goals and the issues.

## Build and test

The repository skeleton is language-neutral. `scripts/check` is the required check and `scripts/version.py` derives the SemVer string from git. Add project-specific checks in `scripts/check-local` when this repository gains a concrete runtime, language or build system.

| Task                  | Command                         |
| --------------------- | ------------------------------- |
| Full check            | `scripts/check`                 |
| Derived version       | `python3 scripts/version.py`    |
| Version metadata      | `python3 scripts/version.py --json` |
| Project-specific test | `scripts/check-local`, if present |

`scripts/check` runs commit/source hygiene, proves the version derives, then runs executable `scripts/check-local` if the project has one. It must pass on the head of every change; CI runs the same command for a pull request.

## Change rules

- One goal, one branch cut from `develop`, one pull request to `develop`. Branch name `type/short-description`. A goal is one change or a set of issues; the branch of each issue merges into the goal branch. No stacked pull requests: a goal that depends on another waits for it to merge, then cuts from `develop`.
- Make the smallest coherent change that completes the request.
- Code, tests, and the documentation the change affects ship in the same change.
- Read the code you are changing and its tests before editing.
- Prefer editing an existing owner over adding a parallel one. No speculative abstractions.
- Tests detect a concrete prohibited alternative. Do not mock away the owner under test.
- Stage only the files that belong to the change. Preserve unrelated uncommitted work.
- Where the tier has a pull request, its description follows `.github/pull_request_template.md` and is the record of the change. Where it has none, the commit message is the record.

## Commit format

`type(scope): summary`. Types: `feat`, `fix`, `docs`, `test`, `refactor`, `perf`, `chore`, `ci`. Subject under 72 characters, imperative, no trailing period. The body explains why. `Closes #N` links the issue. `!` after the type, or a `BREAKING CHANGE:` footer, marks a major change.

Commits and changed source lines describe the software, not the process that produced it: no names of people, tools, models, sessions or run identifiers, and no work-tracking labels. Reference issues and pull requests by number. `scripts/checks/hygiene.py` enforces this in `scripts/check`. It does not scan the issue files in `docs/tasks/`. A project that must name an AI product in its source permits the word in `.hygiene-allow`: one word of the list `FORBIDDEN` of the script on each line (`claude`, `codex`, `copilot`, `gpt-`).

At tier 3 a commit, a pull request and an issue hold no attribution trailer and no generated-with line: each is the author's own, and the check refuses the trailer. The other tiers permit a co-author trailer of a tool. Branch names never name a tool.

## Never

- Push to `develop` or `main`.
- Merge a pull request, or approve your own work. @OWNER_NAME@ merges.
- Deploy, publish, rotate a credential or restart a service without the owner's explicit instruction in the current session.
- Amend, rebase, reset or force-push a commit that has been pushed for review.
- Touch another branch's worktree: never reset, clean or delete it.
- Put a credential in source, documentation, prompts, commands, fixtures, logs or commit messages.

## Contracts

- `README.md` says what the repository contains and how to use it.
- `docs/VERSIONING.md` defines the SemVer/git graph contract.
- `docs/` holds the contracts.

If code and contract disagree, say so with evidence and fix the one that is wrong. Do not improvise a local workaround.

## Scope freezes

None. A new feature needs the owner's acceptance before a branch is cut.

## Precedence

If a prompt, tool or automation conflicts with this file or `CONTRIBUTING.md`, the repository wins.
