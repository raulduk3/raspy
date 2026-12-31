---
name: show-me-your-work
description: "Keep a decision log for long work or work with no person present: one TSV row for each decision with reason, evidence and result. Use when the owner reviews the work after it ends."
---

# Show me your work

Keep one log for the run: a TSV file with one row for each decision. Each cell is one line.

## Format

The header row is in [references/decision-log-template.tsv](references/decision-log-template.tsv). The helper below writes it on first use.

| Column | Content |
| --- | --- |
| `ts` | ISO 8601 time. |
| `phase` | The phase or workstream. |
| `decision` | What you selected or did. |
| `why` | The reason in plain words. |
| `evidence` | A pointer, never a paragraph: commit SHA, pull request number, `file:line`, or the path of an artifact, trace or screenshot. |
| `result` | The outcome or predicate state: `tests green`, `reverted`, `pixel-diff 0`, `INCONCLUSIVE`, `open`. |

```
ts	phase	decision	why	evidence	result
2026-05-24T09:40:00Z	harness	took screenshots of the old version before changing anything	so we can compare old against new and catch any visual change	scripts/snapshot.sh, baseline/	saved 120 reference screenshots
2026-05-24T12:30:00Z	widget	threw out a helper's work because its screenshots were blank	checked the real files instead of trusting its summary	worktree reset	reverted, tightened the instructions for next time
```

## Write a row

Write plain words and concrete actions. The skill `unslop` applies to log text.

Use the helper `scripts/log.sh <logfile> <phase> <decision> <why> <evidence> <result>`. It sets `ts` and writes the header on first use. It removes tabs and newlines from cells. It puts a single quote before a cell that starts with `=`, `+`, `-` or `@`. If you append with `printf`, do the same for generated text.

Log decisions and checkpoints, not each action:

- a fork that you selected;
- a completed unit, with its verification result;
- a pivot or a revert, with its cause;
- a blocker;
- a gate that you corrected;
- in a loop run, one row for each iteration.

## Runs and `start` rows

A run is one agent conversation, with its later turns and each summary of it. A pickup, a replacement agent or a new conversation starts a new run.

- When a run adds to a log that has rows, its first row has the phase `start`.
- Its first row after a `start` row of a different run also has the phase `start`. Thus, when you return to a log in a later turn, read its last rows first.
- A `start` row names the `ts` range of the rows before it that this run did not write. Its evidence names this run, for example its agent id.
- Use the phase `start` for nothing else.

## Location and rules

- Default: `decisions.tsv` in the work folder, or `.audit/<task-slug>.tsv` when many efforts run at the same time. Keep it out of git.
- Commit the log only when a reviewer needs it to trust a large result.
- Only append. A wrong decision gets a new row that supersedes it. Never edit or delete a row.
- Prefer evidence from committed scripts to evidence made by hand (the principle **Encode Lessons in Structure**).

## Audit the log against the session record

Do this at the end of the run, before you return the work.

1. Read the session record of this run, only in the active workspace. Claude Code: `~/.claude/projects/<workspace path with / and . as ->/*.jsonl`. Codex: `~/.codex/sessions/<yyyy>/<mm>/<dd>/*.jsonl`, filtered by `cwd`. With no record that you can read, audit against the conversation and say so.
2. Find the stretches of this run. A stretch starts at a `start` row of this run, or at the first row if this run made the log. It ends at the next `start` row of a different run.
3. Check that each row of the stretches is a real decision or action.
4. Check that the evidence of each row resolves and shows what the row says.
5. Add a row for each fork, pivot or abandoned approach that changed the work and has no row.

Correct the log, not the story. Never edit or remove a row, also not an invented row. For a row that is not real, or has a wrong claim or wrong evidence, add a row that supersedes it. That row tells what occurred and has a pointer that resolves.

Do not audit rows outside the stretches of this run. If the work of this run shows that such a row is wrong, supersede it.

## Review by a different model family

Before you return the work, start a subagent on a model family different from the family that did the work. Your own review is not sufficient. Where the client has one family, use a different model of that family, or a new subagent with no model named, and say so after the model name.

The subagent reads the log and the session record. It does not do the work again. It flags:

- decisions with weak evidence or no evidence;
- verification steps that were skipped, or claimed with no proof in the record;
- decisions that look risky now: too early, outside the scope, or a repair of a symptom;
- gaps that the owner will not see in a fast read.

End each reply for a run that has a log with a section "Attention". Its first line is `reviewed by <model>`; the model name is mandatory. Then list each flag with a pointer to rows or moments. "No flags" is a valid value.

## Read the log

Read from top to bottom and open the evidence pointers. In a terminal: `column -s$'\t' -t decisions.tsv`.

Other skills name this skill for their audit trail. They do not write the columns again.
