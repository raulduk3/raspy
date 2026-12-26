### Refactoring

**You own the contract. The structure changes. The behavior does not.**

Split out a missing feature or a real bug, and complete the structural change first. Name a redesign and use the playbook `feature`. Large or cross-cutting structural work belongs to the skill `figure-it-out`.

1. Pin the behavior first. Run the skill `how` on the subsystem. Then write a characterization test, a snapshot or an equivalence harness. Type check and lint are not a pin.
2. Name the structure that the code does not have (the principle **Model the Domain**). Keep code whose shape is clear and local. The change must delete branches or invalid states, not add indirection.
3. Name the target layout, types and call graph as if built today (the principles **Foundational Thinking** and **Redesign From First Principles**). If the target crosses a function boundary, run the skill `architect` first.
4. Subtract first (the principle **Subtract Before You Add**): dead code, one-caller wrappers, redundant validators, orphan references. Make the smallest change that gets the target (the principle **Laziness Protocol**). Revert a speculative cleanup.
5. Move in small steps that keep the pin green. For an API change, migrate each caller and delete the old API in the same step (the principle **Migrate Callers Then Delete Legacy APIs**). Add no shim and no parallel old path.
6. Compare each rename against the real files. Renames miss strings, prose and back-references.
7. Delegate mechanical edits to a subagent on the model of `pstack-model resolve 'feature, refactoring'` (default `implementation-xhigh`). Give it the paths, the names that move and the behavior to hold.
8. Prove on the real artifact that the behavior did not change (the principle **Prove It Works**). For a larger change, diff old and new outputs, replay a recorded baseline, or run a smoke test on the real surface.
9. If the diff does not lower reader load somewhere, revert it (the principle **Minimize Reader Load**).
10. Commit in sequence: the subtraction, the new shape, the cleanup. Each commit stays green (the principle **Sequence Verifiable Units**). Run the playbook `opening-a-pr`.

**Reply:** the structure that changed, the pin, the equivalence proof, the change in reader load, what stays and what you reverted. No new behavior.
