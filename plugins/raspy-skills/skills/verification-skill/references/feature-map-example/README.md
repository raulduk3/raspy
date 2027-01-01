# Notes verification map

This folder is the source for verification of the user behavior of Notes. Read this index before you drive the app. Then use the file of the feature as the recipe.

## Baseline preconditions

- Start Notes at `http://127.0.0.1:4173` with `NOTES_DATA_DIR=$SCRATCH/notes-verify-$RUN_ID`, so that parallel runs share no state.
- Seed the notes `Quarterly plan` and `Grocery list`.
- Put `control-notes` and the `notes` CLI on `PATH`.
- Run `control-notes doctor`. Require the expected URL, data folder and build revision.
- Never drive an instance that this run did not start.

## Driving conventions

- Start each recipe from the baseline state unless its preconditions say otherwise.
- Prefer ARIA roles and accessible names to CSS selectors or DOM position.
- Run each command as written. Do not change quoted names and flags.
- Browser actions: `control-notes browser`. Terminal actions: `control-notes cli -- <command>`.
- Restore the seed data after a mutation. Do not remove proof artifacts in cleanup.

## Proof and skip reports

- Record the user action and the state that results, not only the last screen.
- UI proof: an ARIA snapshot and a screenshot that shows the app identity.
- CLI proof: the command, stdout, stderr and exit code.
- Mutation proof: a read-only second view of the stored value.
- Record the feature ID and the entry point with each artifact.
- Report a path that you cannot reach with the command tried and the precondition not met.
- Do not report a skipped entry point as verified through a different path.

## Feature file contract

Each feature file starts with an H1 title and one paragraph about the behavior that the user sees. Then it has four H2 sections in this sequence:

1. `Sub-features`: short IDs, one line for each behavior.
2. `How to get to it (user POV)`: each user entry point.
3. `Driving it with <harness>`: `Preconditions:`, then labeled bullets. Each bullet has a user action, an exact command and a result that you can observe.
4. `Gotchas`: traps that waste or invalidate a run.

Write no implementation details. Name only user paths, stable handles, necessary state, commands and proof.

## Features

- [Create a note](./create-note.md): browser and CLI creation, cancel, persistence, cleanup.
- [Search notes](./search.md): toolbar, keyboard and CLI search; match, empty and clear states.
