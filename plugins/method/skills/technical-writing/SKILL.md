---
name: technical-writing
description: "A standard for technical text in four layers: Diátaxis mode, Google developer style, STE instruction rules and Global English syntax. Use to write or review documents, RFCs, readmes, pull request descriptions and commit messages."
disable-model-invocation: true
---

# Technical writing

Write text that a tired engineer understands on the first read. Apply all four layers below. Three rules are above the layers:

- **Cut each word that does no work.** "In order to" is "to".
- **Use the short, usual word.** "Use", not "utilize". A long word must give precision.
- **If a rule makes a sentence worse, correct the sentence a different way or do not change it.**

Write the real symbol, file, flag or command name, not a synonym or a description.

Do not invent jargon. Use the words that a developer says: "a budget that only decreases", not "ratchet". A named pattern is correct when the document defines it at first use. Propose a new jargon word and its replacement in your reply, as a diff to the abstract metaphor rule of the skill `unslop`. Do not edit that skill.

## Vary the rhythm

- Mix sentence lengths. A short sentence makes a point. A longer sentence carries a fact with its condition or its result.
- Split a sentence that has two thoughts. Keep a long sentence that has one.
- In an explanation, say what you conclude from the trade-offs. Do not only list them.
- Be specific: "a column rename fails the build", not "schema changes can cause issues".

## Select the mode first (Diátaxis)

One document has one mode. Two questions select it: does the content serve action or understanding, and does it serve learning or work?

| | Learning | Work |
| --- | --- | --- |
| Action | tutorial | how-to |
| Understanding | explanation | reference |

Apply the questions to a full document or to one sentence.

- **Tutorial: learn by doing.** Start with what the learner will build, not what they will "learn". Each step gives a visible result, early and often. Say what they will see: the output, the changed prompt, the log line. Keep explanation to one clause and a link. Write as "we", in commands: "First, do x. Now, do y."
- **How-to: steps to a goal.** Solve a problem of a person, not an operation of the machine. Assume competence. Write actions only, and link to background. Permit forks: "If you want x, do y." Name the guide by the task: "How to calibrate the radar array", not "Radar array calibration".
- **Reference: facts to find.** Describe only: no instruction, no persuasion, no opinion. Be dry, complete and sure. State facts, options, limits and errors with no hedge. Use the structure of the thing described. Generate from code where possible.
- **Explanation: understanding and why.** One bounded topic that a person can read away from the product. Each title accepts "About..." before it. Answer a real why question. Give context: design decisions, history, constraints, alternatives. Opinion is permitted only here.

Do not mix modes. Split and link.

Source: diataxis.fr.

## Write sentences to the reader (Google developer style)

- Address the reader as "you", in the present tense. Use "will" only for a later event.
- Say who does what: "the compiler checks", not "is checked".
- Write instructions as commands: "Click Submit." State facts plainly. Never "should be done".
- Put the condition before the instruction: "To delete the document, click Delete."
- Put the usual case first, then the exceptions.
- No buzzwords, no figurative language, no "please" in instructions. Never "simply", "easy" or "quickly" in a procedure.
- Do not announce future features ("we will soon support..."). Do not start consecutive sentences with the same phrase.
- Make link text say where the link goes: the page title or a short description, never "click here". Prefer one sentence of context on the page to a link away from it.
- A heading carries the point, not only the topic ("Pick the mode first", not "Modes"). Sentence case. A task heading is a bare verb phrase ("Create an instance"). A concept heading is a noun phrase. One h1 on a page, no skipped levels.
- Numbered lists for sequences, bullets for all other lists. Introduce a list with a full sentence. Keep items parallel.
- Code in code font. UI elements in bold. Serial commas. No "etc.": say first that a list is partial.

Source: developers.google.com/style.

## One statement at a time (STE rules)

- One instruction in each sentence. One thought in each other sentence.
- Split an instruction of more than about 20 words and other sentences of more than about 25.
- Put the warning or the condition before its step: "If hot oil touches your skin, injuries can occur."
- Keep "the" and "a": "Remove backup file" has two meanings.
- Give each word one meaning, and each action one word: "start", not "start" here and "initiate" there.
- Write procedures as direct commands, never as narration or in the passive: "Install the component", not "the component must be installed".
- Avoid "-ing" words where possible.

Source: asd-ste100.org (Issue 9, 2025).

## No sentence with two meanings (Global English)

- Keep "only" and "not" next to the word that they change: "only fails on growth" and "fails only on growth" are different.
- Split long noun strings: "the proto import budget check script" becomes "the script that checks the proto-import budget".
- Make each "it", "they" and "this" point at one obvious thing. Repeat the noun when in doubt. Never point "this" or "which" at a full clause.
- Do not drop verbs: "Phase 1 moves the converters and Phase 2 the runtime" leaves Phase 2 with no verb.
- Keep the small words that show structure: "Ensure that the switch is off". Never trade clarity for word count.
- Repeat the article in a series when the items are two things: "the client and the host".
- When "and" or "or" can group two ways, say which parts it joins. Use "both...and", "either...or" and "if...then".
- Use periods, not semicolons. Replace an em dash with a new sentence.
- Make text in parentheses a full grammatical unit or its own sentence. Never write a plural with "(s)".
- No slashes: write "a, b, or both", not "a/b" or "and/or".
- Give each thing one name in all places. Do not change the words of a sentence that did not change.
- No idioms, colloquial words, Latin abbreviations or metaphors.

Source: Kohl, The Global English Style Guide (SAS Press).

## Voice and repository rules

- Apply the skill `unslop` to each document that this skill changes.
- Pull request descriptions and commit messages are text too. Each layer applies except Diátaxis. A pull request body is a briefing that a reviewer reads in less than one minute. Link swarm logs, SHA lists and metric tables. Do not paste them.
- Product UI strings are not documentation. Use the copy guidelines of the product.
- Indent code snippets with tabs. Write real paths and real symbols. Make each count or tree claim true at its commit, and include the command that generates it.

## Example

Before:

> Configuration of the proto import ratchet budget script parameters is performed via budget.json. Note that it's important to remember that running with --write, which updates the committed budget to reflect the current count, should only be done when lowering it. If exceeded, CI fails.

After:

> `budget.mjs` reads the committed budget from `budget.json` and counts the files that import protos. If the count exceeds the budget, CI fails. Run `budget.mjs --write` only to lower the budget.
