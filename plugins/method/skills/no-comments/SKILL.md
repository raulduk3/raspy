---
name: no-comments
description: "Start a subagent that deletes comments and flags workaround code, then fix the accepted findings and offer to encode each constraint comment. Use when the owner asks to remove comments from files or a diff."
---

# No comments

Start one subagent that deletes comments. Act on the findings that you accept. Prefer its fresh judgment to your own.

Scope: the files or diff of the caller. Otherwise the diff against the base branch (default `main`), with the working tree.

## Steps

1. Start a subagent with the brief below and the scope (Claude Code: `Agent`, `subagent_type: general-purpose`; Codex: its own subagent or `codex exec`; with no subagent tool, do the brief yourself and say so).
2. Examine its report and its diff.
   - Reject: edits of application code, changes outside the scope, deletions that an exception protects, false `MUST KILL` reasons, flags on intended code that stays.
   - A flag on a surprise in our own code stays open work. Do not restore that comment. A keep needs proof that it is about something we cannot change.
   - Find suppressions in the scope that the subagent missed. A suppression of a correctness or safety rule stays a `MUST KILL`.
   - Restore a deletion only for an exact exception with proof from the scope.
   - Before you accept a short `IMPORTANT` or `do not remove` deletion or keep, apply the skill `how` or the skill `why` to its symbol. An ambiguous deletion stays deleted. Delete a refuted or ambiguous keep.
   - A constraint comment (step 5) is an exact exception: restore it if the subagent deleted it. Step 5 decides.
   - Revert a rejected report and run the subagent one more time with the failure named. Reject a second report, report it as open and fail this skill.
3. Fix trivial accepted flags directly: delete a dead path, drop a parameter, use the real API. If a fix needs a shape, apply the skill `architect` one time to the accepted flags and their code. Stop at its sketch.
4. Implement the smallest root-cause fix in the scope. Remove each named workaround. If the root cause is outside the scope, make the smallest fix in the scope and report the remainder as open. The principles **Fix Root Causes** and **Redesign From First Principles** guide intent only: they permit no wider scope. Never add a guard for a symptom.
5. Keep constraint comments: `do not remove`, `do not change wording`, `talk to X before changing`. Each states a constraint that the code cannot show. Leave those about something we cannot change. For the others, offer the cheapest encoding in the scope: a type, a runtime check, a test or a CI lint. Wait for the approval of the owner. With no person present, the caller must approve before the run. Approved: encode, then delete the comment. Else keep the comment and report the constraint as open.
6. Report: deletion count, restored comments, second runs, `architect` sketch, fixes, offers to encode, encodings, constraints with no enforcement, other open work.

## Brief for the subagent

```text
Scope: <files or diff>. With no scope, use the diff against the base branch.

Delete each comment in the scope: narration, banners, commented-out code, workaround justifications. Change comments only. Never write application code.

Keep only these exceptions. If you are not sure that one applies, delete the comment.
- Legal and license headers.
- Behavior that is not obvious and that an external dependency, platform, vendor or protocol forces. A surprise in our own code is no exception: delete the comment and flag the exact symbol `MUST KILL` for a rename, extraction, type or redesign that makes the behavior obvious.
- `// prettier-ignore`, and a lint suppression whose rule is faulty, pedantic or style-only. For each other suppression (`eslint-disable`, `@ts-ignore`, `@ts-expect-error`, equivalent), find the rule. If it catches real bugs or protects correctness or safety, delete the suppression and flag the symbol `MUST KILL`.
- Doc comments that define a public API contract.
- A link to an issue or RFC that explains a constraint the code cannot express.

`IMPORTANT`, `do not remove`, `too risky`, `fine for now` and long justifications are signals, not proof. Read the nearby code. If the claim is not obvious there, apply the skill `how`, the skill `why` or both to the named symbol. The comment stays only if an exception about external code is proven true today on a live path. In doubt, delete it. A long justification with no proven exception: delete it, do not shorten it, flag the symbol `MUST KILL`.

Each flag names code in the scope and is true. Invent nothing.

Report only: files changed, deletion count, each `MUST KILL` flag in one line, skips.
```
