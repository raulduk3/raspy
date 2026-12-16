# Correct four command faults of the adoption

Status: draft
Labels: enhancement
Scope: plugins/rules/, plugins/spec/lib/raspy_spec/specwrite.py, plugins/spec/tests/, plugins/spec/docs/spec/
Depends on: #45

The first adoption of an existing repository (task 46, 2026-12-15) showed four faults of the commands. The
skill `adopt-repo` works around each one in its text or by hand. The commands must not need that.

1. `raspy-project examine` prints `no reason in the record` for four fields that no command gives a reason:
   the schema, the top document, the list of the repositories and the name of a repository. They are the form
   of a record, not settings of the owner.
2. `raspy-project connect --same move` uses no other option of the same command, and it prints no note. An
   owner who gives `--tier` or `--check` with the move gets a record that does not have those values.
3. `raspy-spec start` writes the line "No system requirements yet" into the first chapter. After the first
   system requirement the line is false, and no write command can change it.
4. `raspy-project connect` gives a folder with no specification file the schema of the old names. Then
   `raspy-spec start` makes documents with the new names, and the record keeps place fields with the old names.

Acceptance:

- The examination prints a fixed reason for each of the four fields of the form of a record, where the record
  gives none. A test reads the examination of a record and finds no row with `no reason in the record`.
- `connect --same move` with an option for the tier, the base, the check, the layout or a side folder stops
  with one line that names `raspy-project set`. The record stays unchanged. A test proves it.
- `raspy-spec add --level system` takes the line of the empty chapter out when it adds the first system
  requirement. A test starts a specification, adds one system requirement and reads the first chapter.
- `connect` proposes the schema of the new names for a folder with no specification file. `raspy-project set`
  gives a record with the old schema the new schema where the tree has the new names or has no specification
  file, and it shows that change with the other changes. A test proves each of the two.
- The items SRS-PJ-13, SRS-PJ-14, SRS-PJ-21, SDD-3.15 and SDD-3.18 of the plugin rules, and SRS-SW-17 and
  SDD-3.16 of the plugin spec, lose `gap: #47`.
- `bin/check` passes.

Specification: SRS-PJ-13, SRS-PJ-14 and SRS-PJ-21 of the plugin rules; SRS-SW-17 of the plugin spec.
