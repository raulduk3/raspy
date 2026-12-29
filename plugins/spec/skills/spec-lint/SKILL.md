---
name: spec-lint
description: >-
  Check a repository's specification (`docs/spec/`) against its conventions before a
  specification change merges: trace comments, status markers that cite an existing task,
  decision or issue, lock markers where used, no people or tools named. Reports findings;
  edits nothing.
disable-model-invocation: true
---

# spec-lint

Read-only. Report each finding as `file:line: problem`; fix nothing unless asked.

Read the mode with `raspy-implement tier <path>`: `spec=single|domains|sections|none`, `decisions=none|frozen|open`
(default `none`).

<!-- spec-names: keep -->
Spec names: the requirements document is the SRS, and the design document is the SDD. A tree
with no SRS file or folder uses the old names: SDD for the requirements and TDD for the design.
Read each tree in its own vocabulary ([docs/spec-names.md](../../docs/spec-names.md)).
<!-- spec-names: end -->

With `decisions=none` or `decisions=frozen`, in each layout: compare the branch with its base.
`git diff --name-status <base>... -- docs/decisions` must print nothing, and the branch adds no
`SPEC-AMENDMENTS.md`. With `decisions=none`, a line with the status `D` (a deletion) is not a finding. A status marker that cites a decision is not a finding when the file is
there; a new citation of a decision is a finding.

## With `spec=domains` or `decisions=frozen`

<!-- spec-names: keep -->
The repository's own checks are the conventions. Do not look for conventions at the top of a
single requirements file (`SRS.md`, old name `SDD.md`); there is none.
<!-- spec-names: end -->

1. Run each check that the repository's `AGENTS.md` names, in its order. For example:
   `bun run spec:index` must leave `docs/spec/index.json` unchanged (`git diff --exit-code
   docs/spec/index.json`), then `bun run spec:check`
   (`python3 scripts/checks/spec-workflow.py check`), then `bun run spec:audit`. Report each line
   that a check prints as a finding. A check that is missing is a finding.
2. With `decisions=frozen`, no `SPEC-AMENDMENTS.md` exists under `docs/spec/`.
3. Each changed task cites current IDs that the index holds. With `decisions=frozen`, a
   `kind: decision` task is a finding.
4. Rules 4 and 6 below apply. Rules 1, 2, 3 and 5 do not apply.

## With `spec=single` and `decisions=none` or `decisions=open`

<!-- spec-names: keep -->
1. Every SRS requirement is a `**XX-nn.**` line followed by its
   `<!-- id: SRS-XX-nn | sdd: ... -->` comment (with `status: ...` in a document of the older form), and every SDD item is a
   `#### SDD-x.y.z` heading followed by its `<!-- id: ... | implements: ... -->` comment, as the
   conventions at the top of `SRS.md` and `SDD.md` state. `sdd:` and `implements:` cite items that
   exist. In a tree with the old names, the files are `SDD.md` and `TDD.md`, the comment is
   `<!-- id: SDD-XX-nn | tdd: ... | status: ... -->`, the link is `tdd:`, and the headings are
   `#### TDD-x.y.z`.
   <!-- spec-names: end -->
2. A trace comment in the standard form has no status, and an item with a known gap has `gap: #N`.
   A document that still has a status field uses `implemented`, `pending:#N` or `deviation:#N`.
   In the two forms `#N` resolves: in a local
   repository (`tracker=files` on its `repos.conf` line) to a file in `docs/tasks/` or `docs/tasks/done/`; in a
   GitHub-backed one to an issue (`gh issue view N`). A `gap` or a `pending` item whose task is done, or whose
   issue is closed, is a finding.
3. Where the specification already uses spec-lock markers, every subsection carries one. A
   specification with none is not a finding.
4. No section names a person, agent, model, session or process history.
5. Every `Describes release:` header matches the current tag or candidate.
6. In a local repository, `raspy-implement tasks <owner/repo> check` reports ok.
