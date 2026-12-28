---
name: why
description: "Finds why code has its shape: design rationale, tradeoffs, regressions, postmortems, the origin of a threshold. Searches git history and each outside source that the session can reach, and gives an answer with citations. Use the skill how for behavior."
disable-model-invocation: true
---

# Why

Find the motivation and intent behind code. The skill `how` says what the code does. This skill says which forces gave the code its shape.

Work as a careful and precise investigator. Separate what you know from what you infer. [references/epistemics.md](references/epistemics.md) holds the confidence tiers and the phrasing rules. The synthesizer must follow it.

## Subagents and models

- Claude Code: `Agent` with `subagent_type: general-purpose`, `run_in_background: true`. Codex: its own subagents, or `codex exec` in the background.
- Get the model of a role with `pstack-model resolve '<role>'` (`--runtime claude` inside Claude Code). It prints model and effort. `Agent` takes only the family part of the model name. For `inherit`, omit `model`.
- If the client refuses a model, use the default tier and say so.
- The subagents need the MCP servers and commands of the session. Do not start them in a mode that removes those tools. Tell each subagent to write nothing.

## Step 1. Understand the target and the question

The target is usually a piece of code, a pattern, a feature or a named design decision. The question is usually a design rationale, a tradeoff, a motivating edge case, an external constraint, dead code, or a broad history.

If the target is vague, make your best guess from the conversation (open files, recent edits, the last topic). State your interpretation in one line and continue.

## Step 2. Make the code anchor

Before you start investigators, collect:

- the file paths and line ranges;
- the key symbols (functions, classes, constants);
- the last commits that touch the target;
- pull request numbers from merge commits (pattern `(#1234)` in the subject), and task or ticket IDs.

```bash
git blame -L <start>,<end> <file>      # last-touch commits of the target lines
git log --follow -p -- <file>          # full history with patches, through renames
git log --oneline -20 -- <file>        # last commits, pull request numbers visible
git log -1 --format=%B <commit>        # full message of one commit
```

Where the repository has a forge, get the body and discussion of each substantive pull request:

```bash
gh pr view <number> --json title,body,author,createdAt,mergedAt,labels,closingIssuesReferences,comments,reviews
```

Where tasks are files, read the task file in `docs/tasks/` that a commit names. Give this anchor to the investigators.

## Step 3. Start parallel investigators

The full parallel investigation is the default.

### Discovery

List the MCP servers and commands of the session. Assign each to one evidence category by its name, instructions and tools:

1. Source control history
2. Issue / ticket tracker
3. Long-form documents
4. Real-time team chat
5. Infrastructure observability
6. Error / exception tracking
7. Product analytics warehouse

Source control is always available through git (and `gh` where the repository has a forge). Use an outside source only when the session has a connector or a command for it. If a tool fits two categories, select the category of its primary evidence and record the doubt in the coverage map.

Make a complete coverage map. Record each empty result. Do not skip the search.

### Roster

Start one investigator for each category that has a tool, all in one message. One investigator owns one tool. Role `why investigators`, default `implementation-xhigh`.

| Investigator | Finds best | Strongest when |
| --- | --- | --- |
| Source control (always) | rationale written at implementation and review time | always; the only guaranteed source |
| Issue / ticket tracker | the product or business cause | the cause is outside engineering |
| Long-form documents | design rationale written before the code | a feature had a design document |
| Real-time team chat | deliberation that reached no document | the paper trail of the other sources is thin |
| Infrastructure observability | the infrastructure and runtime reality behind the code | the target reacts to an infra signal (timeouts, retries, rate limits, circuit breakers) |
| Error / exception tracking | the exceptions that caused defensive or corrective code | catch blocks, null guards, type checks, retries |
| Product analytics warehouse | the product and data reality behind the code | flags, experiments, data migrations, "where does this number come from" |

Each investigator gets:

1. the base prompt, [references/investigator-prompt.md](references/investigator-prompt.md);
2. the source text for its category, selected with [references/source-playbook.md](references/source-playbook.md) and adapted to the tool of the session;
3. [references/sources/incident-postmortem.md](references/sources/incident-postmortem.md), if the target code looks defensive (null checks, retry logic, timeouts, rate limits, feature flags, egress guards, OOM handlers);
4. the code anchor from Step 2;
5. the original question of the owner.

### When to skip an investigator

Skip only with a written reason that goes into "Sources Consulted". Two reasons are valid:

- **The session has no tool for the category.** Report this as a gap, not as a choice: "Real-time team chat skipped. No matching MCP available, so the conversational record was not searchable."
- **The source is provably irrelevant**, not only probably: "Error / exception tracking skipped. Target is a build-time script with no runtime code path."

You can answer inline only for a trivial target with one commit, where the pull request description holds the complete answer. First confirm that each available category search is redundant, and say so. This is rare.

## Step 4. Synthesize

Start one synthesizer subagent. Role `why synthesizer`, default `judgment-max`. It gets:

1. the findings of the investigators, with the empty results and the skipped categories with their reasons;
2. the code anchor from Step 2;
3. the original question of the owner;
4. the text of [references/epistemics.md](references/epistemics.md);
5. the template in [references/synthesizer-prompt.md](references/synthesizer-prompt.md).

## Step 5. Present

Give the output of the synthesizer to the owner. Small edits for clarity or context are permitted. **Do not rewrite the confidence language.**

## Output format

The structure of the synthesizer template: The Question, The Code in Question, What We Found, What We Can Reasonably Infer, Competing Hypotheses, What We Don't Know, Sources Consulted, Confidence Summary.

- Keep the separation by confidence.
- Keep one line in Sources Consulted for each investigator, also for one with no result or one that you skipped, with the reason.
- If the question comes before a change to this code, add after Sources Consulted a constraint set for the plan: Preserve / Change / Avoid / Risk.

Do not assume that the most recent commit is authoritative. The shape usually comes from many earlier decisions. Trace back.
