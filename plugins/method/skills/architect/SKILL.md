---
name: architect
description: "Sketches types, signatures and module structure before code, then fills in the code against the sketch. Use for /architect, 'architect this', 'design this', or work where code written first can fix the wrong shape."
disable-model-invocation: true
---

# Architect

Design before you implement. Sketch types, signatures and module boundaries with `not implemented` bodies and pseudocode. Synthesize the sketches of several models, then write the code against the result. If the code proves the sketch wrong, discard it and design again.

Make a task list with one entry for each phase: Ground, Sketch, Agree, Implement, Scrap.

## Phase A: Ground the problem

1. Run the skill `how` on each system that the new code touches. A file name is not grounding.
2. If the design changes ownership or layers, also run the skill `why` on the shape that exists. Its rationale is a constraint.

Skip Phase A only when no system exists around the new code.

## Phase B: Sketch

1. Run the skill `arena` with the design task and the Phase A grounding. Give each runner [references/runner-prompt.md](references/runner-prompt.md).
2. Use the role `architect runners` in place of `arena runners`: default `judgment-max`, `judgment.2-max`, `implementation-xhigh`.
3. Each candidate makes a design package in the form of [references/rationale-template.md](references/rationale-template.md).
4. Get at least two candidates with different whole shapes, also when the first looks sufficient (the principle **Exhaust the Design Space**). A point correction inside one shape does not count.
5. Reject or revise each candidate that shows a flag from [references/design-red-flags.md](references/design-red-flags.md).
6. Prefer the design that hides more complexity behind a smaller public surface.
7. Write the decision of the arena in the section "Synthesis decision" of the rationale.

## Phase C: Agree (only on request)

- Default: go to Phase D. Do not stop for the owner.
- Stop only when the owner asks ("/architect with checkpoint", "show me before you implement"). Then show the design and wait for approval.
- The synthesis can be its own commit (scaffold first, the principle **Foundational Thinking**). Planned breakage with a known scope is permitted during Phase D (the principle **Outcome-Oriented Execution**).
- For adversarial pressure on the design, run the skill `interrogate` on the sketch.
- If the owner rejects the shape at any time, ground again and run Phase B again before you write more code.

## Phase D: Implement against the sketch

Replace each `not implemented` body and each pseudocode block with code. The sketch is the contract.

Report each deviation; do not absorb it silently. For each, ask which is true: the sketch was wrong, a requirement was missed, or the implementation does too much.

## Phase E: Scrap when the architecture is wrong

If the implementation continues to make friction that the sketch cannot absorb, discard the sketch (the principles **Redesign From First Principles** and **Fix Root Causes**). The signal is a pattern, not one instance:

- The same shape of workaround in unrelated code.
- Unrelated edge cases that all need special branches.
- Types that need `any`, casts, or optional fields that are always set.
- A lock becomes necessary where the sketch said the state was not shared.
- Callers must know the internal rules of the abstraction.
- Two or more independent Phase D deviations of the same shape.

A small number of edge cases does not condemn a design. Complexity in the data is not complexity in the design.

When you scrap:

1. Run the skill `how` on what you built.
2. Design again as if the new constraints were known on day one.
3. Make the new sketch smaller than the old one before it grows (the principle **Subtract Before You Add**).
4. Go back to Phase B.

## Outputs

- The usage of the caller, written first. The type sketch comes from it.
- Small change: one file with the new types and signatures. Larger work: a module map and type definitions.
- The rationale in the form of the template, with the usage sketch and the synthesis decision.
