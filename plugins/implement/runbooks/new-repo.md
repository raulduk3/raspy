# Runbook: a new repository

One command makes a repository from the templates of this plugin. A repository is local unless `--github` is
given; only a GitHub-backed one needs section 2.

## 1. Initialize

```
new-repo <directory> [--owner <login>] [--personal] [--tier N] [--register] [--github <owner>/<name>] [--private|--public]
```

- Copies `templates/` into the directory: `AGENTS.md`, `CONTRIBUTING.md`, `CLAUDE.md`, the pull request template, `CODEOWNERS` (with your login), Dependabot, the `checks` and `release` workflows, language-neutral `scripts/check`, `scripts/checks/hygiene.py`, `scripts/version.py`, and `docs/VERSIONING.md`.
- Writes a `.gitignore`, a `README.md` stub and a tiny hygiene test. Project-specific build/test commands belong in executable `scripts/check-local`, not in the skeleton.
- Creates the repository on `main` and tags `v0.1.0` on the first commit so the version derives. At tier 3 it also creates `develop`; tiers 1, 2 and 4 use `main` and release tags only.
- With `--github`, creates the GitHub repository with `gh`, pushes its branches and applies the branch rules of the tier (`github/rulesets/`). Tier 1 (`main-tier1.json`) permits a push of `main`. Tiers 2 and 4 (`main-tier2.json`) need a pull request and the checks, and no approval, because one person cannot approve their own pull request. Tier 3 (`main.json`, `develop.json`) needs the approval of a code owner, so it needs a second person.
- Before it creates the GitHub repository, the command asks the Git hooks of the machine about the first push. A hook that protects `main` refuses it (the hooks of the plugin `rules` do at tiers 2 to 4). Then nothing goes to GitHub, the command ends with code 3, and it prints the commands that the owner runs in a terminal.
- Git needs a name and an email. With none, the command stops before it writes a file.
- The variables `RASPY_OWNER_NAME` and `RASPY_TIME_ZONE` set the name of the owner in the text and the zone of Dependabot. `new-repo --help` gives their defaults.

- `--tier N` sets the source control tier (default 2 with `--personal`, else 3). `AGENTS.md` of the new repository states the tier and the issue tracker, and no other file is necessary.
- `--register` is for a machine that has a registry of its repositories: it adds the line of the repository to `~/.config/raspy/repos.conf`.

Next, the skill `intake` turns the goal into issues, and the skill `implement` builds them.

## 2. GitHub, by hand (GitHub-backed repositories only)

1. Settings, General: default branch `main` (`develop` at tier 3); allow merge commits only; delete head branches on merge.
2. Settings, Code security: enable Dependabot alerts and security updates.
3. If the plan allows automatic code review, turn it on for every pull request.
4. Create the milestone for the first minor version.

## 3. First change

Make the first change as the tier says (on `main` at tier 1 and in a local repository, else on a branch `docs/readme` from the base): write the README (what the repository contains, how to use it, where the contracts are) and run `scripts/check`. If the project already has a concrete language or runtime, add its commands to executable `scripts/check-local` in that first change. In a GitHub-backed repository at tier 2 or 3, open the pull request with the template. The owner merges it, which proves the branch rules on a real change.
