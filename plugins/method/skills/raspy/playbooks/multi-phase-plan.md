### Multi-phase plan

**You own the plan, not the code.** The plan is one file that the owner reads and accepts. Then its issues go to the tracker, and the skill `implement` builds them. Do not implement.

Use this playbook for a goal whose issues depend on each other in phases, or whose design the owner wants to read as a whole. For a smaller goal, the skill `intake` is sufficient.

1. If the change is one or two files with an obvious approach, write no plan. Say so and stop.
2. Answer each open question with the playbook `prototype` first. Keep the branch, the SHA and the screenshots for Appendix A. Ask the owner only about a product or preference decision, with options (the principle **Never Block on the Human**).
3. Explore in subagents (the principle **Guard the Context Window**). Each returns pointers, conventions, test commands and entry points, not file contents.
4. Copy the skeleton below and fill each placeholder. Unless the owner names a path, write the file in the work folder of the session. Keep each heading and block in sequence. One section is one issue: one change with its own evidence (the principle **Sequence Verifiable Units**).
5. Write with the skill `technical-writing`, then the skill `unslop`. Each heading states the task or the finding.
6. Run `node <folder of the skill raspy>/scripts/check-plan.mjs <plan.md>`. Correct each line that it prints (the principle **Encode Lessons in Structure**). With no `node` command, compare the plan with the skeleton yourself and say so.
7. Give the plan path and the output of the check to the owner, then stop. The work starts on the explicit go of the owner.
8. On the go, write the goal and each issue section to the tracker, in the form of the skill `intake` and in the sequence of the plan. Then use the skill `implement`. It reads the blockers, builds the issues and ends the goal as the tier says.

Rules for the blocks of each issue (the principle **Prove It Works**):

- An acceptance criterion names the command or the observation that proves it. Give the exact log line or screen state where one exists.
- **Proof on the surface** is mandatory for a change that a person sees or uses: drive the real surface (the application, the terminal, the browser) and name the steps and the result. Tests alone do not prove such a change. For a change with no surface, write `None.` and the reason.
- For a performance change, the proof names the metric, the command that measures it, the value of the base and the number that fails. If the base does not have the feature, give an absolute limit and no ratio.
- **Owner review** says what the owner must see before the issue merges into the goal branch, for example a screenshot of a changed interaction. Write `None.` where the review of the full goal is sufficient.

````markdown
# <Goal> plan

<Less than ten lines. What changes, for whom, the rule that the goal enforces, and the issue ids in sequence.>

## Sequence

<The issues that can start now, the issues that wait and for what, and the files that only one issue can touch.>

## <Task as a verb phrase> (<Issue id>)

**Blocked by.** <Issue ids, or None.>

**What to build.** <The behavior from start to end.>

- [ ] <One change. Name the symbol and the file.>

**Specification.** <The items that change or that are new, by identifier, or None.>

**Files.**

- [ ] <Edit, create or delete, and the path.>

**Acceptance criteria.**

- [ ] <One statement, and the command or the observation that proves it.>

**Proof on the surface.** <The steps on the real surface and the result that passes, or None and the reason.>

**Owner review.** <What the owner must see before the merge, or None.>

## Close the goal

- [ ] Each box above is checked, and its evidence exists as a file, a log line, a screenshot, a test run or a SHA.
- [ ] The check of the repository passes on the goal branch.

## Appendix A. Prototype evidence

<Each open question that a prototype answered, with the branch, the SHA and the artifact links. Each question that stays unproven.>

## Appendix B. Alternatives rejected

<Each approach that you weighed and why it lost.>

## Appendix C. Risks

<Each risk, the issue that holds it and what to watch.>

## Appendix D. Reading list

<The documents to read before an edit, and the issues that need the skill how or the skill interrogate.>
````

**Reply:** the plan path, the issue ids with their blockers and the issues that wait for a review of the owner, what the prototypes proved and what stays unproven, and the output of the check.
