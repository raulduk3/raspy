### Multi-phase or multi-PR plan

**You own the plan, not the code. A worker runs the plan box by box. The owner audits it from the evidence.** Do not implement.

In this form, a PR is one task of `docs/tasks/` that folds into the goal branch as one commit. In the plan file, "the operator" is the owner. The check script requires both words.

1. If the change is one or two files with an obvious approach, write no plan. Say so and stop.
2. Answer each open question with the playbook `prototype` first. Keep the branch, the SHA and the screenshots for Appendix A. Ask the owner only about a product or preference decision, with options (the principle **Never Block on the Human**).
3. Explore in subagents (the principle **Guard the Context Window**). Each brief starts: read `skills/raspy/SKILL.md` in full. Give each an explicit model tier. Each returns pointers, conventions, test commands and entry points, not file contents.
4. Copy the skeleton below and fill each placeholder. Unless the owner names a path, write the file in the work folder of the session. Keep each heading and block in sequence. One section is one PR: one change with its own evidence (the principle **Sequence Verifiable Units**).
5. Write with the skill `technical-writing`, then the skill `unslop`. Each heading states the task or the finding. Use no long dash, no curly quote and no colon in the middle of a sentence.
6. Run `node scripts/check-plan.mjs <plan.md>` from the folder of the skill `raspy`. Correct each line that it prints (the principle **Encode Lessons in Structure**).
7. Give the plan path and the script output to the owner, then stop. The work starts on the explicit go of the owner, with the playbook `orchestrate`. The skill `implement` and the owner fold and land.

Rules for the blocks of each PR section (the principle **Prove It Works**):

- Each verification block starts with the rule sentence of the skeleton, verbatim.
- The live block is mandatory. Its ten lanes drive the real surface as the skill `swarm` says, on the model of `raspy-model resolve 'swarm workers'` (default `implementation-xhigh`).
- If the base does not have the feature, do not invent a base result and claim no ratio between unlike scenarios.
- A PR that changes an interaction is review-gated. A PR that changes none writes `**Review gate.** None. <PR id> is not review-gated.` and no boxes.
- Select the control skill by surface. Browser, Electron and web UI: the browser tools of the client or the skill `run`. CLI and TUI: the real terminal or the skill `run`. Native mobile: the simulator skill of the repository. A PR on two surfaces gets lanes on both. A surface with no control skill is a risk in Appendix C, and its live block still says how each lane drives it.

````markdown
# <Program> plan

<Less than ten lines. What changes, for whom, the rule that the program enforces, and the PR ids in sequence.>

## How to read this

One box is one unit of work. Each box names the evidence that checks it. A nested box is a sub-step of the box above it. Check a box only when its evidence exists, a file, a log line, a screenshot, a test run, or a SHA. A PR is one task of `docs/tasks/` that folds into the goal branch as one commit.

The program runs `skills/raspy/playbooks/orchestrate.md` with the skill `implement`. The owner is the operator and lands the goal branch. <Which PR ids wait for the review of the operator.>

Tests alone are not sufficient verification. A PR is verified only when its unit, live, and perf boxes are all checked.

## Program checklist

### Arm the program

- [ ] Give this plan to the operator, then stop. Start only on the explicit go of the operator.
- [ ] On the go, arm a `/goal` in the client with this exact text. "<The plan path, the PR ids in sequence, the verification rule, who lands, and the done condition.>"
- [ ] Read these at program start. Read them again at each tick.
  - [ ] `skills/raspy/playbooks/orchestrate.md`
  - [ ] `skills/swarm/SKILL.md`
  - [ ] `skills/raspy/playbooks/opening-a-pr.md`
  - [ ] `git show origin/main:<path>` for each repository document that the program uses
  - [ ] <Each other skill that the program uses.>
- [ ] Arm the 30-minute audit tick with Claude Code `/loop` or a background watcher.
- [ ] Use this tick prompt, verbatim. "Read the execution playbook and the armed /goal again. Audit the operation against both and correct drift now. Probe each active lane and judge progress only by side effects. Stop a stuck lane and dispatch its replacement. Send a short status message to the operator only for a tracked change that no earlier status message reported (a unit ready, a round started or closed, a verdict, a fold, a stuck agent and the action taken, a blocker added or cleared, a decision for the operator). Name each such change and nothing else. With no such change, end the turn with no reply text. Log the row of this tick in the decision trail, with the items reported or none."
- [ ] On a hold or stand-down from the operator, send each worker a zero-writes order immediately.

### Spawn owners

- [ ] Give each PR one worker with the full sequence of the execution playbook.
- [ ] Obey this dependency graph. Start dependent work only after its parent folds into the goal branch.
  - [ ] <PR id> and <PR id> are independent and first.
  - [ ] <PR id> after <PR id>.
- [ ] Hold the file boundaries. <PR id or class> touches only `<glob>`.
- [ ] Hold the review gate. <PR ids> change an interaction. They wait for the review of the operator in chat with screenshots and a video.

### PR mechanics, for every PR

- [ ] Find the tier with `raspy-implement tier <path>`. Use `gh` only when the tier requires it.
- [ ] Open no ready pull request and make no stack. At tier 3 the goal gets one draft pull request. In each other case the worker writes `.worker-pr.md`.
- [ ] Run the lint and the typecheck of the repository one time before the report. Keep the hooks on.
- [ ] Run the skill `simplify` on the diff before each commit and the skill `no-comments` before review.
- [ ] Triage each review comment (forge, `/code-review`, `/security-review`). Fix it, dismiss it with a reason, or ask.
- [ ] Never rebase. Merge the base into the goal branch only when the operator asks.

### Verdict and merge, for every PR

- [ ] At the code-ready head SHA, and at each later commit that changes the patch, run the swarm as `skills/swarm/SKILL.md` says. One gates lane. The ten live lanes of the **Verify, live** block. The perf lane of the **Verify, perf** block. Two or more audit lanes, each with its own focus, that read the diff and the receipts and distrust the description. The coordinator audits the receipts before the verdict.
- [ ] Clean only when each lane is `PASS`. Findings go back to the worker, also a defect that a lane filed as a note. A new head gets a new swarm and a new verdict, unless `git patch-id --stable` of the base-to-head diff did not change.
- [ ] Fold only a PR with a clean verdict at its exact head, with `raspy-implement fold <owner/repo> <N>`. The operator lands the goal with `raspy-implement land <owner/repo>`.

### Boot recipe, for every live lane

- [ ] Check out `<head SHA>` detached in the own git worktree of the lane.
- [ ] <Start the backend and the surface. Wait for ready.>
- [ ] <Give input only through the commands of the control skill. Name the read-only diagnostics.>
- [ ] Save each screenshot to `<scratch folder>/swarm-<pr-id>/worker-<n>/<slug>.png` and return the paths with the report.

## <Task as a verb phrase> (<PR id>)

**Depends on.** <PR id, or None.>

**Files.**

- [ ] Edit `<path>`.
- [ ] Create `<path>`.
- [ ] Delete `<path>`.

**Build.**

- [ ] <One change. Name the symbol and the file.>

**You see.**

- [ ] <One result that you can observe, with the exact log line or screen state.>

**Verify, unit.** Tests alone are not sufficient verification. A PR is verified only when its unit, live, and perf boxes are all checked.

- [ ] <Test file and the case that it gets.> Run `<command>`.

**Verify, live.** Tests alone are not sufficient verification. A PR is verified only when its unit, live, and perf boxes are all checked. Ten lanes on `<swarm workers model>` at the PR head, per the boot recipe.

- [ ] Lane 1. Regression lane against the base. Run <the same important scenario> at base and head. If the base does not have the feature, record that and gate <the behavior that the diff adds and the end state that the user waits for>. Save `<slug>.png`. Pass when <predicate>.
- [ ] Lane 2. <Scenario.> Save `<slug>.png`. Pass when <predicate>.
<Lanes 3 to 10, each a box in the form of lane 2.>

**Verify, perf.** Tests alone are not sufficient verification. A PR is verified only when its unit, live, and perf boxes are all checked.

- [ ] Metric. <What you measure at base and head. If the base does not have the feature, name also the work that the diff adds and the end state that the user waits for.>
- [ ] Probe. <The command or procedure, run at base and head, interleaved. Both sides must give the metric.>
- [ ] Baseline. Record the base <value> first.
- [ ] Rule. <Head against base, with the number that fails. If the scenarios differ, give absolute budgets for the added work and the end state, not a ratio.>

**Review gate.** The operator reviews before the fold.

- [ ] Copy the screenshots of lane <n> to `<media path>/<pr-id>-review-<slug>.png`.
- [ ] Record a video of the change, 30 to 60 seconds, in a lane worktree. Save it as `<media path>/<pr-id>-review.mp4`.
- [ ] Show the screenshots and the video in chat. Stop at ready to fold. Wait for the word of the operator.

**Merge.**

- [ ] Clean verdict of the coordinator at the exact head SHA.
- [ ] Triage of the review comments done.
- [ ] Patch-id unchanged after the verdict. No rebase.
- [ ] The task folds into the goal branch. The operator lands the goal.

## Close the program

- [ ] Each box above is checked with its evidence.
- [ ] Reply to the operator with the report that the execution playbook names.

## Appendix A. Prototype evidence

<Each open question that a prototype answered, with the branch, the SHA and the artifact links. Each question that stays unproven.>

## Appendix B. Alternatives rejected

<Each approach that you weighed and why it lost.>

## Appendix C. Risks

<Each risk, the PR that holds it and what the worker watches.>

## Appendix D. Links and reading list

<Documents to read before an edit. Which PRs get the skill `how` and the skill `interrogate`. The trail of the skill `show-me-your-work`.>
````

**Reply:** the plan path, the PR ids with their dependencies and the review-gated set, what the prototypes proved and what stays unproven, and the output of the check script.
