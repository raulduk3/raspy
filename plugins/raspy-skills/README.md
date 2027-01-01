# raspy-skills

33 skills for work with a coding agent. Each skill is a text, and the skill `raspy` has 16 playbooks. The model starts a skill when the request fits its description; a person can also start it by name.

The skills are adapted from pstack by Lauren Tan and from the skills of Matt Pocock (both MIT). See [NOTICE](NOTICE).

The plugin works alone. A skill that can use a part of a different plugin (`raspy-calc` of `calc`) says what to do without it. No skill requires one client, one provider or one model. A skill that starts subagents gives the call of a client only as an example, and says what to do with no subagent tool or with one model.

## The skills

Each line is the first sentence of the description of the skill.

| Skill | Use |
| --- | --- |
| `raspy` | The engineering mode. |
| `intake` | Turn a goal, notes, a transcript, an email or the conversation into one goal and a set of small issues on the tracker of the repository. |
| `implement` | Implement the issues of one goal: one subagent for each issue in its own worktree, one goal branch, and one review at the end. |
| `new-repo` | Start a new project from zero: create a repository from the templates with `new-repo`, local by default or with GitHub on request, then hand the goal to `intake`. |
| `architect` | Sketch types, signatures and module structure before code, then fill in the code against the sketch. |
| `arena` | Start N parallel candidates on the same task, select one as the base, and graft the strongest parts of the others into it. |
| `automate-me` | Write or update one personal `<handle>-mode` skill from the owner's work habits, with evidence from the session records and direct questions. |
| `benchmark-checklist` | Examine a performance measurement before you report it or act on it: the limiter, the tuning, the limits, the errors, the repeats, the relevance, and if the work occurred. |
| `blast-radius` | Find what a change can break outside its diff and prove by a run of real code the one fact that makes it safe. |
| `bro` | Restate the last message in plain words, with no jargon. |
| `correct` | Find the mistakes that agents repeat in this repository and make each one impossible: architecture first, then types, then a lint, then a test, and text last. |
| `figure-it-out` | Design a playbook that a reviewer can audit when no playbook of /raspy fits, then run it as a loop of experiments with a decision log. |
| `formal-verification-skill` | Make, or bring back in line with the code, a skill of the project that formally verifies the code where a bug costs the most and tests reach the least: a race, an invariant, a state machine, a parser. |
| `how` | Explain how a subsystem works: architecture, runtime flow, where things live, and which layer or package owns a piece of code. |
| `interrogate` | Start independent reviewers that challenge a diff or a branch, then give one verdict. |
| `ketchup` | Tell the owner what changed in this conversation since their last message, in plain words and small pictures, and list each item that waits for them with what they need to decide it. |
| `no-comments` | Start a subagent that deletes comments and flags workaround code, then fix the accepted findings and offer to encode each constraint comment. |
| `no-prose` | Examine the text that agents read, replace each rule that a check can enforce with code, types, lints or tests, and remove the remaining text that a blind trial does not justify. |
| `perfect-docs` | The target for the documentation of a project: quick starts, Learn, Guides and Reference, one home for each fact, and checks against the code. |
| `principles` | The engineering principles of raspy, one section for each principle. |
| `recall` | Rebuild your recent work context from session records, live state and the shared record, then give a short brief of the current state. |
| `reflect` | Start three review subagents on the record of the active session, collect durable lessons and route each to an edit of an existing skill. |
| `reframe` | Teach the owner the expert words for what they build, take words from fields that solved the same problem, then write their description again with those words. |
| `sharpen` | Make a task deeper, not larger, then write its prompt again. |
| `show-me-your-work` | Keep a decision log for long work or work with no person present: one TSV row for each decision with reason, evidence and result. |
| `swarm` | Start N parallel workers, wait for all of them, and return one report. |
| `tdd` | Fix a bug test-first: write a regression test that fails, then make it pass. |
| `teach` | Explain a body of work so that a person understands it: read the code, find the reasons, then give one plain account. |
| `technical-writing` | A standard for technical text in four layers: Diátaxis mode, Google developer style, STE instruction rules and Global English syntax. |
| `typescript-best-practices` | Rules for types, casts, narrowing, boundary validation and tests in TypeScript. |
| `unslop` | Find and remove AI patterns in prose. |
| `verification-skill` | Create or maintain a verification skill of a repository, which starts the real app, drives each feature as a user does and records evidence. |
| `why` | Find why code has its shape: design rationale, tradeoffs, regressions, postmortems, the origin of a threshold. |

## Groups

- Entry: `raspy` (the steps of a goal and the playbooks), `intake` (a goal and its issues), `implement` (builds the issues), `new-repo` (a new repository).
- Understand: `how`, `why`, `teach`, `bro`, `ketchup`, `recall`.
- Shape the request: `sharpen`, `reframe`.
- Design: `architect`, `principles`, `figure-it-out`, `typescript-best-practices`.
- Parallel work: `swarm`, `arena`, `interrogate`.
- Prove: `tdd`, `blast-radius`, `benchmark-checklist`, `verification-skill`, `formal-verification-skill`, `show-me-your-work`.
- Write: `unslop`, `technical-writing`, `perfect-docs`, `no-comments`.
- Learn: `reflect`, `correct`, `no-prose`, `automate-me`.

## The other parts

| Part | What it does |
| --- | --- |
| `bin/new-repo` | Makes a repository from `templates/`: instruction files, a check script, a version script and GitHub files. `AGENTS.md` of the new repository states the source control tier and the issue tracker. The option `--register` is for a machine that has a registry of its repositories (`~/.config/raspy/repos.conf`). |
| `templates/` | The files of a new repository. |
| `github/rulesets/` | Branch rules for GitHub, for each tier: `main-tier1`, `main-tier2`, and `main` with `develop` at tier 3. |
| `runbooks/new-repo.md` | The command, the settings of GitHub that are done by hand, and the first change. |

The plugin has no program for workers and no land command. The issues are on the tracker of the repository: GitHub issues, or files in `docs/tasks/`.

## The form of a skill

- One folder `skills/<name>/` with a `SKILL.md`, and where it has them `references/` and `scripts/`.
- The front matter has `name` (the folder name) and `description` (one line in double quotes). The description says what the skill does, then when to use it, in a sentence that starts with "Use".
- The body names a different skill as "the skill `name`", a playbook as "the playbook `name` of the skill `raspy`" and a principle as "the principle **Name**". The tests check that each name exists.

## Tests

```
python3 -m unittest discover -s tests -p 'test_*.py'
```
