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

1. Run `raspy-spec check`, then `raspy-spec form --base <base branch>`, in the repository. They need no
   setup: they find the config file `spec-tree.json`, else the two documents in `docs/spec/`. Each line
   `file:line: problem` is a finding. Exit code 4 says that the folder has no specification: report that
   and stop. Exit code 2 is a problem of the settings: report its lines.
2. Run each specification check that the instructions of the repository name (`AGENTS.md`, `CLAUDE.md` or
   `CONTRIBUTING.md`), in its sequence. A check that they name and that does not exist is a finding. With
   no such file, or with no such check in it, go to step 3.
3. Compare the branch with its base. A change of code or tests with no change of the specification item
   that it implements is a finding, and so is the reverse.
4. An item with a known gap has `gap: #N`, and `#N` is an open issue on the tracker of the repository, or
   an open task file `docs/tasks/<number>-<slug>.md`. A gap whose issue is closed or absent is a finding.
5. The branch adds no decision record and no amendment ledger. Git records the reason of a change.
6. No section names a person, an agent, a model, a session or the history of the work.
