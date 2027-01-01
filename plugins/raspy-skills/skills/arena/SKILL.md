---
name: arena
description: "Start N parallel candidates on the same task, select one as the base, and graft the strongest parts of the others into it. Use for /arena, 'arena this', or when one attempt at an artifact can fix the wrong shape."
---

# Arena

Start N parallel attempts at the same task. Select the strongest as the base. Graft the best ideas of the others into it. Verify the result.

A runner is a subagent of this session. Its result comes back to the parent.

- A subagent is a helper agent that the client starts, in the background where it can (for example the `Agent` tool in Claude Code, `codex exec` in Codex). With no such tool, do each part yourself in sequence and say so.
- The model tiers are in the skill `raspy`, part "Subagents". A client with one model uses it for each tier.
- Different models give more different candidates. Use them where the client has them; the arena also works with one model, N times.
- If the client refuses a model, omit the model and say so.

Make a task list with one entry for each phase before you start a runner: Frame, Fan out, Cross-judge, Pick, Graft, Verify.

## Phase A: Frame

1. State the artifact that each candidate makes. All candidates get the same prompt.
2. Write the rubric: what success is for this task, as 3 to 6 concrete criteria that you can grade. Candidates see only the task.
3. Select the runners: by default three, two on the tier `judgment` and one on the tier `implementation`. Add runners for more than one design direction.
4. Give each candidate its own output location: a git worktree where the folder has Git, else `arena-<slug>/candidate-<n>/` in the scratch folder of the session (the principle **Separate Before Serializing Shared State**).

## Phase B: Fan out

1. Start all N runners in one message. Give each: the task, the path to the shared grounding, its output path, and the instruction to make the artifact and a short rationale.
2. Each rationale names the alternatives that the candidate considered and what it rejected.
3. If a candidate makes no output, continue with N-1 and record it in the synthesis note.

## Phase C: Cross-judge

1. Wait until all candidates are complete.
2. Select a model for the judge, on the tier `judgment`. Prefer one that is not the model of the parent, where the client has one.
3. Start one judge subagent. It changes no file. Give it the rubric and the candidates by path label.
4. The judge scores each criterion and recommends a base with a rationale. It runs while you read in Phase D.

## Phase D: Pick a base

1. Read each candidate in full before you select.
2. Score each candidate against each criterion, not on a general impression.
3. Compare with the judge. Agreement confirms the base. On disagreement, read the two rationales before you decide: one side has a bias, or the rubric is not clear.
4. Select the candidate that a future maintainer can extend most easily with no broken invariant. On a tie, prefer the cleaner boundary or the smaller API (the principle **Laziness Protocol**).
5. Write a short synthesis note next to the base artifact: the base, the reason, the verdict of the judge.

## Phase E: Graft

1. Read each losing candidate again. Find what to port into the base: usually one or two things for each candidate.
2. Write each graft into the base by hand (the principle **Redesign From First Principles**). Do not paste. The result must stay coherent under one mental model.
3. Record each graft with its source candidate, and each rejection with its reason.

If the candidates converge on one shape, record the agreement and use that shape with no graft. If they diverge widely, Phase A was not specific: frame again and run again. Do not average them.

## Phase F: Verify

Verify the synthesized artifact as any other output (the principle **Prove It Works**). If verification finds a problem that the arena missed, do not hide it. Either Phase A was wrong (frame again, run again), or a candidate found it and you missed the graft (go back to Phase E).

## Outputs

One synthesized artifact. One short synthesis note next to it: the base, the grafts with source candidates, the rejections, the lost candidates, the verification result.
