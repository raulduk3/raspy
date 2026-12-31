---
name: new-repo
description: >-
  Start a new project from zero: create a repository from the templates with `new-repo`, local
  by default or with GitHub on request, add its line to `repos.conf`, then hand the goal to `intake`.
---

# new-repo

`new-repo` creates a repository from the templates of this plugin. Claude Code puts the command on the command
path; in a different client use the full path of `bin/new-repo` in this plugin. The files are language-neutral: `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, and the hygiene
and version scripts (`scripts/check`, `scripts/version.py`). It
writes no language skeleton. The project adds its own build and checks in `scripts/check-local`.
It commits on `main`, tags `v0.1.0`, and writes the source control tier in `AGENTS.md`.

## Tiers

- Tier 1 (solo trunk) and tier 2 (personal shared): `main` and release tags only. No `develop` branch.
- Tier 3 (protected company): `main` and `develop`. The checkout stays on `develop`.
- Tier 4 (fork): `main` only, with work on `local/*` branches. Use it for a copy of the project of another person.
- `--tier N` sets the tier. The default is 2 with `--personal`, and 3 without it. Tier 3 is the layout of a team with
  a reviewer. For a person who works alone, give `--personal` or `--tier 1`.

## Procedure

1. **Ask only what changes the command:** the directory, whether it is
   the owner's own project (`--personal`) or professional work, and whether it needs GitHub now.
   Local is the default and needs no network; GitHub can be added later.
2. **Run** `new-repo <directory> --register [--personal] [--tier N] [--owner <login>]`.
   - `--owner` is required when `gh` is not logged in; locally it only names the repository in
     `repos.conf` (`<owner>/<name>`).
   - With `--github <owner>/<name> [--private|--public]` it also creates the GitHub repository,
     pushes the branches and applies the branch rules of the tier. That leaves the machine: confirm first, and
     never for a professional repository without the owner's word.
   - `--register` is optional. `AGENTS.md` of the new repository holds the tier. The line gives also the base and
     the tracker. It adds the line `<owner>/<name> <path> local|owner <base> tier=N tracker=files|github`
     to `~/.config/raspy/repos.conf`. The base is `main`, or `develop` at tier 3.
     The tracker is `files` for a local repository and `github` for a GitHub-backed one.
3. **Verify** from the new checkout: `git branch --show-current` is the base, `repos.conf` holds the
   line, and `scripts/check` passes.
4. **Hand over** to the skill `intake` with the goal of the owner as the source. It writes the
   goal and the issues; the skill `implement` then builds them.

The file `.claude/settings.json` turns on the plugins `method`, `implement` and `rules` for each person who opens the
repository in Claude Code. The hooks of `rules` then guard the shell commands. The plugins `spec` and `calc` are
optional: add them there when the project uses them. Delete the file when the owner does not want this.

A project that needs a language skeleton adds it in its first change. `runbooks/new-repo.md` has
the GitHub settings that are done by hand.
