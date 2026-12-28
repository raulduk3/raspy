---
name: tdd
description: "Fix a bug test-first: write a regression test that fails, then make it pass. Use only when the owner asks for TDD, a failing test or a regression test, or when the bug has an obvious, low-cost local test."
disable-model-invocation: true
---

# TDD bug fix

Make the bug executable before you change production code: one focused regression test that fails before the fix and passes after it.

## Steps

1. **Understand the bug.** Find the intended behavior, the current behavior, the affected path and the smallest reproduction.
2. **Select the narrowest check.** Prefer the nearest test type that the code path already uses. If no practical test path is obvious, do not build one.
3. **Red.** Write the smallest test that catches the bug. It states the intended behavior, not the current implementation (the principle **Test Behavior Not Implementation**).
4. **Red gate.** Run the test before the fix. It must fail for the intended reason. If not, correct the test or the reproduction before you edit the implementation.
5. **Green.** Make the smallest production change that gives the intended behavior. Keep the contracts of nearby code.
6. **Green gate.** Run the test again. It must pass.

## When a failing test is not practical

Do not force a test that needs a broad harness, brittle mocks, slow end-to-end infrastructure, production-only state, unclear reproduction steps or large changes to unrelated fixtures. Use the nearest executable check: a targeted script, a reproduction command, browser automation, a snapshot comparison, a log assertion or a focused integration check.

No new test is better than a bad test. A bad test tests mostly mocks, states implementation details, depends on timing or unrelated global state, needs expensive infrastructure for a small fix, or has no use after it proves the fix.

## Rules

- Do not change a test to agree with a wrong implementation.
- Weaken an assertion only if the expected behavior changed and the reason is clear.
- Keep the test on the bug: no broad fixture changes, no unrelated coverage.
- Make a test for a flaky bug deterministic where possible. Record the signal that it holds.
- If the bug shows a class of failures, finish the focused test first. Then consider the sibling cases.

## Reply

- The check that failed before the fix, and its failure.
- The run that passed after the fix, and each nearby check.
- If you showed no failure before the fix: the reason and the check that you used.
