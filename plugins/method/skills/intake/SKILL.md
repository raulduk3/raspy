---
name: intake
description: "Turn a goal, notes, a transcript, an email or the conversation into one goal and a set of small issues on the tracker of the repository. It asks the owner the open decisions first. Use when asked to spec something out, to plan work, to turn a request or a raw record into tasks, or for 'grill me'."
---

# intake

Write what to build as one goal. Then cut it into issues that one agent can each finish alone. An issue
changes the specification of the repository, the code and the tests together.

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

The tracker is the place of the goal and the issues. Find it: the `tracker=` field of the line of
the repository in `~/.config/raspy/repos.conf`, else the line `Issue tracker: <name>` of `AGENTS.md` in the
repository root, else `files`.

- `github`: the goal is one GitHub issue, and each issue is one GitHub issue (`gh issue create`).
- `files`: the goal and each issue are files
  `docs/tasks/<number>-<slug>.md`. The number is the next free number of the folder.

The skill `implement` reads the tier, not this skill.

## 1. The goal

Read the code that the change touches before you write. Where the repository has a specification,
read the items that the change touches (`raspy-spec check` of the plugin `spec` finds and compiles it). Use the words of the
project.

Write these parts:

- **Problem.** What is wrong or absent now, for the person who uses the software.
- **Solution.** What that person can do after the change.
- **User stories.** A numbered list: "As a <person>, I want <feature>, so that <benefit>".
- **Choices.** The modules that change, their interfaces, the data shapes and the choices that the
  owner made. Give no file paths and no code: they become old.
- **Specification.** The items of the specification that change, by identifier, and the new items.
- **Tests.** Which behavior gets a test, and which earlier tests show the form.
- **Out of scope.** What this change does not do.

Show the goal to the owner. Write it to the tracker after the owner says yes. Write no decision record:
the specification and Git hold the result and the reason.

## 2. The issues

1. Cut vertical slices. Each issue goes through each layer that it needs (specification, data, logic,
   interface, tests) and gives one result that a person can see or a check can prove. Do not cut one
   issue for each layer, and do not cut one issue for the specification alone.
2. Mark each issue: an agent can finish it alone, or it needs a person (a decision, an access, a review).
3. Show the list to the owner: title, kind, the issues that block it, the user stories that it covers.
   Ask if the size is correct and if an issue must split or join. Repeat until the owner says yes.
4. Write the issues in the sequence of their dependencies, so that an issue can name its blockers.

An issue has these parts:

```markdown
## Parent

#<the goal>

## What to build

The behavior from start to end, not the layers.

## Specification

The items that this issue changes or adds, by identifier. "None" where the repository has no specification.

## Acceptance criteria

- [ ] One statement that a test or a command proves.

## Blocked by

#<issue>, or "None: can start now".
```

A simple change that the code already makes clear needs one issue and no goal.

The method comes from the skills grilling, to-spec and to-tickets by Matt Pocock (MIT).
