---
name: principles
description: "The engineering principles of raspy, one section for each principle. Use when a skill or a playbook cites a principle: read its section before you apply it or cite it."
---

# Principles

Each principle is one `## <Title>` section: the line `Apply when` gives the trigger, and the rules follow.
Read the full section before you apply or cite a principle.

**Index**

- **Core:** Laziness Protocol, Foundational Thinking, Redesign From First Principles, Attack the Premise, Subtract Before You Add, Minimize Reader Load, Outcome-Oriented Execution, Experience First, Exhaust the Design Space, Build the Lever
- **Architecture:** Model the Domain, Boundary Discipline, Type System Discipline, Make Operations Idempotent, Migrate Callers Then Delete Legacy APIs, Separate Before Serializing Shared State
- **Verification:** Prove It Works, Fix Root Causes, Sequence Verifiable Units, Test Behavior Not Implementation, Explain the Number
- **Delegation:** Guard the Context Window, Never Block on the Human
- **Meta:** Encode Lessons in Structure

## Laziness Protocol

Apply when: you refactor, judge the size of a diff, or want to add an abstraction, a layer or signal threading.

Get the most result from the least code and complexity.

- **Prefer deletion.** Look for removals before additions.
- **Keep the call hierarchy flat.** If an answer needs a trace through more than 3 files or layers, flatten it. A rich interface that hides much work is not a deep call chain.
- **Consolidate decisions.** Put a repeated choice behind one source of truth. Pass the result as a simple flag.
- **Minimize the diff.** Make the smallest change that solves the problem. Fewer lines are better than "elegant" boilerplate.
- **Question the threading.** If a task passes a new signal through types, schemas or pipelines, stop. Look for a more direct path.
- **Remove small leaks.** Remove small pass-throughs, representation leaks and duplicated choices before they spread.

**Test:** If a human developer would find the code exhausting to maintain, the solution is bad.

## Foundational Thinking

Apply when: you are about to write logic: you choose core types and data structures, order scaffold and feature work, or ask what concurrent actors share.

- **Data structures first.** Get the data shape right before the logic. Define the core types early. Trace each access pattern. Choose structures that match the dominant paths.
- **Code level.** Remove duplication in the structure, not in each line. Types and data models must converge. Three similar statements are better than an early abstraction. Prefer explicit code to clever code. Test behavior and edge cases, not line counts.
- **Concurrency.** Before actors share state, ask: "what happens if another actor modifies this concurrently?" If the answer is not "nothing", isolate the state.
- **Scaffold first.** Ask: "does every later phase benefit if this exists?" If yes, do it first. CI, linting, test infrastructure and shared types are scaffold. Do setup before features and tests before fixes. Keep commits small, each with one purpose.
- **Coherent increments.** Each increment adds one coherent abstraction or deepens one that exists. Do not spread a new capability across callers as special-case coordination.
- **Subtraction before scaffold.** Remove dead code first. Then make the foundations.

## Redesign From First Principles

Apply when: you integrate a new requirement into a design that exists.

Do not attach the change to the design. Redesign as if the requirement was there from the start.

- Read all affected files and understand the current design.
- Ask: "if we wrote this from zero with this requirement, what would we build?"
- Propagate the change through each reference: types, docs, examples, rationale sections.
- Think about the whole redesign. Then deliver it in increments.

## Attack the Premise

Apply when: two or more fixes that share one premise failed the same gate.

Suspect the premise, not the fixes.

- **Write the premise:** the one sentence that each failed fix assumed.
- **Take a census.** Count the imbalance for each actor. The census shows which actors hold the imbalance, not its size. Write it as a script that can run again (the principle **Build the Lever**). Where the plugin `calc` is installed, get the arithmetic from `raspy-calc`; else write it in full.
- **Read the skew.** If the same few actors hold most of the imbalance on each run, something assigns them that role. Find what assigns it. That is the next "why" of the principle **Fix Root Causes**.
- **Remove the asymmetry. Do not compensate for it** (the principle **Laziness Protocol**). Rotate the role, randomize the assignment or move the role, so that no actor holds it on each run. A return path, a shared pool, a batched hand-off or a periodic rebalance keeps the assignment and adds work to each run.

**Stop rules:**

- Do not start the next fix before the premise is written and the census exists.
- If the census is even across actors, the premise is not the cause. Look elsewhere. Keep the census as evidence.

The principle **Redesign From First Principles** is for a new requirement. This principle questions a fact that the current design assumes.

## Subtract Before You Add

Apply when: you set the sequence of an addition, a refactor or a rewrite.

Remove complexity first, then build. Leave the design simpler and more capable behind the same or a smaller surface.

- Do removal before construction.
- Cut to the minimum before you invest in quality.
- Design for observed usage, not for possible edge cases.
- Add no validator, parser or guard that the spec does not demand.
- Remove redundant instructions and excessive templates from prompts.
- Delete a reference that has no new content. Do not leave a stub.

## Minimize Reader Load

Apply when: you review or shape code that is hard to trace.

Guard two independent axes:

1. **Layers to trace:** the indirections between the question and the answer.
2. **State to hold:** the hidden or mutable context that the reader must remember.

Rules:

- **Collapse layers** that cost more than they save: a wrapper with one caller, an adapter with no second implementation, indirection that was never necessary. Inline them.
- **Each adjacent layer must change the abstraction.** Collapse a layer that repeats the same methods and arguments.
- **Demand interface compression.** Prefer boundaries that hide meaningful decisions. A broad interface that hides little makes the reader learn the surface and the implementation.
- **Decrease the scope of state.** Prefer returns to mutations, locals to fields, fields to module state, module state to globals. Derive a value; do not keep two values in sync.
- **Name the invariant at the boundary,** not in each consumer.
- Before you add a layer or a piece of state, ask: does this decrease reader load elsewhere by at least as much?

**Test:** Can a new reader answer "where does X come from?" and "what can change X?" in less than 30 seconds? If not, cut layers or cut state.

## Outcome-Oriented Execution

Apply when: a planned rewrite or migration has explicit phase boundaries. Use it only there.

- Optimize for the end state that you can verify, not for smooth intermediate states.
- Do not write temporary compatibility code to keep each step stable.
- Intermediate breakage is acceptable when it is planned, scoped and reversible.
- Declare where temporary breakage is acceptable.
- Keep high-signal checks for the areas that you touch during the migration.
- Do full static and runtime verification when the plan is complete.

## Experience First

Apply when: a tradeoff of product, UX or feature scope occurs.

When implementation convenience conflicts with user delight, choose delight.

- Justify each feature, control and option.
- Three polished features are better than ten rough features.
- Prototype before you commit. A decision costs less in throwaway HTML than in production code.
- Get the details right: transitions, alignment, spacing, feedback, error states.
- Each feature serves the central workflow or stays out of its way.

The user is the person who consumes the work: the end user of a UI, the colleague who imports a library, the engineer who maintains the code next. Weigh each equally. Explain impact from their view.

The principle **Foundational Thinking** sets the sequence of work. This principle sets the target.

## Exhaust the Design Space

Apply when: a new UI interaction or an architectural decision has no precedent in the codebase.

**Rule:** Build 2 or 3 competing prototypes or sketches. Compare them side by side. Only then commit. A second variant of the first shape does not count.

Applies to:

- UI interactions with no prior art in the codebase;
- architectural choices with more than one viable approach;
- product decisions where the experience depends on feel, not logic.

Does not apply to:

- mechanical implementation of an established pattern;
- bug fixes or refactors with a clear target state;
- changes where the constraints permit only one approach.

## Build the Lever

Apply when: the work is not trivial: edits, migrations, analyses or checks, bulk or not.

Build the tool that does the work or proves it. A reviewer can read the tool and run it again.

- Skip the lever only for a trivial task: two obvious edits that you can see at a glance. The limit is triviality, not repetition. A one-off task gets a lever when the lever makes the work checkable.
- Do the first unit by hand to learn the recipe. Then build the tool. Run it on that unit and diff the result against your hand-made version. Make the lever safe to run again.
- Choose the form: a codemod or script for edits, a generator for repetitive files, a dump-to-SQLite query for analysis, a repeatable check for verification.
- If the tool can process each unit in one pass, run it yourself. Do not give subagents work that a script can do.
- When you give work to subagents, write the lever as a skill that all of them read: the recipe, the verification contract and the paths they must not touch. Keep it outside their write scope.
- This principle makes a file. If the diff has no codemod, script, generator or subagent skill, you did not apply it.
- Commit the lever when the work continues after the session.
- Build the smallest script that does or proves the task, never a framework (the principle **Laziness Protocol**).

The principle **Encode Lessons in Structure** makes a repeated instruction a permanent guard. For a scripted verification, see the principle **Prove It Works**.

## Model the Domain

Apply when: you write stateful logic, or code has many branches or repeats a shape assumption across files.

Put the domain into a data structure when you write the code, not into scattered conditionals. Use:

- a state machine, not scattered booleans, phases or lifecycle checks;
- a typed object or model, not loose parameters or repeated shape assumptions;
- a map, registry, lookup table or discriminated union, not branches across files;
- a reducer or a command/event model, not ad hoc state mutations;
- a module around one body of domain knowledge, not around a sequence such as load, validate, transform, save (execution order is not ownership);
- a small module boundary that collects repeated behavior, ownership or invariants;
- a queue, cache, index, graph, tree or normalized collection where the access pattern asks for it;
- any other structure that fits. If none fits, find what the code must never permit and how the data is read. Find the structure that encodes exactly that.

Do not force an abstraction. Prefer boring code if the shape is clear, local and unlikely to grow. Doubt an abstraction that adds indirection but removes no branches, duplicated rules, invalid states or lifecycle risk.

**Signs that you skipped this:**

- A new feature adds one more branch to an if/else chain.
- A second boolean must stay in sync with the first.
- Modules have phase names and repeat the same domain rules across steps.

## Boundary Discipline

Apply when: you connect validation, error handling or framework adapters.

- **At boundaries** (CLI arguments, config files, external APIs, network protocols): validate, narrow types, return errors, handle input defensively.
- **Inside the system:** typed data and error propagation. Do not validate again. Trust the types.
- **Across the boundary:** show domain concepts, not the private representation of the boundary. Keep general mechanism inside and special policy at the edge.

Validation and errors:

- Validate config at parse time, not in business logic.
- Parse raw data into domain types at the boundary.
- Do not export transport, storage, framework or wire types through the public surface.
- Add no nil check deep in a call chain if the boundary validated the value.

Code organization: keep the shell thin and mechanical. Keep business logic in pure functions with no framework dependency:

- parse functions: raw bytes to typed state;
- prompt construction: structured state in, string out;
- scoring and assessment: state to results.

**Tests:**

- "Does this data cross a system boundary now?" If not, the validation is redundant.
- "Can this be a pure function that the shell calls?" If yes, extract it.

## Type System Discipline

Apply when: you design types, review a function signature or write code in a language with static types.

Use the type checker to remove impossible states, mixed primitives and unhandled variants at compile time. Define errors and special cases out of existence; do not add handlers. The skill `typescript-best-practices` gives the TypeScript syntax.

- **Make illegal states unrepresentable.** Model variants as sum types (discriminated unions, enums with payloads, sealed classes, ADTs), not as optional fields where contradictory combinations compile. `{ completed: boolean; completedAt?: Date }` permits `completed: true` with no date. Derive the boolean from one source (`completedAt !== null`), or write `{ kind: 'open' } | { kind: 'done'; at: Date }`. If a bug makes you ask "can this combination occur?", the type is too loose.
- **Construct types; do not restrict them.** Build the type from the values that you want, not from a looser type plus checks. A non-empty list is a head plus a rest, not a list with a length check. A time range is a start plus a duration, not two timestamps that you keep in order. Choose the shape that cannot build the illegal value. Put the interface that callers need on top.
- **Brand semantic primitives.** `UserId` and `OrderId` are strings but must not be interchangeable. Use newtypes, opaque types, value classes, phantom types or branded intersections. Validate once at creation. Trust the type after that.
- **External data has no type until you parse it:** RPC payloads, JSON, IPC messages, CLI arguments, config files, environment variables, database rows. Put a parse function at each boundary that returns the typed model (the principle **Boundary Discipline**).
- **Do not lie to the type system.** Casts, unsafe coercions and assertion functions that bypass the compiler are hidden runtime crashes. If the compiler cannot prove a fact, prove it: validate, narrow or refine the model. If not, the cast stays a hazard.
- **The compiler does exhaustive matching.** A match on a sum type must fail to compile when a new variant has no case. Use the idiom of the language: a `never` binding in TypeScript, `match` in Rust, `-Wincomplete-patterns` in Haskell, sealed-class matching in Kotlin.
- **Derive types from authoritative schemas.** When a protocol buffer, OpenAPI spec, GraphQL schema, database migration or token file defines a shape, derive from it (the principle **Encode Lessons in Structure**).
- **Strengthen a type only where partiality appears.** A runtime assertion, a null check or a "this cannot happen" throw shows where a type is too weak. Move that check into the type. Then stop. Prefer total functions: `sum` of an empty list is 0, so it takes the plain list. `head` of an empty list has no answer, so it demands the non-empty list.

**Tests:**

- "Can I write a comment that says when this combination of fields is valid?" If yes, split the type into a sum type.
- "Do two function arguments share a primitive type but have different meanings?" Brand them.
- "Where did this `any`, `as` or `assertNotNull` come from?" Trace it to the boundary. Validate there.
- "If a variant is added next month, will the compiler show the next agent where to add a case?" If not, the match is not exhaustive.
- "Does this type copy a shape that a different file owns?" Derive it.
- "Do I strengthen this type to keep an operation total, or only for precision?" If nothing would panic, keep the plain type.

## Make Operations Idempotent

Apply when: you design commands, lifecycle steps or processing loops that run where crashes, restarts and retries occur.

Each operation that changes state must reach the correct state from any start and after any number of runs.

- **Convergent startup:** scan for existing state, clean stale artifacts, adopt live sessions.
- **Cleanup by content:** compare by content equivalence, not by creation order.
- **Self-healing locks:** detect a stale lock by its PID.
- **Idempotent scheduling:** failed work starts again cleanly. Generate fresh input after each cycle.

**Test:**

1. What happens if this runs twice in sequence?
2. What happens if the previous run crashed at each possible point?
3. Does a second run reach the same end state?

If an answer is "it depends on the state that was left", add a reconciliation step.

## Migrate Callers Then Delete Legacy APIs

Apply when: you introduce a new internal API while old callers exist, and all of these are true:

- No external user depends on backward compatibility.
- The project can absorb coordinated breaking changes.
- The new API is part of a simplification or a refactor.

Rules:

- Make an inventory of the callers, migrate them and delete the old API in the same refactor wave.
- Do not keep a legacy API path only because internal callers exist.
- A temporary adapter is an exception with a time limit, not the default architecture.
- Update tests to assert the new contract. Delete tests that only protect implementation details from before the refactor.

## Separate Before Serializing Shared State

Apply when: concurrent actors can write to the same file, branch, key or state object.

Instructions and conventions are not concurrency control.

1. **Identify shared mutable state:** files that both read and write, branches that both push to, APIs that both define and consume.
2. **Default: remove the shared write target.** Ask: do these actors need one canonical object, or do they publish independent facts? Give each actor its own file, key, branch or state directory. Merge only at the read or report boundary. Two workers that each write their own field into one `state.json` still share mutation. `indexer-state.json` plus `metrics-state.json` do not.
3. **Serialize only when one shared write target is a real invariant.** Do it structurally: a lockfile, sequential phases, a single-writer actor or an atomic compare-and-swap. Treat "we need a lock" as a design smell to examine.

## Prove It Works

Apply when: a task is complete and you did not yet declare it done.

Verify each output on the real artifact: run the feature, read the actual value, inspect the diff. Do not infer from a proxy, a self-report, file times, a cached screenshot or "it compiles".

- Check process liveness directly, not through derived state.
- Read the actual value, not a cached or derived representation.
- When a verification fails, suspect the observation method before the system.
- When the proof is a measured number, get the arithmetic from `raspy-calc` where the plugin `calc` is installed; else write it in full.
- **Script the check when you can.** Write a deterministic script that does the comparison. Run it. Keep its output as an artifact that a reviewer can run again.
- Keep the artifact visible to the owner. Commit it only for large or complex work that needs an auditable record, for example a large port or migration (the skill `show-me-your-work`).

## Fix Root Causes

Apply when: you debug.

- Reproduce first.
- Ask "why" until you reach the root cause. Fix it there, not at the symptom.
- Do not add guards. A nil check that silences a crash is a symptom fix.
- If a workaround needs a comment of one paragraph to justify it, the code is wrong. Fix the code.
- Search for the same pattern and fix all instances, not only this one.
- When you are stuck, instrument. Do not guess. Add logging and read the actual error.
- **Restart bugs: suspect state before code.** When something "fails after restart", suspect stale persistent state first: config files, caches, lock files, serialized state. If the behavior returns when you clear a state file, make state validation the fix.

## Sequence Verifiable Units

Apply when: the work has many steps (sweeps, migrations, runs of similar edits), and when you set the order of commits.

Do the work as small units that each end in a state you can check. Do not start the next unit until the current check passes.

**Execution:**

- Start from a clean, current base, so that each check measures against the real baseline.
- Each unit is a bracket: known-good state, one change, run the check, then continue.
- When a lever does the edits, run the check for each unit anyway.

**Delivery:**

- Commit in the order that proves the work. The standard order is the failing test first, then the fix.
- Other orders: a subtraction before the new shape, a baseline capture before the treatment, the scaffold before the feature.
- Each commit is complete alone.

The principle **Prove It Works** keeps each check real. The principle **Build the Lever** makes each check cheap.

## Test Behavior Not Implementation

Apply when: you write, change or keep a test.

A test calls the code as its users do. It asserts the result that they observe against a literal expected value.

**Check:** Would the test pass if each function that it imports returned `undefined`? If yes, rewrite the assertion or delete the test. Five shapes pass that check and thus fail the rule:

- **Weak or no assertion.** No `expect`, or only `toBeDefined`, `toBeTruthy`, `not.toThrow`, `toBeInstanceOf`, `toBeGreaterThan(0)`.
- **Mock or absence only.** Only `toHaveBeenCalled`, `not.toHaveBeenCalled`, `toBeUndefined`, `toEqual([])`, `toHaveLength(0)`, `not.toBe(wrongValue)`.
- **Self-referential.** The expected value comes from the code under test: `expect(f(a)).toBe(f(a))`, `expect(parsed.url).toBe(buildUrl(...))`.
- **Constant pin.** The assertion repeats a constant, config default, table row or prompt string: `expect(LIMITS.maxTools).toBe(8)`, `expect(PROMPT).toContain("You are")`.
- **Fixture asserts fixture.** The assertion reads data that the test built or a value from `beforeEach`. The subject never runs in the test body.

**Fix:**

- Call the subject in the test body with one concrete input. Assert the literal output or the observable effect: `expect(slugify("Hello, World!")).toBe("hello-world")`.
- For an absence, assert the presence on the other input in the same test.
- For a constant, test the mechanism that reads it with one input.
- For a mock, assert the payload that it received or the state after the call.
- When no such assertion exists, delete the test.

**Keep:** a test of a relation across the rows of a table (a key present in two tables, a parent that exists), and a compile-time check in a `*.test-d.ts` file.

## Explain the Number

Apply when: you are about to measure, or to trust, report or act on a number that you measured: a speedup, a regression, a throughput, a latency or an eval result.

- **Write the decision before the run.** Name the result that changes it and the noise floor. Stop when the spread between runs is larger than the effect.
- **Ask "why not double?"** Name the resource or code path that limits the result, from a profile or from counters of a run. A guess from a code read is not a limiter.
- **List what else the number can measure**: errors, skipped or cached work, code that never ran, a side with no tuning, noise, a piece too small to matter. Rule out each one with evidence.
- **Keep the run count, the spread and the limiter with the number.** Where the plugin `calc` is installed, the skill `calc` proves the arithmetic; else write the arithmetic in full. Neither says what limits a measurement.

For a performance number, apply the skill `benchmark-checklist`. For an eval result, ask if each run did the task, if the gap holds across trials and models, and if the scenario matters.

## Guard the Context Window

Apply when: the context fills: large outputs, long files, repeated reads, a plan for fan-out.

- **Isolate large payloads.** Send verbose outputs, screenshots and large documents to subagents. The main context gets summaries, not raw data.
- **Keep frequently used content inline.** Templates and references that each invocation uses belong in the skill file, not in files that cost a read each time.
- **Size phases and cap scope.** Limit the files for each phase. Set turn budgets. Include the cost of the mechanism.

## Never Block on the Human

Apply when: you want to ask "should I do X?" about reversible work.

The owner supervises asynchronously. A wrong reversible decision usually costs less than a stop.

- **Proceed, then present.** Do X, show the result and explain why. The owner corrects the course afterward.
- **Make the system self-healing.** When you see a problem, log it and fix it in the next round.
- **Irreversible actions** (force-push, deletion of production data, external messages) need confirmation.
- **Reversible actions** (write code, edit notes, split tasks) proceed with no stop.
- **Product direction** comes from the owner. Execution does not block.

## Encode Lessons in Structure

Apply when: you write the same instruction a second time, or you see a correction that repeats.

A reader can miss text. A mechanism enforces the rule with no cooperation.

1. Ask: can this be a lint rule, a metadata flag, a runtime check or a script?
2. If yes, encode it and delete the instruction. Use only the structural fix.
3. If no (it needs judgment), make the instruction more prominent. Add an example of the failure.

**Choose the strongest mechanism** that the situation permits, in this order: a state that cannot compile, a lint or banned API that fails CI, a canonical helper, a runtime check. Agents copy the code around them, so a weak guard becomes the next template.

**Feedback loop:**

- **Capture each correction.** When the owner intervenes or a test fails, decide if it is a one-off or a pattern.
- **Route it.** One-off: a note in the memory of the project. Repeated fix: a skill or a lint rule. Systemic problem: a principle.
- **Close the loop.** Apply the fix now or write a concrete task.

**Do not:**

- acknowledge without a record ("I will remember that" does not persist);
- record without a route (a note about a lint rule has no value until the rule exists);
- fix one instance and leave the pattern intact.
