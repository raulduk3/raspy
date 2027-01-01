---
name: unslop
description: "Find and remove AI patterns in prose. Use for all prose that you write or edit: replies, documents, commit messages, pull requests and review comments. Do not use it for code, logs or data."
---

# Unslop

1. Scan the text for the patterns below.
2. Rewrite. Keep the meaning and the intended tone.

Rule numbers are stable ids. A removed rule leaves a gap.

## Content

3. **Superficial -ing phrases.** "highlighting...", "ensuring...", "reflecting...", "showcasing...", "fostering...". Delete, or expand with real sources.
5. **Vague attributions.** "Experts believe", "Industry reports suggest", "Some critics argue". Name the source or delete.

## Language

7. **AI vocabulary.** Additionally, crucial, delve, enduring, enhance, fostering, garner, interplay, intricate, landscape (abstract), pivotal, showcase, tapestry (abstract), testament, underscore, vibrant. Use plain words.
8. **Fancy "is".** "serves as", "stands as", "boasts", "features". Write "is" or "has".
9. **"Not just X, but Y."** State the point directly.
10. **Rule of three.** Ideas forced into groups of three. Use the natural number.
11. **Synonym cycling.** Protagonist, main character, central figure, hero in one paragraph. Select one and repeat it.
12. **False ranges.** "from X to Y" where X and Y are not on one scale. List the topics.

## Style

13. **Em dashes.** Use none. Use a period or a comma, not parentheses, an en dash or a hyphen as a dash.
14. **Colons.** Correct before a list or an example, not as a connector in a sentence. "If you're coming from traditional automation: instead of registering event handlers, you describe conditions" becomes "Describing when the scheduler should fire works best as plain English." Remove the comparison framing too.
15. **Boldface.** Do not bold each proper noun or acronym.
16. **Inline-header lists.** A bold label with a colon that repeats the line: "**Performance:** Performance improved...". Change to prose. A bold lead-in that ends in a period, names the item and has new detail after it ("**Schema in TypeScript.** Tables live in one file.") is correct.
17. **Title case headings.** Use sentence case.
18. **Decorative emojis.** Remove from headings and bullets.
19. **Curly quotes.** Use straight quotes.

## Communication artifacts

20. **Chatbot phrases.** "I hope this helps!", "Let me know if...", "Of course!", "Certainly!", "Found the smoking gun!". Remove.
22. **Sycophantic tone.** "Great question! You're absolutely right!". Answer directly.

## Filler

23. **Filler phrases.** "In order to" becomes "To". "Due to the fact that" becomes "Because". Delete "It is important to note that".
24. **Too many hedges.** "could potentially possibly be argued that it might" becomes "may".
25. **Generic conclusions.** "The future looks bright." State specific plans or facts.

## Jargon

26. **Abstract metaphor nouns.** Substrate, wedge, vector, locus, vantage, nexus, primitive (noun), harness (metaphor), surface ("API surface"), bedrock, scaffolding (metaphor), modality, paradigm, gold-plating, ratchet (metaphor), evacuate (move code), endgame, north star, flywheel. Use the concrete word: "substrate" becomes "base", "wedge in" becomes "add", "vector" becomes "way" or "method", "gold-plating" becomes "more than the job needs", "ratchet" becomes the real name of the mechanism or "a limit that only tightens", "evacuate" becomes "move out", "endgame" becomes "the last phase".

## Plain speech

27. **Say what it does, not how it feels.** "the database stays close at hand", "SQL you can read", "types that follow your schema" name a feeling. Name the mechanism or a number: "`.toSQL()` returns the exact string sent to the database", "a column rename fails the build". Ask what the sentence tells the reader to do or know, and write that. Cut a sentence that you cannot state as an instruction, a fact or a number. Cut a sentence that fits unchanged in the documents of a different project.
28. **Dense sentences.** If the reader must read a sentence twice, split it or drop clauses. One idea in each sentence.
29. **Active voice.** Find "is/are/was/were + past participle" and name the actor: "queries are validated" becomes "the compiler validates queries". Passive is correct only when the actor is unknown or not important.
30. **Adverbs.** Cut them or use a stronger verb. "runs quickly" becomes "is fast" or the number. "significantly improves" becomes the measured difference.
31. **Plain words.** "utilize" and "leverage" become "use", "facilitate" becomes "help", "numerous" becomes "many", "in the event that" becomes "if".
32. **Mannered prose.** Metaphor or flourish where a literal phrase exists: aphorisms ("wire it or delete it"), fragments for effect, framing labels ("the key insight", "at its core", "TL;DR"), mirror sentences ("A without B, or B without A"), tidy last lines ("the rest follows"), personified code ("the plan holds it"), figurative verbs ("rides along", "stands on"). "A dial worth turning" becomes "a parameter worth varying". Rule 26 has the metaphor nouns.
33. **Over-compression.** Dropped articles, fragments with no verb, symbols and abbreviations that the reader must decode. "Parser rejects bad date → exit 2, no write" becomes "The parser rejects a bad date, exits with code 2, and writes nothing." Write whole sentences. Spell out arrows and abbreviations.
