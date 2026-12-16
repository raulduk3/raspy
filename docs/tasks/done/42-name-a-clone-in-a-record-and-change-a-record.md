# Name a clone in a record and change a record with a command

Status: draft
Labels: enhancement
Scope: plugins/rules/
Depends on: #41

Two faults of the record command show when a project has an older clone. First, `connect` refuses a folder only
when a record holds that folder or has its name. A record that holds a different clone of the same repository
(an archive copy, with the old name of the remote) is not found, so the project gets two records or a record
that points to the wrong folder. Second, no verb changes a record: the session brief says "Change a setting with
raspy-project", and a person must edit the JSON file.

Build SDD-3.15: the function that finds a clone of the same repository in the records, the question of
`connect`, and the verb `raspy-project set`.

Acceptance:

- With two clones of one repository and a record for the first, `connect` on the second names the record and
  the two folders, and asks for `move` or `second`. With no terminal and no `--same`, it writes nothing.
- The answer `move` changes the folder and the remote of the record through the code of `set`, and the name
  of the record where the owner gives a new one. The answer `second` writes a record with a different name.
- Where the folder of the record does not exist, the question says so.
- A fork (the same first commit, a different remote) gives the same question and no decision.
- `raspy-project set NAME name=NEW` gives the record file its new name and refuses a name that a record has.
- `raspy-project set NAME tier=2 path=FOLDER --yes` changes these two values, and each other field of the record
  file is equal to its old value. The command prints the old value, the new value and the registry line.
- An unknown key and a value that the registry parser refuses stop the command, and the file stays unchanged.
- The session brief names `raspy-project set` for a change of a setting.
- The items SRS-PJ-13 and SRS-PJ-14 and the item SDD-3.15 lose `gap: #42`, and SDD-3.15 names its symbols
  and its tests. No other line of the specification changes.
- `bin/check` passes.

Specification: SRS-PJ-13, SRS-PJ-14 and SDD-3.15 of the plugin rules.
