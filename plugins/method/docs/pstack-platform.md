# pstack on this platform

pstack is Lauren Tan's (poteto's) set of engineering skills for Cursor, MIT licensed. This
platform uses it as its engineering method: `/raspy` is the front door for any engineering
task that needs rigor, and its playbooks, principles and routed skills are the shared contract
between every tool, agent and seat that writes code here. Her text is kept as she wrote it. This
page says what her Cursor-specific names mean on this machine. Where her text and this page
disagree about a tool name, this page wins. Where they disagree about method, hers wins.

## Where it lives

The paths of this table that start with no `/` and no `~` are paths of the plugin `method` of raspy
(installed: `/opt/raspy/current/plugins/method`).

| Path | What |
| --- | --- |
| `vendor/pstack/` | Her tree, unmodified, at the commit in `vendor/pstack/UPSTREAM`. Never edit it. |
| `skills/<name>/` | The installed copies, built by `bin/pstack-port`. The list is `ported.txt`. |
| `overlays/<name>/` | Whole-file adaptations that replace the vendored file. Today `setup-pstack`; `unslop` and `typescript-best-practices`, whose front matter has no `disable-model-invocation` here, so that the model applies each one when it fits; and for `/raspy` its playbooks (see "Playbooks that the platform hides"), `scripts/worktree-audit.sh` and `scripts/package.json`. |
| `/etc/raspy/pstack-models.md` | The per-role model file (her `pstack-models.mdc`), one for the owner and every agent under every harness. Where a machine layer installs it, its source is a file of that layer, which `/setup-pstack` edits. |
| `~/.config/raspy/pstack-models.md` | A user's personal override of single lines. `bin/pstack-model show` names the file each line comes from. |

A port changes little. Her front door, `poteto-mode`, is named `/raspy` here, in its folder,
frontmatter, description and every mention in her Markdown (her TypeScript keeps its internal
names). In every skill the frontmatter `name` becomes the folder name, and one line after the
frontmatter points here. A skill with `disable-model-invocation: true` also gets `agents/openai.yaml`
with `allow_implicit_invocation: false`: Codex does not read the flag, and that file keeps the skill out of
the context of its model. `bin/pstack-port --check` (run by the tests of this plugin) fails when
`skills/` drifts from a fresh port.

To take a newer pstack: replace `vendor/pstack/` with the new upstream path, update `UPSTREAM`,
run `bin/pstack-port`, read `git diff skills/`, and fix any overlay the upstream change touched.

Not ported: `make-bot-ui` (it drives Cursor Automations webhooks) and the `automations/benny`
skills (Cursor Automations triage and reproduce bots). They stay in `vendor/` for reference.

Left out of a ported skill: `scripts/watch-pr` of `/raspy`, her pull request watcher. Only
her Babysit and Shipping playbooks call it, and they are stubs here. `LEFT_OUT` in
`bin/pstack-port` is the list; the port does not copy a path in it, and the code stays in `vendor/`.
The overlay `scripts/package.json` is her file without the two scripts that name the watcher.

## A task that a different skill set names

`docs/skill-map.tsv` has one row for each skill of two upstream skill sets: pstack at its newest
commit, and the skills of Matt Pocock. The row gives the home of that skill in raspy: a skill, a
playbook of `/raspy`, a command or a document. When a request names one of those skills, or a task
that one of them does, read the row and use its home. Do not install the upstream skill.

| Status | Meaning |
| --- | --- |
| `ported` | A port of the pstack skill is installed under the same name. |
| `covered` | The home does the same work. |
| `partly` | The home does part of the work. The note gives the gap. Tell the owner about the gap when it matters for the task. |
| `new` | A skill that is written for this platform does the work: `grill` of the plugin `spec`. |
| `waits` | The skill is in a newer pstack than the vendor copy. It arrives with the next port. The home, if there is one, does part of the work until then. |
| `not-taken` | The platform does not take the skill. The note gives the reason. |

The skill `calc` of the plugin `calc` gives each number that an answer states. The principle skills
that ask for a measured number (`principle-prove-it-works`) use it for the arithmetic.

## Reaching a skill her text names

Her skills set `disable-model-invocation: true`: a person starts one with `/<name>` (in Codex `$<name>`, in Pi
`/skill:<name>`), and `/raspy` reaches the rest by reading them. Two ports have no flag, so the model
starts each one when it fits: `unslop` and `typescript-best-practices`, whose overlays remove the flag.
The overlay of `setup-pstack` adds the flag. "The **how** skill" means read
`skills/how/SKILL.md` in full, next to the skill you are in (installed:
`~/.agents/skills/how/SKILL.md`, or `/opt/raspy/current/plugins/method/skills/how/SKILL.md`).
Pi roles have skill discovery off; they read the same files by path.

## Cursor names and what they are here

| Her text says | On this platform |
| --- | --- |
| A `Task` subagent, `Task` tool | Claude Code's `Agent` tool (`run_in_background: true`, `subagent_type: general-purpose`). Codex: its own subagents, or `codex exec` started in the background. |
| `subagent_type: "Comment Sicko"` (the `no-comments` skill) | `general-purpose`, with the brief's first line: read `vendor/pstack/agents/comment-sicko.md` (installed: `/opt/raspy/current/plugins/method/vendor/pstack/agents/comment-sicko.md`) in full and act as that agent. |
| `subagent_type: "raspy-agent"` | `general-purpose`, with the brief's first line: read `skills/raspy/SKILL.md` in full, including its Principles index. |
| A model slug in `model:` | A tier slug (`judgment-max`, `judgment.2-max`, `implementation-xhigh`): the port rewrote her model names into tiers. Resolve the role's line with `bin/pstack-model resolve '<role>'` (`--all` for a panel, one subagent per line printed; `--runtime claude` inside Claude Code's `Agent`). It prints `<model>\t<effort>`. `Agent` accepts only the family name (`opus`, `sonnet`, `haiku`, `fable`), so pass that part of the model name as `Agent`'s `model`. When two lines of a panel give the same family, run it once and say that the panel had fewer families; `--runtime pi` gives Pi's `openrouter/<maker>/<model>` (OpenRouter families come first in every tier) and `--runtime openrouter` only those, for a Pi seat of a team; the effort applies only where a process is started (`claude --effort`). A `codex:<model>` result runs as `codex exec --model <model>`, and `inherit` means omit `model`. |
| `environment: "cloud"`, cloud VM, `cloud_base_branch` | There is no cloud. A worker runs on this machine in its own git worktree: `Agent` with `isolation: "worktree"`, a loop worker, or an OpenRig worker seat (`ol-workspace add-worker`). A base branch means the worktree is cut from that local branch. |
| `~/.cursor/rules/pstack-models.mdc` | `/etc/raspy/pstack-models.md` (where a machine layer installs it, `/setup-pstack` edits the source file of that layer), overridden line by line by `~/.config/raspy/pstack-models.md`. Missing file or line: the default `bin/pstack-model defaults` prints, which matches her skill defaults tier for tier. |
| `.cursor/skills/` (project), `~/.cursor/skills/` (user) | `.claude/skills/` and `.agents/skills/` in the repository; `~/.claude/skills/` and `~/.agents/skills/` for the user. A skill for every repository belongs in a plugin of raspy or in the skills of the machine layer. |
| Cursor's built-in `create-skill` | The Authoring playbook with the `skill-creator` skill where the client has it. Validate with the rules of `tests/test_skill_frontmatter.py` of the plugin `rules`: strict YAML, `name` equal to the folder, a whole description. |
| `AskQuestion` | `AskUserQuestion` in Claude Code. Elsewhere, a question with numbered options. |
| `agent-transcripts/` for the active workspace | Claude Code: `~/.claude/projects/<workspace path with / as ->/*.jsonl`. Codex: `~/.codex/sessions/<yyyy>/<mm>/<dd>/*.jsonl`, filtered by `cwd`. Her rule stands: only the active workspace's records. |
| Cursor's `/loop`, wake chain, heartbeat | Claude Code's `/loop` and a background `Monitor` or shell watcher. The development loop's `raspy-loop tick` is the owner's to schedule, never an agent's. |
| `cursor-team-kit` `/deslop` | The `simplify` skill on the diff. |
| `control-ui` | The built-in browser pane or Claude in Chrome, or the `run` skill. |
| `control-cli` | The real terminal, or the `run` skill. |
| Cursor's built-in babysit skill | Not present. Her Babysit playbook is the only one. |
| Bugbot, agentic security review | GitHub review comments when a repository has them; `/code-review` and `/security-review` otherwise. Same skeptical triage. |
| MCPs "the Cursor environment" exposes | The session's MCP servers; `ToolSearch` lists deferred ones. |
| The Cursor dashboard (cloud agent status) | `rig ps` and `rig_rig_nodes` for seats; `raspy-loop status` for loop workers. |
| `origin pr` (Origin forge) | Not installed. `gh` is the forge. |
| `gt` (Graphite) | Not installed. Her Opening a PR playbook already says never require it. `orch frontier set` needs it; until a gh-based frontier exists, compute the frontier from `gh pr list` and `git`. |
| `bun scripts/...` (orch) | Run with `~/.bun/bin/bun` from `skills/raspy/scripts` after `bun install`. `watch-pr` is not ported (see "Where it lives"). |

## Playbooks that the platform hides

Some `/raspy` playbooks conflict with the source control tiers (`docs/source-control.md` of the plugin `rules`). They squash-merge, rebase, open ready pull requests, or need `gt` or `origin`. The overlay folder `overlays/poteto-mode/playbooks/` replaces them. The port copies the overlay over the vendored file, so `bin/pstack-port --check` stays green.

| Playbook | Overlay |
| --- | --- |
| Shipping, Babysit, Autopilot-full, Autopilot-stack | A stub. It says the playbook is not available and points to `raspy-loop`. |
| Opening a PR | A tier-aware version. It makes no ready PR, no rebase and no stack. |
| Refactoring | The same text, but "commit in small ordered steps" replaces "rebase". |
| Multi-phase plan | The same text, but the forge, ready-PR and rebase lines follow the tier. |

To hide another playbook, add a file with the same name to the overlay folder and run `bin/pstack-port`. Never edit `vendor/pstack/`.

## Repositories without a forge

`repos.conf` marks each repository `local`, `owner` or `bot`. A `local` repository has no pull
requests. Every step that opens, edits or watches a pull request becomes: the branch is ready,
its briefing-style body (her Opening a PR sections) is in the worker's `.worker-pr.md`, and the
owner lands the goal with `raspy-loop land`. Tasks are `docs/tasks/`
files (see the `intake` and `loop` skills); a task number is the issue number her text cites.

## What the guard hook leaves to the owner

`hooks/pre-tool-use-guard.sh` of the plugin `rules` refuses these for every agent in every repository. Her playbooks
run them; here the agent stops at the step and hands it to the owner, with the exact command.

| Her step | Refused | What happens here |
| --- | --- | --- |
| Opening a PR: rebase into small ordered commits; amend a just-made commit | `git rebase`, `git commit --amend`, `git reset --hard` | Commit in the intended order as you go. A fix to an earlier commit is a new commit. |
| Stacks: a child rebases onto its parent's tip; Shipping rebases the bottom PR onto trunk | `git rebase`, force push | Merge the parent into the child (`git merge <parent>`), or ask the owner to restack. |
| Shipping, Autopilot-full: merge the verified bottom PR | `gh pr merge`, merges into `develop` or `main` | Stop at merge-ready with the per-PR verdict. The owner merges. |
| Babysit: mark ready | `gh pr ready` | Opening ready (`gh pr create` without `--draft`) is allowed and is her default. |
| Pushing | Push to `develop` or `main`, force push, a bare `git push` | Push only the named `type/slug` branch. |
| Deploys, restarts | docker, systemctl, ssh mutations | The owner, every time. |

In a professional repository (tier 3 or 4) nothing that reaches GitHub names a tool or
model, and the platform's publication rules decide whether an agent pushes at all.

## Seats and the development loop

In her Orchestrate playbook one coordinator owns the program and writes briefs; workers own units;
a verifier on a different model family checks each unit. On OpenRig that is: the `control.lead`
seat runs `/raspy` and follows Orchestrate; each `workers.*` seat reads the playbook file that its
brief names (Feature, Bug fix, Refactoring); the `review.overseer` seat runs
`/interrogate` on a finished unit. Every brief carries her fields: GOAL, SCOPE, CONTEXT,
ACCEPTANCE, VERIFY, TIMEBOX, FORBIDDEN, REPORT, STANDING. The seat definitions of a machine layer install no skill; a seat sees the skills of its home.

### Branches, not days

A branch is the only unit of work. A goal gets one ordinary `type/slug` branch cut from the base,
the goal branch (`raspy-loop start <repo> feat/snake-game`). Each task gets a detached slot at the
tip of the goal branch; a slot has no branch. `raspy-loop fold` adds one squash commit for a
finished task to the goal branch and releases the worker's seat. The goal lands once, as the tier
says (`raspy-loop land`). That is her stack with one level, landed without a rebase, which the guard
hook refuses. The loop is a way to repeat this until the goal is done, not a daily clock.

## Which skill takes which work

pstack has no specification step and no team ledger. The platform's own skills do that work, so
route by the kind of work before a pstack playbook starts:

| Work | Skill |
| --- | --- |
| A goal, meeting notes, a transcript or a specification change | `intake`, checked with `spec-lint` (`distill` first for a raw record) |
| Many ready tasks on one goal | `loop` (`raspy-loop go`, `fold`, `land`) |
| One engineering change that needs rigor: a feature, a refactoring, a bug, a review | `/raspy` and its playbooks |
| A new repository | `new-repo`, then `intake` |
| Folding a task, landing a goal, a push or a merge | `raspy-loop` and the owner; the Shipping, Babysit and Autopilot playbooks are stubs that say so |

A loop worker gets its task from `.worker-brief.md`. A worker runs with no person, so it cannot start
a skill that only a person starts. The brief names the file to read instead: the playbook of `/raspy`
that the labels of the task choose (`raspy-loop method <labels>` prints the lines). The brief and the
rules of the repository win where a playbook differs.
