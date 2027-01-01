# Create a note

A user saves a note with a title from the browser or the CLI, cancels a draft, and sees the saved note in a second view.

## Sub-features

- `create-open` opens an empty editor from each browser entry point.
- `create-save` stores a title and a body.
- `create-cancel` discards a browser draft.
- `create-cli` creates the same note from the terminal.

## How to get to it (user POV)

- Select the `New note` button in the browser toolbar.
- Press `n` in the browser while the focus is not in an editable field.
- Run `notes create --title <title> --body <body>` in a terminal.

## Driving it with control-notes

Preconditions:

- `control-notes doctor` reports the expected URL and the disposable data folder.
- No note has the title `Release checklist`.

- **Open editor.** Run `control-notes browser click --role button --name "New note"`. A form `Note editor` appears with the focus in the `Title` textbox.
- **Enter content.** Run `control-notes browser fill --role textbox --name "Title" --value "Release checklist"`, then the same for `Body` with `"Tag and publish"`. The `Save note` button becomes enabled.
- **Save note.** Run `control-notes browser click --role button --name "Save note"`. A status `Note saved` appears and the heading is `Release checklist`.
- **Confirm persistence.** Run `control-notes browser click --role link --name "All notes"`, then click the link `Release checklist`. The editor shows the two saved values.
- **Cancel draft.** Click `New note`, fill `Title` with `Discard me`, click the button `Cancel`. The note list has no `Discard me` link.
- **CLI entry.** Run `control-notes cli -- notes create --title "CLI note" --body "Created from terminal" --format json`. The exit code is `0` and stdout has the new note ID and title.
- **Proof.** Run `control-notes browser snapshot --aria --path artifacts/create-note/list.aria.txt` and `control-notes browser screenshot --path artifacts/create-note/list.png`. The artifacts show `Release checklist` and `CLI note`.

## Gotchas

- `n` in a textbox types the character and opens no editor.
- Save trims the title. Assert the rendered title, not the input value.
- A save status alone is not proof. Open the note again from the list.
- Remove `Release checklist` and `CLI note` in cleanup. Keep their proof artifacts.
