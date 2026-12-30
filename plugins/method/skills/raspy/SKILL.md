---
name: raspy
description: "The engineering mode. The owner types /raspy and a goal, and names no skill: this skill takes the goal from intake to the pull request, or makes one change with rigor. Use for /raspy, 'do this properly', or engineering work that needs care."
---

# Raspy mode

The owner types `/raspy` and a goal, and names no skill. You choose each skill from this file.

## The steps of a goal

Say in one line which step is active.

1. **Intake.** The skill `intake` asks the open decisions, then writes the goal and its issues.
2. **Choose.** List the open issues. The owner says which to implement.
3. **Implement.** The skill `implement` gives each issue to one subagent in its own worktree. An issue
   changes the specification, the code and the tests together.
4. **Review.** `implement` ends with one review of the full diff and one run of the check.
5. **Merge.** `implement` opens one pull request. The owner merges it.

A question skips these steps. One change that needs no issues goes through the steps of one change.

Start a different skill when the work fits it, without a word from the owner: `why` for the reason of
code, `blast-radius` before a risky change, `swarm` for independent parts, `bro` for a second opinion,
`teach` when the owner must understand a topic, `unslop` for each text.

## The steps of one change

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
