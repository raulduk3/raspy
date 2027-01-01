# Review rubric

Apply the lenses that are relevant to the change.

## Correctness

Does the code do what the intent says?

- Edge cases: empty inputs, nil/undefined, boundary values, concurrent access.
- Error handling: caught, propagated or silently swallowed?
- Off-by-one, type coercion, integer overflow, string encoding.
- State: race conditions, stale closures, dangling references.
- The happy path and the sad path.
- Idempotency: what happens if the operation runs twice, or a previous run stopped halfway? If the answer depends on the state left behind, a reconciliation step is missing.
- Concurrency: if more than one actor can touch the same mutable state (files, branches, shared data), is access serialized by structure (locks, sequential phases, exclusive ownership) or only by convention?

For a possible bug, trace the execution path. Show the call chain that makes the value nil.

## Root causes and symptoms

Does the code correct the actual problem or cover a symptom?

Read past the changed files: callers, callees, type definitions, sibling modules. Understand why the code exists before you judge the layer of the change.

- Guard clauses that hide a deeper invariant violation.
- Retry logic that hides a broken contract.
- Type casts that silence a modeling error.
- A workaround: why is it necessary, and what is the correct fix?
- A fix in module A that belongs in the contract of module B.
- An instruction where structure is better: a "do not do X" comment or a convention that can be a type constraint, a lint rule or a runtime check.

## Structural integrity

Does the code fit the system?

- Boundaries: is data validated one time where it enters the system, or in many places in business logic?
- Abstraction level: does the code mix high-level orchestration with low-level detail?
- Coupling: do new dependencies make future changes harder?
- Data model: do the data structures match the actual access patterns?
- Attached or integrated: if the requirement was known from the start, is this the code that results?
- Two paths: does the change add a new API and keep the old one? With no external consumers, migrate the callers and delete the old path in the same change.

Do not penalize simple code for a lack of abstraction. Premature abstraction is worse than duplication.

## Verification

Can a reader tell that this code works?

- Are there tests? Do they test behavior or implementation details?
- Are there assertions or invariants that catch regressions?
- Bug fix: is there a test for the bug?
- Integration boundary: is the full path tested?
- Does the code check the real value, not a proxy such as file mtime or cached state?
- Delegated or async work: does the code verify the actual output artifacts, or does it trust reports and summaries?

## Complexity budget

Does the result justify the complexity?

- Code that can be simpler with the same correctness and clarity.
- Abstractions with one call site.
- Configuration or parameters for cases that do not exist.
- Dead code, unused imports, unused parameters.
- "Just in case" code paths with no caller.
- Compatibility paths for a migration that is complete.
- Features, controls and options that the user experience does not justify. A half-finished feature is worse than no feature.

Simpler is better unless simpler is wrong. Three lines of duplication are better than a premature abstraction.

## Security

For each security finding, trace the input path through the code and show it.

- User input that reaches a dangerous sink (SQL, shell, eval, innerHTML) with no sanitization.
- Authentication or authorization gaps in new endpoints.
- Secrets in code, logs or error messages.
- TOCTOU (time of check, time of use) in security-critical paths.
