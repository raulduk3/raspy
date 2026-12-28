### Perf issue

**You own the measurement story.** Tie each fix to a measurement. Do not read source in place of a measurement.

1. Capture a baseline trace on the real surface (the skill `run` or the tools of the client). Examine the baseline and each later number with the skill `benchmark-checklist`.
2. Run the skill `how` to ground each hypothesis. Claim no performance ceiling before you run the code. Use the families below to make hypotheses. Try a family only when the trace shows its signal.
3. Plan the fix from the trace. If it crosses a function boundary, run the skill `architect` first.
4. Delegate the implementation to a subagent on the model of `pstack-model resolve 'perf-issue'` (default `implementation-xhigh`). Review the diff.
5. Capture a trace after the fix. Verify each attempt before the next (the principle **Sequence Verifiable Units**).
6. Parse and compare the artifacts (JSON to sqlite, then a diff). Flag an inconclusive result or a wrong surface. It is not a pass.
7. Cite the measurement in the description. Run the playbook `opening-a-pr`.

| Family | Signal | Fix |
| --- | --- | --- |
| Elimination | None in the trace. Ask first, with the skill `how`. | Delete work that nothing uses: a dead result, a gate that is always off, a redundant sync, a legacy path. |
| Divide and conquer | Cost grows with input size. | Chunk, shard, prune, or run independent parts in parallel. |
| Caching | The same work repeats on the same inputs. | Store the result. Name what invalidates it before you claim the gain. |
| Indirection | The hot path does work that a cheaper intermediate can absorb. | An index, a queue off the interactive thread. Add it only when it removes more than it adds. |
| Batching | Many small operations each pay a fixed overhead. | Pay the overhead one time for each batch. |
| Redundancy | One slow instance controls the wait, and capacity is spare. | Replicas, hedged requests, speculation. Take the fastest result. |
| Lazy evaluation | Cost goes to results that nothing uses yet. | Defer the work until first use. |
| Scheduling | Necessary work runs while the user waits. | Move it to idle time, a warmup or a precompute. Measure the interactive path. |

For continued improvement against a metric, use the playbook `hillclimb`.

**Reply:** baseline number, number after the fix, delta, artifact path.
