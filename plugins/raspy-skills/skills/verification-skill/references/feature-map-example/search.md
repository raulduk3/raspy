# Search notes

A user finds notes by title or body text, opens a result, and sees the difference between no matches and a search that is not available.

## Sub-features

- `search-open` opens search from each browser entry point.
- `search-match` returns title and body matches and changes no note data.
- `search-open-result` opens a result in the note editor.
- `search-empty` shows an empty state for a query with no matches.
- `search-clear` removes the query and shows the recent notes again.
- `search-cli` returns the same notes from the terminal.

## How to get to it (user POV)

- Select the `Search` button in the browser toolbar.
- Press `/` in the browser while the focus is not in an editable field.
- Run `notes search <query>` in a terminal.

## Driving it with control-notes

Preconditions:

- `control-notes doctor` reports the expected URL and data folder.
- The data folder has `Quarterly plan` with the body text `Draft budget`.

- **Toolbar entry.** Run `control-notes browser click --role button --name "Search"`. A dialog `Search notes` appears with the focus in its searchbox.
- **Keyboard entry.** Close the dialog. Run `control-notes browser press --key "/"`. The same dialog appears and the page gets no slash.
- **Title match.** Run `control-notes browser fill --role searchbox --name "Search notes" --value "quarterly"`. The list `Search results` has `Quarterly plan` and not `Grocery list`.
- **Body match.** Fill the searchbox with `budget`. `Quarterly plan` stays, with an excerpt of the body.
- **Open result.** Run `control-notes browser click --role link --name "Quarterly plan"`. The dialog closes and the editor heading is `Quarterly plan`.
- **Empty state.** Open search again and fill the searchbox with `volcano`. A status `No matching notes` appears.
- **Clear query.** Run `control-notes browser click --role button --name "Clear search"`. The searchbox is empty and the region `Recent notes` replaces the list.
- **CLI match and miss.** Run `control-notes cli -- notes search "quarterly" --format json`: exit code `0`, one object with the title `Quarterly plan`. With `"volcano"`: exit code `0`, stdout `[]`.
- **Proof.** Run `control-notes browser snapshot --aria --path artifacts/search/results.aria.txt` and `control-notes browser screenshot --path artifacts/search/results.png`. The two artifacts show Notes, the query and `Quarterly plan`.

## Gotchas

- `/` in the editor or the searchbox types text and opens no search.
- Results come after a short debounce. Wait for the list or the empty status, not for a fixed time.
- Archived notes are not in the results unless the user enables `Include archived`.
- The CLI prints text for people by default. Use `--format json` for stable assertions.
- A result that you open changes the browser state. Open search again before the next query.
