---
name: figure-it-out
description: "Designs a playbook that a reviewer can audit when no playbook of /raspy fits, then runs it as a loop of experiments with a decision log. Use for a large migration or a change with many parts."
disable-model-invocation: true
---

# Figure it out

No playbook fits the task. Design the workflow before you write code.

Open a todo list. First item: read the skill `principles`. Add the phases below as items.

## Phase A: Frame

Examine the code first. Do not start the run until you can state:

- Done, as a predicate that can fail (the principle **Prove It Works**).
- The scope in numbers: units, effort, blockers found.
- The rigor level, set high. Rigor means gates and artifacts. An irreversible decision or a large blast radius gets more. A reversible step with low risk gets less.

Before a run of many hours, show the frame and the tradeoffs to the owner once. Reversible work continues (the principle **Never Block on the Human**).

## Phase B: Design the workflow

1. Divide the work into atomic units that can each land alone.
2. Put the largest unknown first, and scaffold and verification before features (the principle **Foundational Thinking**).
3. Build the verification harness before the work. Record the baseline before the change, so that the check compares old value with new value.
4. For an irreversible design decision, use the skill `architect`. Do not use it for mechanical work or a decided design (the principle **Laziness Protocol**).
5. Run units in parallel only across seams, with few workers, each in its own git worktree (the principle **Separate Before Serializing Shared State**).
6. Write the phase list. The owner reviews it.
7. Add its steps to the todo list, after Phase C and before Phase D.

## Phase C: Run the loop

Each step of the design is an experiment:

1. State the hypothesis.
2. Make the smallest change.
3. Measure the real artifact against the predicate.
4. Keep the change if it helped. Revert it if it did not.
5. Verify the unit before you start the next (the principle **Sequence Verifiable Units**).

- Inspect the artifact. Never trust the report of a worker.
- If a check passes too easily, examine the observation method first.
- Give delegated work a judge. If a worker cheats the gate, reset its work and make the contract stricter.
- If the gate is wrong, correct the gate in its own change. Do not bypass it.
- A verdict is VERIFIED, NOT VERIFIED or INCONCLUSIVE. INCONCLUSIVE is not a pass. Report each negative result.

## Phase D: Keep the audit trail

Log the run with the skill `show-me-your-work`: one row when each step lands. Commit the log for the reviewer.

## Phase E: Verify and return

1. Check the whole result against the predicate of Phase A on the real product, not only the harness.
2. Encode each repeated correction as a gate, a lint rule, a check or a script (the principle **Encode Lessons in Structure**).

Reply with: the designed playbook, the rigor level and its reason, the log path, what you verified against the predicate, and what stays open.
