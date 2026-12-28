---
name: correct
description: "Find the mistakes that agents repeat in this repository and make each one impossible: architecture first, then types, then a lint, then a test, and text last. Use each time the owner corrects the same mistake again."
disable-model-invocation: true
---

# Correct

The owner corrects agents in this repository for the same mistakes. Change the repository so that the next agent cannot make them.

Assume that each contributor is an agent that sees only the files it opened, copies the nearest example and takes the shortest path that passes the check. Design the repository so that a change that looks right from one file is right for the whole repository.

## Find the classes of mistake

Read the recent commits, the reverts, the review comments, the instruction files (`AGENTS.md`, `CLAUDE.md`), the memory of the project and the comments that explain a workaround. The skill `reflect` finds the mistakes of one session. Put the mistakes into classes. A class counts when it occurred two times.

## Fix each class at the highest level that works

1. **Remove it with architecture.** Give each piece of state one owner and each task one supported way. Hide the internals so that the wrong import fails. Replace lists that a person keeps equal by hand with one source of truth. Delete old ways and dead code that an agent can copy.
2. **Enforce it with types**, so that the bad state cannot be written. If bad code still passes, add a lint or a step of the full check. Its error names the file, the type or the function to use. If the pattern is already common, fail only when a change adds more.
3. **Test the behavior.** Fix or delete each test that still passes when its behavior breaks, or that fails when only the internals change.
4. **Write text or an agent rule last**, only for a decision that needs judgment. Nothing fails when an agent does not read it.

The principle **Encode Lessons in Structure** gives the reason for this sequence.

## Fix and prove

Fix the most frequent classes now, one commit for each class. Prove that each new check fails on a real past mistake. The check runs in the full check of the repository, so that a worker and the owner run the same command. An exception goes on the line that needs it, with a reason, an end date and the approval of the owner.

A rule of the specification changes only in a task with the label `spec`. A rule of the guard hook or of the machine belongs to the owner: propose the change, do not make it.

## Keep the rule table

Keep a table in the instruction file of the repository: each rule with the check that enforces it. When the owner corrects you, fix the mistake and add the rule. If the rule was already there and nothing enforces it, that is a repeat: fix it at the highest level in the same change. Remove a rule when its mistake cannot occur.

**Reply:** each class with its evidence, the level that you selected, and why a higher level did not work.
