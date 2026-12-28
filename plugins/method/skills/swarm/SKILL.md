---
name: swarm
description: "Starts N parallel workers, waits for all of them, and returns one report. Use for /swarm, 'swarm this', or parallel coverage, a race, a gauntlet or an exploration."
disable-model-invocation: true
---

# Swarm

Start N parallel workers. They cover different slices, race on the same brief, or do both. The parent waits, aggregates and returns one report.

A worker is a subagent on this machine in its own git worktree. Its result comes back to the parent in this session. Claude Code: `Agent` with `subagent_type: general-purpose`, `run_in_background: true`, `isolation: "worktree"`. Codex: `codex exec` in the background in a worktree.

Make a task list with one entry for each phase before you start a worker: Frame, Fan out, Aggregate, Report.

## Phase A: Frame

1. State the done predicate and the artifact or report to return.
2. Select the shape: slices (coverage), a race of N workers on the same brief, or a mix. For a race or a mix, declare the selection rule now: `first pass`, `rank all` or `best-of`.
3. Get N, the total number of workers, from the owner or from the shape.
4. Get the model: `pstack-model resolve 'swarm workers'` (`--runtime claude` inside Claude Code), default `implementation-xhigh`. `Agent` takes only the family part of the model name; for `inherit`, omit `model`. If the client refuses a model, use the default and say so. For a model race, name the model of each arm now.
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
