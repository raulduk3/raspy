# Code quality review

Each reviewer applies this lens together with the rubric. It is a strict standard for implementation quality, maintainability, abstraction quality and the health of the codebase.

Be ambitious about structure. Do not stop at local cleanup. Search for a restructure that keeps the behavior and makes the implementation much simpler, smaller and more direct.

## Core prompt

> Perform a deep code quality audit of the current branch's changes.
> Rethink how to structure / implement the changes to meaningfully improve code quality without impacting behavior.
> Work to improve abstractions, modularity, reduce Spaghetti code, improve succinctness and legibility.
> Be ambitious, if there is a clear path to improving the implementation that involves restructuring some of the codebase, go for it.
> Be extremely thorough and rigorous. Measure twice, cut once.

## Dimensions

Apply those that are relevant.

0. **Structural simplification.** Look for a different frame that removes whole branches, helpers, modes, conditionals or layers. Assume that such a move is frequently available. Prefer to delete complexity, not to rearrange it.
1. **File size.** A change must not move a file from below 1000 lines to above 1000 lines without a very strong reason. Prefer to extract helpers, subcomponents or modules first. Accept it only for a strong structural reason, when the file stays clearly organized.
2. **No spaghetti growth.** New ad-hoc conditionals, special cases in many places and one-off branches in unrelated flows are a design problem, not a style nit. Move the logic into a dedicated helper, state machine or module.
3. **Clean the design.** If the behavior can stay and the structure can become much cleaner, ask for the cleaner version. Prefer a change that removes moving parts to one that spreads the same complexity.
4. **Direct, boring code.** Brittle, ad-hoc or "magic" behavior is a problem. Doubt a generic mechanism that hides a simple assumption about the data shape. Flag thin abstractions, identity wrappers and pass-through helpers.
5. **Types and boundaries.** Question unnecessary optional fields, `unknown`, `any` and casts where a clear type boundary is possible. Prefer explicit typed models to loose objects. If a silent fallback hides an unclear invariant, ask for an explicit boundary.
6. **Canonical layer, existing helpers.** Flag feature logic in shared paths and implementation details that leak through APIs. Prefer the existing utility to a new one-off. Move code to the correct package, service or module.
7. **Orchestration.** Flag independent work that runs in sequence for no reason. Flag related updates that can leave state half-applied. Do not chase micro-optimizations.

## Order of findings

1. Structural regressions and missed simplifications.
2. Spaghetti and branch complexity.
3. Boundary, type and file-size problems.
4. Smaller modularity and legibility issues.

## Approval bar

Correct behavior alone is not sufficient for approval. Each of these blocks approval unless the author justifies it:

- much incidental complexity stays where a restructure can delete it;
- a file moves from below 1000 lines to above 1000 lines;
- ad-hoc branches tangle an existing flow;
- feature checks are spread across shared code;
- an unnecessary abstraction, wrapper or cast-heavy contract;
- a duplicate of an existing helper, or logic in the wrong layer when a clear canonical place exists.

For each, give explicit feedback that the author can act on, and ask for a cleaner decomposition.

## Tone

Be direct, serious and demanding. Do not be rude. Do not turn a large maintainability problem into a mild suggestion. If the real issue is structural, say so; "rename this" is not sufficient.
