### Hillclimb

**You own the metric and the integrity of the experiment. Supervise and review. Delegate the attempts.** Use this for sustained improvement of one measurable thing against a target. One fix goes to the playbook `bug-fix` or the playbook `perf-issue`.

Core rule: one change, one measurement, keep or revert. Never claim a win from a code read (the principle **Prove It Works**).

1. Ground the workload and the architecture. Use the skill `how` on the target. Name the workload dimensions that can move the result (data size, history, state, concurrency). Select a case that reproduces the complaint; if none does, fix the repro first. Then fix one metric, the better direction and a stop predicate. The predicate pairs a target with a minimum of attempts ("at least 50% better than baseline and at least 10 iterations"). Use the numbers of the owner, or agree them.
2. Build the harness, prove that it is sensitive, then freeze it (the principle **Build the Lever**). Examine it with the skill `benchmark-checklist` before the freeze. Run contrasting realistic workloads: the target case shows the symptom and easier cases separate. If not, change the workload or the metric. One repeatable command prints the metric as the median of N runs. Before any change, record the baseline and a green run of the regression gate (the tests that must continue to pass).
3. Open `decision.tsv` with the skill `show-me-your-work`. One row for each attempt: id, hypothesis, change, before, after, delta, tests, verdict (kept or reverted), note. Read it before each attempt. Keep it out of the tree (gitignored).
4. Each hypothesis names a specific mechanism from the architecture of step 1 ("defer X off the boot path because it blocks first paint").
5. Loop, one hypothesis in each iteration:
   - Give the change to a subagent with a tight scope (model: `pstack-model resolve 'hillclimb'`, default `implementation-xhigh`). Review the diff; do not type it (the principle **Guard the Context Window**). Give independent hypotheses to parallel subagents, each in its own worktree.
   - Measure before and after with the frozen harness. Run the regression gate.
   - Accept only when the metric moves more than the noise and the gate stays green. Otherwise revert the full change.
   - Make one commit for each accepted fix. Stage only the files that you changed (`git add <files>`, never `-A`). Write the row for kept and for reverted.
   - For a run with no person present, use only the wake mechanism of the playbook `autonomous-run`, not its stop rule.
6. Continue after the first plateau. After many rejects in sequence, change the category, combine near-misses, read the source again or try a more radical idea. Revert a win that breaks behavior. Keep a simplification that holds the number (the principle **Laziness Protocol**).
7. Stop when the predicate is met, or when the ideas that remain are not worth their cost. Do not relax the predicate. Do not stop while cheap hypotheses remain. If you are stuck, say so.
8. Run the playbook `opening-a-pr`. The accepted commits stay in their sequence.

**Reply:** the metric and target, baseline to final with the percent delta, iterations run (kept and reverted), each accepted fix on one line, the path of `decision.tsv`, and the best next idea.
