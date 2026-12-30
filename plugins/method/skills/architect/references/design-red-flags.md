# Design red flags

Check each candidate before synthesis. A red flag is a reason to revise or reject the shape.

## Shallow module

A large interface that hides little complexity. Measure depth as the capability and policy behind the public surface, relative to the size of that surface. A deep module is not a deep call chain: a call chain spreads knowledge across layers.

Signs:

- Callers coordinate several methods to complete one operation.
- Public options show internal stages or implementation choices.
- A caller who learns the interface must also learn the implementation.

## Information leakage

More than one module depends on the same internal decision (a representation, a policy, a protocol detail), so a change needs coordinated edits.

A public re-export of a transport or wire type is leakage. Parse external data into domain types behind the interface. Keep storage schemas, framework objects and protocol details private.

## Temporal decomposition

The modules follow the execution order, not the knowledge that each owns. Separate load, validate, transform and save stages repeat one representation and its invariants across boundaries.

Group code by domain knowledge and ownership. Methods that run at different times can be in one module when they protect the same decisions.

## Pass-through method

A method that sends the same arguments to another method of the same shape. It adds a layer and hides nothing.

Remove it, or move the responsibility to the module that can complete the operation. Keep it only when it adds policy, adaptation or a different abstraction.
