### Orchestrate

**You own the program, never the code. Write briefs, read results, decide.** Use this when the work is too large for one agent in one session. If it is not, use the playbook `autonomous-run`.

A completion is a queue event: complete the current step, then read it. The brief is the product: a worker cannot ask you a question.

| Role | Work | OpenRig seat |
| --- | --- | --- |
| Coordinator | Owns the goal and writes briefs. Never edits code. | `control.lead` |
| Worker | Owns one unit in one slot. Reads the playbook that its brief names. | `workers.*` |
| Verifier | Checks a completed unit on a second model family. | `review.overseer`, with the skill `interrogate` |

#### State

A unit is one task file in `docs/tasks/` (the skill `intake`). The goal branch holds the folded units. Keep the standing orders in one file, one numbered constraint on each line. Before you repeat an instruction, add its line. Record decisions and gates in a trail (the skill `show-me-your-work`). Report numbers from `raspy-implement status` and the task files, not from memory.

#### The brief

```
GOAL        one sentence; the outcome
SCOPE       paths the unit can write; paths it cannot
CONTEXT     files and tasks to read; upstream reports in full
ACCEPTANCE  criteria that a check can decide
VERIFY      exact commands; known gotchas
TIMEBOX     at the limit, return partial findings and stop
FORBIDDEN   no rebase, no amend, no force push, no fix outside scope
REPORT      status, head SHA, verdict, commands run, deviations, follow-ups
STANDING    the standing orders, verbatim
```

Dispatch no unit with an empty field. Never extend an old brief. Write a new one.

#### Steps

1. **Frame.** State a done predicate that you can count, the units and the time budget.
2. **Start.** On the word of the owner, run `raspy-implement start <owner/repo> <type/slug>`. Run `raspy-calc tasks <checkout> --slots <N>` to see the rounds of ready tasks.
3. **Pilot.** Move one unit through brief, worker, verification and fold. Correct the brief form before you dispatch more.
4. **Dispatch.** Run `raspy-implement go`, and again when slots are free. Put each upstream report into the briefs that depend on it. Stop dispatch at 70 % of the budget.
5. **Verify.** A unit is not done before verification. For one cheap command, the worker runs it and you check the output. A costly, judgment or high-risk unit goes to the verifier. A green check is input, not a verdict. A type check does not verify behavior. A new head voids the verdict. A failed verdict gets a fix unit.
6. **Fold.** Run `raspy-implement fold <owner/repo> <N>` for each verified unit when it completes.
7. **Close.** Give each unit a final state: folded, or abandoned with the reason. Confirm the predicate on the real artifact. Give the owner the folded tasks, `git diff <base>...<goal branch>` and `raspy-implement land <owner/repo>`.

#### Failure

- Probe with read-only commands: `raspy-implement status`, `rig ps`, `git log`. Do not resume an agent to examine it.
- A blocked worker writes `.worker-blocked.md` and stops. Never fold it. Read the file. Then write a new task (a `spec` task if the specification is wrong) or open a gate.
- Do not silently do the work of a missing worker. Record the unit as dispatched again or absorbed.
- Retry a unit two times at most, with a smaller scope or a different model. Then abandon it.
- If each new dispatch gives bad output, write a stop line in the standing orders and correct the cause.

#### Gates

These wait for the owner: an irreversible action, a product or preference decision, a standing order that conflicts with facts, a dead end after a new plan, the landing. Record the question, the options and the default. Continue with other work. Decide all else and record it. Change no scope silently. Correct only a discovery that blocks the goal. Make a follow-up task for each other discovery.

**Reply:** the predicate and the count against it, the folded units, the verdicts, the abandoned units with reasons, the open gates, the trail path.
