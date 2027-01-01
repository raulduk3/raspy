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
repository root, else `private` at tier 3 and `files` at each other tier.

- `github`: the goal is one GitHub issue, and each issue is one GitHub issue (`gh issue create`).
- `files`: the goal and each issue are files
  `docs/tasks/<number>-<slug>.md`. The number is the next free number of the folder.
- `private`: the same files in `~/.local/state/raspy/tasks/<owner>-<repository>/`. A project of other people gets no
  file and no issue of your plan. See "An issue for a project of other people".

The tracker is the plan, and it holds the state of the work. A goal is an issue that tracks its issues. Write no
plan file and no phases. A goal that is too large for one branch splits into goals, and the field "Parent" of each
names the larger goal.

The skill `implement` reads the tier, not this skill.

### An issue for a project of other people

A bug report, a feature request or a question for the maintainers goes on the public tracker of the project. Write it
only when the owner asks for it. It is not a part of your plan, and it names no private file.

1. Search the open and the closed issues for the same subject. When one exists, show it to the owner and stop.
2. Use the issue template and the contribution rules of the project.
3. Send a security fault through the private report channel of the project, never as a public issue. With no such
   channel, ask the owner.
4. Show the title and the text to the owner. Create the issue after the yes.
5. Write the number of the issue into the private goal, where one exists. The pull request links to that number.

## 1. The goal

Read the code that the change touches before you write. Where the repository has a specification,
read the items that the change touches (`raspy-spec check` of the plugin `spec` finds and compiles it). Use the words of the
project.

Write these parts:

- **Problem.** What is wrong or absent now, for the person who uses the software.
- **Solution.** What that person can do after the change.
- **User stories.** A numbered list: "As a <person>, I want <feature>, so that <benefit>".
- **Choices.** The modules that change, their interfaces, the data shapes and the choices that the
  owner made. Also each open question that a prototype answered, with its evidence, and each alternative that
  lost, with the reason. Give no file paths of the code and no code: they become old.
- **Specification.** The items of the specification that change, by identifier, and the new items.
- **Tests.** Which behavior gets a test, and which earlier tests show the form.
- **Out of scope.** What this change does not do.
- **Issues.** The list of the issues of this goal, added when they exist. A larger goal lists its goals.
- **Parent.** The larger goal, only where one exists.

Show the goal to the owner. Write it to the tracker after the owner says yes. Write no decision record:
the specification and Git hold the result and the reason.

## 2. The issues

1. Cut vertical slices. Each issue goes through each layer that it needs (specification, data, logic,
   interface, tests) and gives one result that a person can see or a check can prove. Do not cut one
   issue for each layer, and do not cut one issue for the specification alone.
2. Mark each issue: an agent can finish it alone, or it needs a person (a decision, an access, a review).
3. Show the list to the owner: title, kind, the issues that block it, the user stories that it covers.
   Ask if the size is correct and if an issue must split or join. Repeat until the owner says yes.
4. Write the issues in the sequence of their dependencies, so that an issue can name its blockers. Then add
   each issue to the list of the goal.
5. Give each acceptance criterion the command or the observation that proves it. A change that a person sees or
   uses needs a proof on the real surface (the application, the terminal, the browser). Tests alone do not prove it.

An issue has these parts:

```markdown
## Parent

#<the goal>

## What to build

The behavior from start to end, not the layers.

## Specification

The items that this issue changes or adds, by identifier. "None" where the repository has no specification.

## Acceptance criteria

- [ ] One statement, and the command or the observation that proves it.

## Blocked by

#<issue>, or "None: can start now".

## Status

open, done, or blocked with the reason. An agent can finish it alone, or it needs a person: <for what>.
```

On GitHub, a closed issue is done, and the section holds only the reason and the need for a person.

A simple change that the code already makes clear needs one issue and no goal.

The method comes from the skills grilling, to-spec and to-tickets by Matt Pocock (MIT).
