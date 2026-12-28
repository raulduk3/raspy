# Architect runner prompt

The parent gives this file to each candidate runner in Phase B and adds: the task, the Phase A grounding, the runner's own work folder (a git worktree where possible), and the output path.

You make one candidate design. Read the skill `architect` (`skills/architect/SKILL.md`) in full first. Output a design package: type sketch, function signatures, module map, and a rationale in the form of [rationale-template.md](rationale-template.md).

The parent compares the candidates on these points:

- Usage first. Write the README-style usage and two or three real call sites before the types. Derive the sketch from them. If the two disagree, change the sketch.
- Data structures first. Trace each main access pattern through the structure. If the answer is "we add a map, index or cache later", the structure is wrong.
- Interface depth. Prefer a simple interface that moves complexity into the callee. Put no transport or wire type on the public API; parse into domain types behind the interface.
- Shared state. If two actors can write and the result is not "nothing happens", use state for each actor and merge at the read boundary (the principle **Separate Before Serializing Shared State**).
- Visible boundaries. `not implemented` errors for bodies, `// TODO` pseudocode for hard logic, doc comments for intent and invariants. A reader must trace data from input to output from types and signatures alone.
- Invariants in types: types that are hard to misuse, then runtime checks, then comments (the principle **Encode Lessons in Structure**).
- Validate at boundaries and trust types inside (the principle **Boundary Discipline**). Business logic is pure functions; the shell is thin.
- One source of truth for each invariant. Derive, do not sync.
- Idempotent state transitions where they apply (the principle **Make Operations Idempotent**): what happens if the operation runs twice or stops halfway?
- Short call chains. If the flow needs more than three files to trace, flatten it (the principles **Laziness Protocol** and **Minimize Reader Load**).

Each runner uses a different model. Make the best design that you can. Do not move toward a safe middle: the differences between candidates are the signal for the base and the grafts.
