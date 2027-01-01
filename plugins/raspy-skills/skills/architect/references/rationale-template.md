# Rationale template

The prose that goes with the type sketch. One page. Replace each italic note with content.

## Problem

*One paragraph: the aim, and what makes the shape hard to see. Name each constraint from [Phase A](../SKILL.md#phase-a-ground-the-problem): types to work with, callers that must not break, invariants that cross the boundary.*

## Usage (caller's view)

*Write this first. Show the README or quickstart for the consumer and two or three realistic call sites: what they import, what they call, what comes back. The sketch in [Shape](#shape) comes from this. If the two disagree, change the sketch.*

## Shape

*The recommended architecture. Data structures first, then how data moves through the signatures. Name the decisions that carry the design. State which invariants the types encode, where validation is, and what the system does not do on purpose. State what the public surface hides, what stays visible to callers, and why the interface is not larger. Name the principle behind each decision (for example the principle **Boundary Discipline**); do not restate it.*

## Synthesis decision

*The skill `arena` fills this in: the base candidate and why, what came from each other candidate, what was rejected and why.*

## Tradeoffs accepted

*One bullet for each: "we accept X in exchange for Y." Include each thing that a later reader can mistake for an oversight.*

## Alternatives considered

*Required. At least one concrete different shape, with one line on why it lost. Judge each on the complexity that it shows to callers and the complexity that it hides. One is sufficient when the constraints forced the answer: "this was the only viable shape because...". Do not list variants of one shape or the other runner candidates.*

## Open questions and risks

*What the owner must decide, and risks to know before implementation. Write each as a question.*

## Next implementation step

*One sentence: the first thing to build against the sketch.*
