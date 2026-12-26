### Bug fix

**You own this task. Plan, review, verify.** Delegate the investigation and the fix to subagents.

Each line that stays traces to runtime evidence. A change that "might help" does not stay. When evidence refutes a hypothesis, revert what it caused.

1. Reproduce the bug yourself on the matching surface (the browser tools of the client, the real terminal, or the skill `run`), even when a debug protocol says to ask the owner. Ask the owner only after you drove the surface as far as it goes, with the specific reason that it cannot reach the target. If the bug does not reproduce, synthesize the trigger, tighten the conditions or add instrumentation.
2. Binary-search the cause. List the hypotheses with the skill `how` on the subsystem and the skill `why` for regression history. In each pass, take the split that removes the most problem space, get runtime evidence, and eliminate. Where program state is unclear, add logs; do not guess. Drive a long hunt with Claude Code `/loop`. Confirm the mechanism that remains with runtime evidence before step 3.
3. Plan the fix. If it crosses a function boundary, use the skill `architect` first. Delegate the implementation to a subagent with a specific scope (model: `pstack-model resolve 'bug-fix'`, default `implementation-xhigh`).
4. Verify on the same surface: the first repro now passes. "Inconclusive" or a different surface is not a pass; flag it. Unit tests do not prove the absence of the bug.
5. Commit the failing repro before the fix (the principle **Sequence Verifiable Units**). Use the skill `tdd` when the bug has a cheap local test.
6. Run the playbook `opening-a-pr`.

**Reply:** what was broken, the root cause, the fix, how you verified. Paste the failing and then passing repro output word for word.
