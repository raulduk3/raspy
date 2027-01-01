# Review triage

Use this reference for the findings of an automated review: review comments of the Git host, or a review command of the client (for example `/code-review`). Not each finding needs a code change.

## Decision

Classify each finding before you act.

| Class | When | Action |
| --- | --- | --- |
| `fix` | The finding names a plausible fault in correctness, security, privacy, data loss, auth, billing, migration, idempotency, a race or shipped behavior. | Fix it on the goal branch in a new commit. Reply with the commit SHA. Resolve the thread. |
| `dismiss` | The finding matches a low-risk pattern below, and the code or the context proves that no change is necessary. | Reply with a short concrete reason. Resolve the thread. |
| `ask` | The finding is new, high-severity, ambiguous, or about security, privacy or data. | Ask the owner. Do not guess. |

When in doubt, ask. Where the review has no thread, write the class and the reason of each finding in the reply.

## Ask by default

Do not dismiss these, even if an earlier change dismissed one:

- Security, privacy, auth, billing, data retention, training data and permission boundaries.
- High severity.
- Migration, schema, idempotency, concurrency and behavior across systems.
- A finding with a small fix that decreases risk and keeps the product intent.

A person who dismissed a security or data-flow finding decided for one change. That is not a pattern.

## Dismiss patterns

Confidence: `candidate` has one or two examples; `recurring` has many real dismissals; `strong` is narrow, verified many times and low-risk.

| Pattern | Confidence | Dismiss when | Do not dismiss when |
| --- | --- | --- | --- |
| Intended visual change | candidate | The description, screenshots or adjacent code make the visual change explicit. The finding only says that a shared visual default changed. | The finding is about accessibility, focus visibility, keyboard navigation, color contrast or a component API contract that the change did not intend to change. |
| Use that the review cannot see | candidate | The finding says that a symbol or file is unused. A later commit or a different task of the same goal uses it, and you verified the use in the diff. | The symbol is public API, or you cannot verify the use. |
| Temporary duplication for a parallel path | candidate | The change duplicates a small quantity of code on purpose, parallel to an old path that will be deleted or replaced. | The duplicated code changes security, billing, data access or API behavior, or a shared abstraction decreases risk. |
| An existing invariant covers the finding | candidate | A shared component, framework contract, type invariant or single source of truth guarantees the property, visibly in the diff or in adjacent code. | The invariant is assumed and not enforced, depends on timing, or crosses async or state boundaries where values can diverge. |
| Follow-up that the owner declared | candidate | The owner says that the issue is a known follow-up. The change does not make the behavior worse. The area is not high-risk. | The agent works without owner input, the issue is product behavior of medium or high severity, or the delay merges a new regression. |
| Withdrawn finding or explicit false positive | recurring | The finding or a later reply of the reviewer says that it is withdrawn, compliant or a false positive, and you verified the related rule locally. | The only evidence is a person who says "false positive" on a high-risk issue with no explanation. |
| Stale security finding that a later commit fixed | candidate | The finding says that an authorization or validation call is missing. The tip of the branch has that exact gate, with tests. | The cited helper does nothing for the principal in question, the check runs after the side effect that it guards, or no test covers the principal. |
| A wider error condition hides the real error | candidate | The finding asks to change a narrow error condition (one `errno`, error code or status class) into a catch-all, and the narrow condition encodes a real difference. Example: a fallback on `ENOENT` means "the binary is not installed", not "the command failed". | The narrow condition misses a case of the same category (for example `EACCES`), the unhandled path loses data or leaves partial state, or the retry is idempotent and still shows the first error. |

## Fix patterns

- **Manual copy of native browser behavior** (candidate). Fix by default. This applies where a diff replaces native behavior with a manual equivalent: sticky position by JS clones, scroll by forwarded wheel or touch events, occlusion by masks or clip-path.
- **A claim of contract-test drift** (candidate). A test pins protocol or documentation text, and the finding says that the test and the text disagree. Run the test on the tip of the branch before you classify. A failed run confirms the claim. A passed run is the concrete reason for the dismissal. Do not dismiss because earlier passes were fixed: earlier fixes edit the pinned text, and that causes the drift.

## New patterns

Add a pattern during or after a triage when it is useful for other changes. Add one table row, or one bullet for a fix pattern. Start it as `candidate`. Include the signal (phrases or code context) and the source. Increase the confidence after many changes confirm the pattern.
