---
name: no-prose
description: "Examine the text that agents read, replace each rule that a check can enforce with code, types, lints or tests, and remove the remaining text that a blind trial does not justify. Use for 'no prose', 'make the instruction files shorter' or an audit of AGENTS.md, CLAUDE.md or skills."
---

# No prose

Examine the unstructured text that agents read in the scope. Replace each enforceable rule with code, a type, a lint or a test. Keep only the text that proves its value in a blind trial.

The scope is the root of the repository, or the folders and files that the owner names.

## 1. List and classify

List each file in the scope that an agent reads as instructions: `AGENTS.md`, `CLAUDE.md`, skills, rules of a client, and architecture or specification documents. For an examination of many files, record the size in bytes of each file and the total, before and after. Classify each claim, not each file: it restates code or types, a check can enforce it, or it needs judgment.

## 2. Enforce first and delete dead text

Apply the principle **Encode Lessons in Structure** before a trial.

1. Delete each claim that restates code, types, a package script, or a rule that a linter or the compiler already enforces.
2. Change each remaining enforceable claim into a type, a typed interface, a lint whose error names the replacement, or a test. Verify that each new check fails on a real violation. Then delete the text that it replaces. Never keep the text beside the check.
3. Never delete an operational, runtime or security rule because of a sketch of code that you did not inspect. Keep each rule of operations, risk and policy until the code that enforces it exists and passes.
4. Make the files that load in each session short: keep only what a check cannot catch. A decision for one kind of task goes to a skill that loads on demand, not to a file that loads always.

Instruction files outside the repository and the rules of a guard or a hook belong to the owner. For those, give the proposed text and stop.

If no text remains after step 2, or the one short file keeps only rules that no check can hold, stop here. Give a short reply with no trial part. When the owner asked only for the examination, end with one line that points to step 3.

## 3. Run a blind trial on the text that remains

Follow the playbook `eval` of the skill `raspy` for the rules of a blind trial and of the grades.

1. Select 1 or 2 real tasks of the repository, each with an objective rubric and automatic probe tests.
2. Write the removal rule before a run. Example: drop the larger text unless its median is at least 2 points above the smaller text with no failed probe.
3. Run 3 new, isolated runs for each condition, on clean commits that differ only in the text:
   - A: the full instructions and skills.
   - B: only the instructions of the domain.
   - C: minimal root instructions, no skills and no other documents.
4. Read the record of each run for the files that the agent opened and for leaks. A file in the context is not a file that the agent opened. Flag each read of git history, of a branch of a different condition, or of a different run.
5. Grade only blind diffs and built results. Remove branch names, commit ids and agent notes first. Use the probe tests and a judge that did not do the runs, on a different model where the client has one. For a comparison of two, change the sequence between runs.

## 4. Report, remove by the rule, and encode failures

1. Give the scores of A, B and C: medians, the spread of the runs, the probe pass rates, and the bytes before and after. Where the plugin `calc` is installed, each number comes from the skill `calc`; else show the arithmetic.
2. List each document and skill that no run opened, each leak or defect of the blind trial, and each case where more text helped or hurt.
3. Delete each document, rule or skill that fails the removal rule. Never find a reason to keep text that did not pass.
4. Change each failure that repeats across runs into a test, a type or a lint. Do not add new text for it.
