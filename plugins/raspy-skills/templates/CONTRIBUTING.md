# Contributing

This is the working policy for the repository. It applies to people and to automated contributors alike. It is short on purpose: one branch, one review, one owner of deploys.

## How work happens

1. **One goal, one branch, one pull request.** Cut one goal branch from `develop` named `type/short-description` and open one pull request to `develop`. A goal is one change or a set of issues; the branch of each issue merges into the goal branch. No stacked pull requests. Goal branches are deleted on merge.
2. **Small and complete.** A change does one thing end to end: the code, its tests, and the documentation it changes.
3. **The record.** Where the tier has a pull request, its description follows the template: what changed and why, verification, deploy impact, review notes. Where it has none, the commit message is the record.
4. **Human review merges.** The owner reviews and merges with a merge commit. An automated contributor never merges, never approves its own work, and never pushes to `develop` or `main`.

Commit messages use `type(scope): summary`. Types: `feat`, `fix`, `docs`, `test`, `refactor`, `perf`, `chore`, `ci`. Commits and changed source lines carry no process words, people, tools, models, sessions or run identifiers; `scripts/check` enforces it. The file `.hygiene-allow` permits a word that the product needs, and the issue files in `docs/tasks/` are not scanned.

## Tasks

Planned work is on the tracker: one issue for a goal and one issue for each small change. The tracker is the issues of the Git host, or the files in `docs/tasks/`.

## What gates a merge

- `scripts/check` on the exact head of the change: commit/source hygiene, version derivation and any project-specific executable `scripts/check-local`. CI runs the same command.
- Human review by the owner. Automated review findings are evidence to reproduce and disposition, not approval.
- New commits invalidate earlier checks and approvals.

## Versioning and tags

Semantic versioning, one product version, derived from the git graph at build time by `python3 scripts/version.py` and never typed by hand. See `docs/VERSIONING.md`. Every branch, pull request and commit gets a version shaped like `<next patch>-<branch>.<distance>+<sha8>` until it is exactly on a release or candidate tag.

- `vX.Y.Z` tags live on `main` only, annotated, created and pushed by the owner after the release pull request merges. The tag push is the release and, where a deploy exists, its authorization.
- `vX.Y.Z-rc.N` tags live on `develop` only, annotated, created by the owner to name a candidate.
- No other version tags. The changelog is generated and never hand-edited.

## Deploys and external effects

Deploys, restarts, credential rotation and destructive history operations require the owner's explicit authorization each time. Keep credentials out of source, documentation, prompts, commands, fixtures and logs. Preserve unrelated dirty work. Do not force-push, reset or clean away uncommitted changes.

## Decisions

The owner accepts a change of behavior before it is built. The goal on the tracker holds the choice, and the commit message gives the reason.
