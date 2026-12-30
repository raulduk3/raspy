---
name: spec-lint
description: "Check the specification of a repository before a change merges: the tree compiles, each item has its trace, each gap names an open issue, and no person or tool is named. It reports findings and edits nothing."
---

# spec-lint

Read only. Report each finding as `file:line: problem`. Correct nothing unless the owner asks.

<!-- spec-names: keep -->
Spec names: the requirements document is the SRS, and the design document is the SDD. A tree
with no SRS file or folder uses the old names: SDD for the requirements and TDD for the design.
Read each tree in its own vocabulary ([docs/spec-names.md](../../docs/spec-names.md)).
<!-- spec-names: end -->

1. Run `raspy-spec check <project>`. Each line that it prints is a finding. A repository with no
   project record has no tree: say so and stop.
2. Run each specification check that the `AGENTS.md` of the repository names, in its sequence. A check
   that is absent is a finding.
3. Compare the branch with its base. A change of code or tests with no change of the specification item
   that it implements is a finding, and so is the reverse.
4. An item with a known gap has `gap: #N`, and `#N` is an open issue. A gap whose issue is closed is a
   finding.
5. The branch adds no decision record and no amendment ledger. Git records the reason of a change.
6. No section names a person, an agent, a model, a session or the history of the work.
