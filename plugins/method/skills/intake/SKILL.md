---
name: intake
description: "Turn a goal, notes, a transcript, an email or the conversation into one specification and a set of small tickets on the tracker of the repository. It asks the owner the open decisions first. Use when asked to spec something out, to plan work, to turn a request or a raw record into tasks, or for 'grill me'."
---

# intake

Write what to build as one specification. Then cut it into tickets that one agent can each finish alone.

## Open decisions

Find each open decision before you write. The owner makes the decisions. You find the facts.

1. Write the goal in two sentences. For a raw record (a transcript, an email, notes), keep only the
   statements that are work, and write no quote and no name of a private person.
2. List the open decisions as a tree. A decision is below the decision that it depends on.
3. Ask one question at a time, from the top of the tree. Give your recommended answer with each
   question. Write the question so that "yes" accepts the recommended answer.
4. Do not ask for a fact that the code, a command or a source can give. Find it.
5. Compare each statement about the behavior of the code with the code. Tell the owner when they differ.
6. When a word has two possible meanings, ask which meaning is correct.
7. Stop when no open decision remains.

## The tracker

Read the tier and the tracker of the repository from its line in `~/.config/raspy/repos.conf`.

- `tracker=github`: the specification is one GitHub issue, and each ticket is one issue (`gh issue create`).
- `tracker=files`, or a repository with no line: the specification is `docs/spec/<slug>.md`, and each
  ticket is `docs/tickets/<number>-<slug>.md`.

## 1. The specification

Read the code that the change touches before you write. Use the words of the project.

Write these parts:

- **Problem.** What is wrong or absent now, for the person who uses the software.
- **Solution.** What that person can do after the change.
- **User stories.** A numbered list: "As a <person>, I want <feature>, so that <benefit>".
- **Decisions.** The modules that change, their interfaces, the data shapes and the choices that the
  owner made. Give no file paths and no code: they become old.
- **Tests.** Which behavior gets a test, and which earlier tests show the form.
- **Out of scope.** What this change does not do.

Show the specification to the owner. Write it to the tracker after the owner says yes.

## 2. The tickets

1. Cut vertical slices. Each ticket goes through each layer that it needs (data, logic, interface,
   tests) and gives one result that a person can see or a check can prove. Do not cut one ticket for
   each layer.
2. Mark each ticket: an agent can finish it alone, or it needs a person (a decision, an access, a review).
3. Show the list to the owner: title, kind, the tickets that block it, the user stories that it covers.
   Ask if the size is correct and if a ticket must split or join. Repeat until the owner says yes.
4. Write the tickets in the sequence of their dependencies, so that a ticket can name its blockers.

A ticket has these parts:

```markdown
## Parent

#<the specification>

## What to build

The behavior from start to end, not the layers.

## Acceptance criteria

- [ ] One statement that a test or a command proves.

## Blocked by

#<ticket>, or "None: can start now".
```

A simple change that the code already makes clear needs one ticket and no specification.

The method comes from the skills grilling, to-spec and to-tickets by Matt Pocock (MIT).
