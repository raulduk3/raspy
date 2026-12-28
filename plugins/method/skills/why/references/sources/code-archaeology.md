# Code archaeology (git and the repository)

The most trustworthy and most complete source: it is tied to the code.

## What it holds

- Commit history: messages, dates, authors, diffs.
- Pull request descriptions, review comments and discussion (through `gh`, where the repository has a forge).
- Task files in `docs/tasks/` and task or ticket IDs in commit messages.
- Code comments, TODOs, FIXMEs, deprecation notes.
- Decision records (ADRs), CHANGELOG entries, release notes.
- Tests: names and assertions frequently hold the edge case behind a change.
- Files changed in the same commits (co-change).

## How to search

```bash
git log --follow --oneline -- <file>          # full history through renames
git log -S '<exact_string_from_code>' -- <file>   # commits that added or removed this text
git log -G '<regex>' -- <file>                # the same for a pattern
git blame -L <start>,<end> <file>             # author and date of each line
git show <hash>                               # full diff of one commit
git log <old>..<new> -p -- <file>             # commits between two points
```

For each substantive commit, get the pull request context. The `reviews` and `comments` fields hold most of the signal:

```bash
git log -1 --format=%B <hash>
gh pr view <number> --json title,body,author,createdAt,mergedAt,labels,closingIssuesReferences,comments,reviews,files
```

Look for documents in the repository:

```bash
rg -l -i 'architecture.decision' --glob '*.md'             # decision records
rg -n -C2 '(TODO|FIXME|HACK|XXX|NOTE)' <target_file>       # notes near the target
rg -l '<symbol>' --glob '*test*'                           # related tests
```

## Good evidence

- A pull request description that states the problem, not only the change.
- A review thread that compares alternatives.
- A comment near the target line that explains a constraint.
- A test name that shows the edge case, for example `test_handles_edge_case_when_X`.
- A commit message with a task, ticket or incident ID.
- A CHANGELOG entry with the rationale for the user.

## Traps

- **Squash merges.** The commits of the branch are lost. Use the pull request body and comments.
- **Wrong commit messages.** "Small refactor" can hide a behavior change. Read the diff.
- **Copied patterns.** The author possibly copied a pattern. Find the commit where the pattern started and examine that commit.
- **Bot commits.** Dependency bots and automatic backports hold no motivation. Skip them.
- **Code as evidence of intent.** The code is not evidence for why it exists. "The function has the name X" is not a citation.

## What to return

Each commit, pull request or comment that bears on the question, with:

- the exact text, quoted;
- the hash, pull request number or file:line;
- author and date;
- direct (addresses the question explicitly) or circumstantial.
