# Unify the names of the plugin implement and of the model resolver

Status: ready
Labels: enhancement, spec
Scope: plugins/, README.md, .claude-plugin/marketplace.json, docs/tasks/
Depends on: 49

The owner decided on 2026-12-27: the skill `loop` gets the name that Matt Pocock uses, `implement`, and the names
are the same in each place. The command `pstack-model` had the name of a source that raspy no longer copies.

Build:

- The plugin, the skill, the command, the Python package and the scripts named `loop` get the name `implement`:
  `raspy-implement`, `raspy_implement`, `implement.sh`, and the timer `raspy-implement-tidy`.
- The command `pstack-model` is `raspy-model`. Its files are `/etc/raspy/models.md` and `~/.config/raspy/models.md`.
  Its variables are `RASPY_MODELS_SYSTEM` and `RASPY_MODELS`.
- No older name is read. The specification, the documents, the templates and the tests give the new names.
- The skill map and `NOTICE` name the commit of the skills of Matt Pocock that was read on 2026-12-27.
- The name pstack stays only where a text credits the source.

Not changed, because machines and records hold these names: the settings `LOOP_*` and `RASPY_LOOP_*`, the folder
`~/.local/state/raspy/loop`, the part `loop` of a project record, the session type and purpose `loop`, the verb
`raspy-forge loop`, and the noun "the loop" for the cycle that the command runs.

Done when `bin/check` passes and the machine layer names the new commands in the same install.
