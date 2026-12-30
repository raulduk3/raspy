---
name: grill
description: >-
  Interview the owner about a plan, a design or a decision until no open decision remains, then
  hand the result to `intake`. It can also write a questionnaire for a different person. Use for
  /grill, "grill me", "interview me about this plan" or "write a questionnaire for this person".
disable-model-invocation: true
---

# grill

Find each open decision of a plan before the work starts. The owner makes the decisions. You find
the facts. The owner starts this skill by name, so it can ask more than one question.

## Rounds

1. Write the goal in two sentences. Read the specification items and the task files that the plan
   touches (`raspy-spec`, `docs/tasks/`).
2. List the open decisions as a tree. A decision is below the decision that it depends on.
3. Ask each decision whose parent decisions are settled, in one round. Give each question a number
   and your recommended answer. Write each question so that "yes" accepts the recommended answer.
4. Wait for the answers. Then make the next round. Do not ask a question in the same round as a
   question that it depends on.
5. Stop when no open decision remains. Change no file before the owner confirms the summary.

## Facts and words

- Do not ask the owner for a fact that a file, a command or a source can give. Find it. Use a
  subagent for a search that reads many files (the section **Guard the Context Window** of the skill `principles`).
- Compare each statement about the behavior of the code with the code. Tell the owner when they
  differ.
- When a word has two possible meanings in the plan, ask which meaning is correct. Use the word
  list of the project where it has one. Propose a new line for that list. Add it only after a yes.

## Result

Give one summary: each decision with its answer, each fact with its source, and each item that
stays open. This skill writes no specification, no task and no decision record.

- For specification changes and tasks, start the skill `intake` with the summary as its source.
  `intake` gets the acceptance of the owner and writes the records for the tier of the repository.
- For a plan that needs no record, stop after the summary.

## A questionnaire for a different person

Use this part when a different person has the knowledge that the plan needs.

1. Ask the owner two things only: who gets the questionnaire, and what the owner must be able to
   decide after the answers.
2. Write one Markdown file outside the repository. It has these parts in sequence: the purpose, one
   paragraph of context, how to answer (the date, the effort, and that "I do not know" is a good
   answer), the questions, and a last question for what the list did not ask.
3. Put the most important question first. Put one idea in each question. Add one line of reason only
   where a question can be read in two ways.
4. Give the path. Do not send the file.

The method comes from the skills `grilling`, `grill-with-docs` and `to-questionnaire` by Matt Pocock
(MIT). The text is written for this platform.
