---
name: swarm
description: "Start N parallel workers, wait for all of them, and return one report. Use for /swarm, 'swarm this', 'spawn working sessions', 'fan out', 'analyze each section in parallel', or parallel coverage, a race, a gauntlet or an exploration."
---

# Swarm

Start N parallel workers. They cover different slices, race on the same brief, or do both. The parent waits, aggregates and returns one report.

A worker is a subagent of this session. Its result comes back to the parent.

When a swarm works for a goal, its workers report to the overseer, keep no plan of their own and do not change the tracker. The overseer is the session that coordinates the goal. A worker that writes gets its own git worktree, or its own output folder where the folder has no Git. A worker that only reads needs neither.

A subagent is a helper agent that the client starts, in the background where it can (for example the `Agent` tool in Claude Code, `codex exec` in Codex). With no such tool, do each part yourself in sequence and say so.

Make a task list with one entry for each phase before you start a worker: Frame, Fan out, Aggregate, Report.

## Phase A: Frame

1. State the done predicate and the artifact or report to return.
2. Select the shape: slices (coverage), a race of N workers on the same brief, or a mix. For a race or a mix, declare the selection rule now: `first pass` or `rank all`. To select one result and merge the best parts of the others into it, use the skill `arena`.
3. Get N, the total number of workers, from the owner or from the shape.
4. Select the model. The default is the model of the session. For a model race, name the model of each arm now. If the client refuses a model, omit the model and say so.
5. Give each worker that writes its own output location.
6. When workers verify or measure commits, name the exact SHAs in each brief. A measurement brief also names the method: sample count, what one sample is, the order. The worker records the two in its result.

## Phase B: Fan out

1. Start all N workers in one message.
2. If a worker must start from a different branch, name the branch or SHA in its brief.
3. Write each brief so that it is sufficient alone: goal, scope, exact slice or race arm, how to verify, what to report.
4. A report is `PASS`, `ISSUES` or `BLOCKED` with evidence. A worker reports `ISSUES` with each defect that it can prove, not only the first.
5. If a worker does not return, continue with N-1 and record it.

## Phase C: Aggregate

1. Reject a result that does not record the SHAs and method of its brief. Run that worker again one time. After a second miss, record a gap. A gap is not a pass.
2. Coverage: each necessary slice must have a result. Race: apply the declared rule.
3. Keep a compact result table, one line with evidence for each issue, and the gaps and lost workers. Do not paste raw worker output.

## Phase D: Report

Return one report in the chat: the table, the issue lines, the gaps and lost workers, and the race rule if you used one.
