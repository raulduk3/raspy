# Start a specification with raspy-spec

Status: draft
Labels: enhancement
Scope: plugins/spec/, plugins/loop/tests/, plugins/loop/templates/docs/spec/
Depends on: none

No command of `raspy-spec` makes a document, a system requirement or a section. `add` needs a section that
exists. So the first lines of each specification are written by hand, and where the control is on, the guard
refuses that hand edit. A project that comes into the platform with no specification cannot get one through
the commands.

Build SDD-3.16: the command `raspy-spec start`, the level `system` of `add`, and `add` for a new section.

Acceptance:

- In an empty repository, `raspy-spec start --layout single` writes `docs/spec/SRS.md` and `docs/spec/SDD.md`,
  and `raspy-spec check --layout single` reports no fault for them.
- With a record that names a side folder, the two files are in the side folder and the checkout gets no file.
- A document that exists stops the command, and no file changes.
- `add --level system` adds one system requirement with the next free number of its area. `add` with a new
  section adds the section with its one owner. Then `add --level requirement` adds the first item of that
  section, and the tree compiles with no fault.
- A section name or an area code that the document holds stops the command.
- The commit hook accepts the files that these commands wrote, where the control is on.
- One test of the plugin loop compares the empty documents of its templates with the two files of the plugin
  spec. Change the template text only where that test needs it.
- The items SRS-SW-16 and SRS-SW-17 and the item SDD-3.16 lose `gap: #43`, and SDD-3.16 names its symbols
  and its tests. No other line of the specification changes.
- `bin/check` passes.

Specification: SRS-SW-16, SRS-SW-17, the changed Limits line of SRS-SW-02, and SDD-3.16 of the plugin spec.
