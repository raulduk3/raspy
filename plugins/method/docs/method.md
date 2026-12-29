# The method of raspy

The plugin `method` holds the engineering method of the platform: 34 skills. `/raspy` is the front door
for one engineering change that needs rigor. Its playbooks, the principles and the other skills are the
same for each client, each agent and each seat. The skills are adapted from pstack by Lauren Tan and from
the skills of Matt Pocock (both MIT, see `NOTICE`) and are written for this platform.

The paths of this page that start with no `/` and no `~` are paths of the plugin (installed:
`/opt/raspy/current/plugins/method`).

## How to reach a part

| A text says | Read |
| --- | --- |
| the skill `how` | `skills/how/SKILL.md` in full (in a home: `~/.claude/skills/how/SKILL.md` or `~/.agents/skills/how/SKILL.md`) |
| the playbook `bug-fix` | `skills/raspy/playbooks/bug-fix.md` |
| the principle **Prove It Works** | the section with that title in `skills/principles/SKILL.md` |

A person starts a skill with `/<name>` (Codex: `$<name>`, Pi: `/skill:<name>`). Antigravity reads the same skills. Most skills have the flag
`disable-model-invocation: true`, so the model does not start them from its list. An agent reaches such a
skill when it reads the file. The model starts `unslop` and `typescript-best-practices` itself. A loop
worker has no person: its brief names the playbook file to read (`raspy-implement method <labels>`).

## Which skill takes which work

| Work | Skill |
| --- | --- |
| A plan with open decisions | `grill`, then `intake` |
| A goal, notes, a transcript, a specification change | `intake` (`distill` first for a raw record; `spec-lint` checks) |
| Many ready tasks on one goal | `implement` (`raspy-calc tasks` gives the rounds) |
| One change that needs rigor: a feature, a bug, a refactoring, a review | `/raspy` |
| A number in an answer | `calc` (`raspy-calc`); a measured number: `benchmark-checklist` |
| No clear skill | `/raspy`: it has a route to each skill |
| A question about the method; a task to make deeper; the expert words for it | `method-help`; `sharpen`; `reframe` (`in-your-own-words` restates the goal) |
| What changed since the last message of the owner | `ketchup` |
| A mistake that agents repeat; instruction text that a check can replace | `correct`; `no-prose` |
| A race, an invariant or a state machine that tests do not reach | `formal-verification-skill`, then `statechart` for a TLA+ model or a Lean 4 proof |
| A fold, a landing, a push, a merge, a watch on a pull request | `implement` and the owner |
| A task that a different skill set names | the row of `docs/skill-map.tsv` |

`docs/skill-map.tsv` has one row for each skill of the two sources. The status says how raspy does that
work: `adapted` (a method skill, written from that skill), `covered` (the home does the same work),
`partly` (the note gives the gap; tell the owner when it matters), `new` (a skill written for this
platform), `later` (not adapted; the owner decides), `not-taken` (the note gives the reason). Use the
home. Do not install the upstream skill.

## Models

A skill names a tier slug (`judgment-max`, `judgment.2-max`, `implementation-xhigh`), never a product.
`raspy-model resolve '<role or slug>' --runtime <claude|codex|pi|openrouter>` prints the model, a tab and
the effort; `--all` prints one line for each member of a panel. The `Agent` tool of Claude Code takes the
family name (`opus`, `sonnet`, `haiku`, `fable`). When two members of a panel get the same family, run it
once and say that the panel had fewer families. The skill `models` changes the model file of the machine.

## Steps that stay with the owner

The guard hook of the plugin `rules` refuses these for each agent: `git rebase`, `git commit --amend`,
`git reset --hard`, a force push, a push to `main` or `develop`, `gh pr merge`, `gh pr ready`, a deploy and
a restart of a service. Commit in the intended order. A correction is a new commit. Stop at "ready to
land" and give the owner the exact command. The tier of the repository decides the rest
(`docs/source-control.md` of the plugin `rules`).

A repository with no forge has no pull request: the branch is ready, its description is in
`.worker-pr.md`, and the owner lands the goal with `raspy-implement land`. Tasks are files in `docs/tasks/`.

## A team

On an OpenRig team the `control.lead` seat follows the playbook `orchestrate`, each `workers.*` seat reads
the playbook that its brief names, and the `review.overseer` seat runs the skill `interrogate` on a
finished unit. A seat sees the skills of its home.

## Scripts

| Script | Use |
| --- | --- |
| `skills/raspy/scripts/check-plan.mjs <plan.md>` | Checks the form of a plan of the playbook `multi-phase-plan` (needs `node`). |
| `skills/raspy/scripts/worktree-audit.sh [repo]` | Prints one row for each worktree with a proposed bucket. It deletes nothing; the owner removes a worktree. |
| `skills/show-me-your-work/scripts/log.sh` | Appends one decision to a tab-separated log. |
| `skills/statechart/scripts/statechart` | Checks a TLA+ model or a Lean 4 proof and writes Mermaid charts (needs `node`, and Java with `tla2tools.jar` or Lean 4). |
