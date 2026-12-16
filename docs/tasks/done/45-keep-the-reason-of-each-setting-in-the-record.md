# Keep the reason of each setting in the record

Status: draft
Labels: enhancement
Scope: plugins/rules/, plugins/spec/lib/raspy_spec/spectree.py, plugins/spec/tests/, plugins/spec/docs/spec/SDD.md
Depends on: #42, #43

A record holds values and no reasons. Nobody can read from a record why a project has tier 2 or why its check
is one command and not a different one. The reason is then in a conversation or on a page that is lost, and
the next examination can only say "the record says so".

Build SDD-3.18: the object `reasons` of a record and of each repository of a record.

Acceptance:

- `raspy-project connect PATH --yes` writes one reason for each setting of the new record: the reason of the
  examination row. In a terminal, the owner can type a different reason with each value.
- `raspy-project set NAME tier=2 --reason TEXT --yes` writes the value and the reason. With no reason and no
  terminal, the command stops and the record file stays unchanged.
- A setting that leaves a record takes its reason with it.
- `raspy-project examine` prints the reason of the record for each row with the source `record`, and
  `no reason in the record` where the record gives none.
- `raspy-spec check` accepts a record with the object `reasons` at the two levels. The registry line and the
  check environment file of that record are equal with and without the object.
- The item SRS-PJ-21 and the item SDD-3.18 lose `gap: #45`, and SDD-3.18 names its symbols and its tests. The
  last line of SDD-3.5 of the plugin spec loses its sentence about this task. No other line of the
  specification changes.
- `bin/check` passes.

Specification: SRS-PJ-21 and SDD-3.18 of the plugin rules; SDD-3.5 of the plugin spec.
