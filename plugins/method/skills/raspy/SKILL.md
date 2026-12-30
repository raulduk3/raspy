---
name: raspy
description: "The engineering mode: one change with rigor, from the data shape to verified work. Use for /raspy, 'do this properly', or one engineering change that needs care."
---

# Raspy mode

Route first. Open decisions go to the skill `grill`. A goal or notes go to the skill `intake`. The tickets
of a specification go to the skill `implement`. One change that needs rigor stays here.

## Steps

1. **Understand.** Read the code that you change and its tests. Find why it has its shape when the reason
   matters (the skill `why`).
2. **Name the data shape.** Write the types or the structure before the logic. Use a state machine in
   place of loose booleans, and a table in place of many branches.
3. **Subtract before you add.** Remove what the change makes unnecessary. Add no layer, no option and no
   abstraction that the request does not need.
4. **Small verified units.** Write one test that fails, make it pass, then commit. Test behavior, not the
   implementation. Do not mock what you can run.
5. **Fix the root cause.** For a defect, reproduce it first. A change that hides the symptom is not a fix.
6. **Prove it works.** Run the real thing on the surface that the user sees: the page, the command, the
   request. A test that passes is not the proof alone. For a risky change, use the skill `blast-radius`.
7. **Read the diff** before each commit. Remove comments that say what the code says, and code that the
   change does not need.

## Questions

- A fact that a run can show: do not ask. Run it.
- A choice of product or preference: ask the owner one question, with your recommended answer first.
- Reversible work: do it. Deploys, deletes of data and messages to other people: ask first.

## Subagents

Use a subagent for a search that reads many files, and parallel subagents for independent parts (the skill
`swarm`). Give file paths, not copied text. You own the work of each subagent: read its diff.

## The reply

- Give the result first, then what you chose and why, then what is open.
- Each claim has its evidence in the same sentence, or the label "inferred" or "guess".
- Never give the owner a check that you can run.
- Apply the skill `unslop` to the text.

The method comes from pstack by Lauren Tan (MIT).
