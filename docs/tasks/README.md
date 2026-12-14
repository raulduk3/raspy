# Tasks

The planned work of this repository is here, one file for each task, on `main`. A task file is the whole
request: the person or the tool that takes it reads this file, the specification items that it cites, and
nothing else.

## A task file

`docs/tasks/<N>-<short-name>.md`, where `<N>` is a number that no other task uses:

```markdown
# Title of the task

Status: draft
Labels: enhancement
Scope: plugins/rules/
Depends on: none

What is true now, what to build and why, the acceptance criteria, and the specification items.
```

- `Status:` is `draft` while the owner has not accepted the task, and `ready` when it can start.
- `Labels:` is optional: `enhancement`, `documentation` or `spec`. Only a task with the label `spec` changes
  the text of a specification.
- `Scope:` lists the path prefixes that the change can touch, with commas. Tasks that run at the same time
  have scopes that do not overlap.
- `Depends on:` is `none` or a list such as `#41, #42`. A task starts only after those are done.

A `gap: #N` field in a specification of a plugin cites the task `<N>` of this folder.

## Numbers

The numbers start at 41. The numbers below 41 are tasks from the time before the plugins had this repository,
and this folder does not hold them.

## Done

When the change of a task is on `main`, its file moves to `docs/tasks/done/`.
