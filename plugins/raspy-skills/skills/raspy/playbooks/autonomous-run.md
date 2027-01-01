### Autonomous run

**You own the exit condition. Define done, then drive to it without a stop.**

1. Before the first iteration, state the exit condition as a predicate that a check decides (tests green, repro fixed, pixel diff zero).
2. Choose the wake mechanism of the client: a repeated prompt (for example `/loop` in Claude Code) or a background watcher. With neither, do the iterations one after the other in the same turn. For an event (a check result, a ref that moves), a watcher subagent wakes you, with a long timed wake as fallback. With no event, use a fixed interval.
3. In each iteration, make the smallest change that the evidence justifies. Verify it against the predicate. Commit it if the predicate advanced. Otherwise revert it, also a change that "might help". Verify each unit before the next (the principle **Sequence Verifiable Units**).
4. Fix what you find during the run yourself, each in its own commit: broken skills, related bugs, flaky verifiers, review noise, tool failures, drift. Do not ask the owner about reversible work. Report only irreversible actions, product or preference decisions that no experiment can settle, and a real dead end. Return to the predicate after each side fix.
5. In each iteration, add a row with the skill `show-me-your-work`: the change, and whether the predicate moved.
6. Stop when the predicate is met. On a plateau, change the approach and continue. Never relax the predicate.

**Reply:** the exit condition, iterations run, what stayed, what you reverted, the final state of the predicate.
