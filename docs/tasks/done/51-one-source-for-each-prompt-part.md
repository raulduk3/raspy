# Give each prompt part one source and each skill a route

Status: ready
Labels: enhancement, spec
Scope: plugins/rules/, plugins/method/, docs/tasks/
Depends on: 50

The owner decided on 2026-12-27: he starts `/raspy` to find the skill that fits, and the faults of the review of that
day are corrected.

Build:

- `/raspy` names each skill of the platform, and a test fails when a skill has no route.
- `ai-guardrails install` writes the output rule for a client that has no include, from the session entry.
- The install removes the hand-made copy of a part that the block gives.
- The model tiers name the current Claude models.

Done when `bin/check` passes.
