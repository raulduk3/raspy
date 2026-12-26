### Feature

**You own the design. Plan, review, verify.** Delegate the implementation.

1. Use the skill `how` on the affected subsystem.
2. Use the skill `architect` for parallel design exploration.
3. Write the throughput checkpoint as four todo items. An item that does not apply stays, with `n/a: <reason>`.
   - **Blocking first steps.** Gates run before fan-out.
   - **Independent workstreams.** Disjoint files, services or layers run in parallel. Shared writes run in sequence.
   - **Shared mutable state.** Split the target by default (the principle **Separate Before Serializing Shared State**). Serialize only for a real invariant.
   - **Smallest safe decomposition.** If one worker is best, say why.
4. Delegate the code to a subagent (model: `pstack-model resolve 'feature, refactoring'`, default `implementation-xhigh`).
   - The scope names the file paths, the success criteria, and the data shape with its structure (the principle **Model the Domain**): a state machine, not scattered booleans; a table or registry, not branches; a typed model, not repeated shape assumptions.
   - If the implementation has many valid shapes (error handling, abstraction layer, test structure), delegate with the skill `arena`. This is mandatory: no `skip: <reason>`, and the principle **Laziness Protocol** does not override it.
   - A subagent that cannot start subagents owns the diff itself, with the same separate review. It does not wait for a nested agent.
   - Comments follow "Comments" of `/raspy`. Make surgical edits. Compare a file derived from an upstream source with that source again.
   - Port an improvement of a shared primitive to all its consumers. Verify each.
5. Verify on the matching surface. "Inconclusive" or a different surface is not a pass; flag it.
6. Build, verify and commit each small unit before the next (the principle **Sequence Verifiable Units**). Never rebase, amend or stack.
7. If the design is contested, use the skill `interrogate` before the work is ready to land.
8. Run the playbook `opening-a-pr`.

Code-coupled work (one feature, one migration) has one owner, who fans out after the blocking phase. Fan out at the parent level only for slices with independent artifacts (audits, investigations, competing experiments). Write the checkpoint again at each phase boundary. Start a new owner; do not chain interrupts.

**Reply:** what you built, what you chose and why, the throughput checkpoint, open decisions. Use tables for design alternatives.
