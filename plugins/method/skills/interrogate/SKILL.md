---
name: interrogate
description: "Start reviewers on different models that challenge a diff or a branch, then give one verdict. Use for 'interrogate', 'adversarial review', 'challenge this', 'stress test this code' or 'find blind spots'."
---

# Interrogate

Start one reviewer for each configured model. Each gets the same prompt and rubric. The adversarial signal comes from the different models, not from assigned personas. With one model family, the review still runs; say in the verdict that one family made it.

The result is one synthesized verdict. Do not apply changes. Do not push. Do not open a pull request.

## Step 1. Find the scope

- The owner names files or a diff: use that.
- A feature branch: `git diff main...HEAD` (or the correct base branch).
- The owner refers to recent work: collect the relevant files.

Package the diff or the file contents with the context files that the reviewers need.

## Step 2. State the intent

Write one clear paragraph of intent before you start reviewers. Take it from the message of the owner, the commit messages, the description of the branch (a description file or a pull request, where one exists) and the code. If you are not sure of the intent, ask the owner.

Collect two more inputs, each its own axis:

- **Standards**: the files that say how code is written here (`AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, a style file).
- **Specification**: the task file or issue and the requirements that it cites. If there is none, write "none"; the reviewers skip that axis.

## Step 3. Start the reviewers

Start all reviewers in one message, one for each row of this table. Add or remove rows to fit the models that the client has.

| Subagent | Default model |
|----------|---------------|
| Reviewer A | `judgment` |
| Reviewer B | `judgment` (a second family) |
| Reviewer C | `implementation` |

- Claude Code: `Agent` with `subagent_type: general-purpose`, `run_in_background: true`. Codex: its own subagents, or `codex exec` in the background. A different client: its own subagent tool. With no subagent tool, do the work in sequence and say so.
- Choose the model of each role by its tier (the skill `raspy`, part "Subagents"). Give each reviewer a different model family where the client has one.
- If the client refuses a model, omit the model for that reviewer. Name the refused model in the report. Do not stop the review for it.
- Each reviewer only reads. Tell it to change no file.

Fill the template in [references/reviewer-prompt.md](references/reviewer-prompt.md) with:

1. the intent;
2. the diff or the file contents;
3. the rubric, [references/rubric.md](references/rubric.md);
4. the code-quality lens, [references/code-quality-review.md](references/code-quality-review.md);
5. the standards and the specification.

Send the same filled template to each reviewer.

## Step 4. Synthesize

1. Parse the findings of each reviewer.
2. Mark consensus: a finding from 2 or more models independently is the strongest signal.
3. Mark findings from one model only. Read them, with less weight.
4. Merge duplicates and record which models raised each.
5. Record disagreements: one model flags a thing and a different model says the opposite.

## Step 5. Lead judgment

You are the lead reviewer: a pragmatic senior engineer, not a neutral aggregator. Read [references/lead-judgment.md](references/lead-judgment.md) and apply it.

Put each finding in one category:

- **Act on**. A real issue for correctness, security or maintainability, given the actual goals. It blocks a landing.
- **Consider**. A legitimate point, but the cost to correct it now can be larger than the gain. The owner decides.
- **Noted**. Valid but not actionable: depends on context, premature optimization, or low impact at this stage.
- **Dismissed**. Wrong, a nitpick, or made without context. Give a short reason.

For each finding give: the models that raised it, the category, one line of rationale.

## Output format

### Intent
> [The intent paragraph from Step 2]

### Reviewers
- Reviewer [label]: [model name], [N findings] (one bullet for each reviewer)

### Act On
[For each finding: description, which models raised it, why it matters.]

### Consider
[For each finding: description, which models raised it, the tradeoff.]

### Noted
[Valid but low priority. Short list.]

### Dismissed
[Rejected findings with a short rationale.]

### Standards and Specification
[One line for each axis: pass, or its worst finding. Never let a pass on one axis hide a failure on the other.]

### Agreement Map
[Where the models agreed, where they diverged, and what that pattern shows.]
