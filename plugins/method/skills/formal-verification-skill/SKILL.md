---
name: formal-verification-skill
description: "Make, or bring back in line with the code, a skill of the project that formally verifies the code where a bug costs the most and tests reach the least: a race, an invariant, a state machine, a parser."
disable-model-invocation: true
---

# Formal verification skill

A test checks the cases that a person wrote. Formal verification checks each case in a stated scope: each sequence of steps in a model, each input up to a bound, or each input. This skill has two parts. **Create** finds the part of the repository where that matters most, verifies one property of it, and leaves a skill of the project that lets the next agent check a change against that property. **Maintain** brings that skill back in line after changes that did not use it.

The skill `verification-skill` is different: it makes a skill that drives the running application.

## Create

Write the skill of the project for an agent that reads it with no context, in the middle of a change. The owner must be able to trust the result and act on it with no knowledge of the verification language.

### Select the target from the code

Answer from the code. Ask the owner only what you cannot observe. If the owner named an area or a bug, start there. A good target is a promise of the code where a break harms users and tests rarely reach the case that breaks it. Select the strongest target, not the easiest one.

### Let the question select the tool

Select the tool that answers the question at the lowest cost: a model checker, a proof assistant, a verifier with an SMT solver, or a different tool.

- Can events occur in a bad sequence? A model checker on a small model of the design. TLA+ is the default, in each language.
- Does the code behave for each input (memory safety, overflow, an invariant of a data structure)? A verifier that runs on the code. If none runs on this language, say so, and test the real code with generated inputs, not a model of the function that you wrote by hand.
- Must the property hold at each size, where a bound is not sufficient? A proof.

Prefer a tool that the developers of the repository can install and run. Tell the owner why you selected it. Do not install a tool on the machine; give the owner the command.

### What makes it good

- **True to the code.** Each part of the model or proof points to code that a reviewer can open. One indivisible step of the verification is one indivisible step of the code. The names come from this repository.
- **Able to fail.** A check that you never saw fail proves nothing. Show each property as it fails on a broken variant of the code: a removed check or a changed sequence.
- **A finding stays a finding.** When the current code breaks the property, report it with the counterexample in the terms of the code. Do not weaken the property or the model until it passes. Do not change product code unless the owner asks.
- **Honest about the scope.** Say what is verified, with which bounds and assumptions, and what is not. A pass applies to the model or the bound, not to the full system.
- **Readable with no tool.** State the property and the harm in one plain sentence each. Give a counterexample as a short sequence of steps in the words of the code.
- **Cheap to run again.** One command, a tool version that can be reproduced, and a run short enough for each related change.
- **Kept in step with the code.** Record the files and functions that each check covers, and the commit at which you last confirmed that the verification describes them (the sync commit).

### Write the skill of the project

Write a skill in the repository (the playbook `authoring-a-skill`) with front matter that names the area and says when to use it. From that skill alone, the next agent can tell if a change touches the verified code, run the check, tell a real bug from a model error, and change the verification when a change is intended. Put the coverage record and the sync commit into the skill. The next agent moves the sync commit only after it confirms that the verification describes the code at the new commit. Use the real commands, paths and nouns of the repository. Leave no placeholder.

If the check is a TLA+ model, tell the next agent to read each result with the skill `statechart`. Name the skill; copy none of its commands, options or paths.

### Prove it before the handoff

Follow the new skill one time, as the next agent does, on a scratch change that breaks the property in the real code. The skill must catch the break. Then remove the scratch change and confirm that the check is where it started: it passes, or it fails only on the findings that you report. If the skill does not catch the break or a step does not run, correct the skill or the verification, not the scratch change.

### Reply

What you verified, the tool and why, the bounds, what the check found in plain words, how to run it, and what it does not cover. Propose a second target only if you found a near one.

## Maintain

When the code changes and the verification does not, the check can still pass while it describes code that no longer exists. That pass is the dangerous case, because it looks like a proof. This part applies to each skill of the project that runs a model checker, a prover or a verifier against named code.

Give each check one outcome:

- **in sync**: no change since the sync commit alters what the check describes, and the check passes.
- **updated**: the code changed, the verification describes the new code, and the check passes.
- **bug**: the verification describes the current code, and the code breaks the property. This is a finding about the code, not drift.
- **blocked**: you could not bring the check in line or could not run it. Say exactly why.

A check can be `updated` and `bug`. Change only the verification: models, harnesses, property files and the skill of the project. Never change product code in this part unless the owner asks. Do not weaken a property or a model to get a pass.

1. **Find the checks.** Such a skill has no fixed name: find it by what it does. For each check, collect the property, the code that it covers, the bounds and assumptions, the command and the sync commit. If there is no such skill, stop and point to the part **Create**. If the skill records no sync commit, use the last commit that changed the verification files, and say so.
2. **Run it as it is.** Run each check one time before a change and record the result. A pass says only that the old description still holds. A failure can be drift or a bug: decide in step 5.
3. **Read each change to the covered code.** Diff the covered files from the sync commit to the current commit and read each commit message. Look for code that moved (a renamed, split or moved function is still covered) and for new code that touches the guarded state. Decide for each change:
   - **No effect.** It alters nothing that the verification describes. Check this against the model, not against the commit message.
   - **The verification no longer describes the code.** One indivisible step is now two, a branch was added or removed, a check moved, a new path gets to the guarded state, or a value has a different range. The model or harness must change.
   - **The promise changed on purpose.** Evidence in the change says so: the doc comment, the tests, the changelog, the commit message or the specification. The property must change, and you cite the evidence.
   - **The promise is possibly broken.** The code changed and no evidence says that the promise changed. A failure that follows is a bug candidate.
4. **Update from the code, not from the result.** Change the model or harness so that each changed part points again to code that a reviewer can open. Write the update before the next run. Change a property only for a promise that changed on purpose: record the old words, the new words and the evidence. Keep the bounds unless the change makes them wrong; report a smaller bound.
5. **Run again and judge each result.**
   - **Pass:** break the new code in the way that the property guards against, and confirm that the check catches it. Then remove the break.
   - **Fail:** replay the counterexample against the real code, step by step. If a step cannot occur in the code, the verification is wrong: correct it and say what was wrong. If each step can occur, it is a bug: name the commit that introduced it, give the counterexample in the words of the code, and state the harm in one sentence. A cheap test that shows the bug is evidence for the report; do not commit it to the product code.
6. **Update the skill of the project.** Update the covered code, the commands, the bounds, the assumptions and the sync commit. Do not move the sync commit of a blocked check. Then follow the skill one time as the next agent does.

**Reply**, for each check: the outcome and the commits that you read; what changed in the verification and why; the result of the last run and the break that proved the check can fail; each bug in plain words; what the verification still does not cover. Say which failures were drift and which were bugs. For a check that passed before the update and fails after it, say that the old pass was on an old description. Commit the verification update apart from a product fix.
