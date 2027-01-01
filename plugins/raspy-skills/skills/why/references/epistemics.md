# Epistemics

How to grade confidence when the evidence is historical, partial and sometimes contradictory, and how to state it.

Code does not hold its own motivation. The motivation is in commits, pull requests, tickets, documents and conversations. All of these are incomplete.

## Confidence tiers

Each claim in the output is in one tier. The tier decides the section and the phrasing.

| Tier | Meaning | Phrasing |
| --- | --- | --- |
| 1. Direct | Text that an author wrote and that answers the question: a pull request description, a ticket, a code comment, a design document, a chat message. Not "the code does X, so the author wanted X". | Confident, present tense: "This exists because X." Cite the source. |
| 2. Supported | Several pieces of indirect evidence agree. No one source says it. Example: the title says "improve performance", the ticket label is "perf", and the commits near it touch the same hot path. | Confident but derived: "The evidence points strongly to X: [the pieces]." Cite each source. |
| 3. Inferred | A reasonable interpretation that no text supports. Example: no reason is given, but the fix merged on the day of a production error, so it was probably a hotfix. | Hedged: "appears", "likely", "suggests", "is consistent with". Show the chain: "Given A and B, C seems likely because D." |
| 4. Speculative | A plausible hypothesis with thin evidence. Other explanations fit as well. | "One possibility is X, but we have no direct evidence." Put it in "Competing Hypotheses". |
| 5. Unknown | You looked and did not find the answer. This is a valid result. | "We searched X, Y and Z and found no evidence of why." Name the sources, the queries and the counts. |

## Words

**Confident words. Use only for Direct or Supported claims, with a citation next to them:**

- "because", "the reason is"
- "was designed to"
- "fixes", "addresses", "solves"
- "the team decided"

**Hedge words. Use for inferences:**

- "appears to", "seems to", "likely", "suggests"
- "is consistent with", "one reading is", "plausibly"
- "may have been", "the evidence points toward"

**Do not use:**

- "obviously", "clearly", "of course"
- "just" (as in "it's just X for performance")
- "I think", "I believe". Write "the evidence suggests".

## Do not rationalize

Code that makes sense today was possibly written for reasons that no longer apply, or that were wrong. Do not put a clean rationale on a history that is not clean. Do not:

- assume that the author did the correct thing and reason backward;
- assume that a consistent pattern was intended, when it can be a copy;
- read no evidence as evidence of absence ("no one mentioned security, so security was not a concern").

## A hypothesis in the question

The owner can put a hypothesis in the question: "Why do we do it this way, I assume it's for performance?" Do not confirm it by default. Treat it as one candidate and check the evidence independently. If the evidence supports it, say so with citations. If not, say what the evidence supports.

## Contradictory evidence

If two sources disagree, show the two with their citations. Do not select the one that makes the cleaner narrative. Example: the ticket says "we need this for customer X's compliance requirement" and the pull request says "cleaning up tech debt in this area". The two can be true, or one can be wrong. The owner decides.

## Missing evidence

"We don't know" is a valuable output. A confident guess in a gap harms the owner, who acts on it. For each gap, state:

- the question that you tried to answer;
- the sources that you searched;
- what you searched for in each;
- what you found (nothing, or only loosely related material).

## Calibration check before the output

The synthesizer examines each claim in "What We Found" and "What We Can Reasonably Infer":

1. Does the claim have a citation? If not, add one or move the claim to "Inferred" or "Hypotheses".
2. Does the phrasing fit the tier? A Direct claim can use "because". An Inferred claim cannot.
3. Is the code itself used as evidence for its intent? Remove the claim or put it in a lower tier.
4. Does "What We Don't Know" exist? An output with no gap is suspect.
