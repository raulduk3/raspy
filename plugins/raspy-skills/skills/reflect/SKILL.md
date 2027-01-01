---
name: reflect
description: "Start three review subagents on the record of the active session, collect durable lessons and route each to an edit of an existing skill. Use when the owner says reflect."
---

# Reflect

Find the durable lessons of the current conversation and route them into skill edits. Skip when the conversation is trivial, off-topic or covered by a skill that you followed correctly. A single occurrence is not a lesson.

## 1. Find the record of the active session

Find your own session record first. Read only the records of the active workspace, never the folders of other workspaces.

- Claude Code: `~/.claude/projects/<workspace path with / and . as ->/*.jsonl`; subagent records are in `<session id>/subagents/`.
- Codex: `~/.codex/sessions/<yyyy>/<mm>/<dd>/*.jsonl`, filtered by `cwd`.

```bash
ls -t <records folder>/*.jsonl 2>/dev/null | head -10
```

Select the record by the id of the session where the client gives it (for example in the path of its scratch folder). Else take the candidate whose first owner message contains the first prompt of this conversation. The records folder belongs to the folder where the session started, which can differ from the repository of the work. A fork has its own record with the earlier history copied: say which work the record holds and which work it does not hold. If none matches, or the client has no records, write a short digest of the session and send that.

## 2. Start three reviewers in parallel

Start three subagents in one message (for example the `Agent` tool in Claude Code, `codex exec` in Codex). With no such tool, apply the three lenses yourself in sequence and say so. Do not start them read-only: they need the MCP servers of the session for context.

- Judgment: [judgment-reviewer.md](references/judgment-reviewer.md)
- Tooling: [tooling-reviewer.md](references/tooling-reviewer.md)
- Divergent: [divergent-reviewer.md](references/divergent-reviewer.md)

Use the tier `judgment` for each (the skill `raspy`, part "Subagents"), with a different model for one of them where the client has one. If the client refuses a model, omit the model and say so.

Send each prompt file word for word, with the record path or the digest in its slot. In place of the text, you can send this one sentence: "Your prompt is the full text of the file `<path of the prompt file>`. Read it first and obey it. Its slot is: `<record path or digest>`." Add no other instruction.

## 3. Synthesize

Start one subagent on the tier `judgment`, also with MCP access. Send [synthesizer.md](references/synthesizer.md) word for word, with the full output of each reviewer in its slot. The sentence of section 2 can replace the text here also, with no other instruction. It returns an Accepted, Rejected and Backlog list.

## 4. Structure check

Examine the Accepted list. Move to Backlog each item that a lint rule, a script, a metadata flag or a runtime check enforces better (the principle **Encode Lessons in Structure**).

## 5. Apply

Show the full Accepted, Rejected and Backlog output to the owner. Wait for explicit approval before you apply an Accepted edit: a skill change affects each later agent. The owner selects the items and can change a routing.

List the Backlog items for the owner. Write an item as a task on the tracker of the repository only after the owner approves it. With no tracker, the list in the reply is the result.

Edit the source of a skill: its file in a repository or in a skill folder that the owner keeps. A client can replace the copy that it installed from a plugin, so for such a skill give the edit as a proposal for its source. A skill that a team shares also needs the approval of its maintainer.

For each approved item, obey its Routing field exactly:

- Small edit of an existing skill (one bullet, a tighter sentence, a corrected fact): do it directly.
- Large edit of an existing skill (a new section, a new table, more than about 10 lines): use the playbook `authoring-a-skill` of the skill `raspy` (a file in its folder `playbooks/`), with the skill `skill-creator` where the client has it, and its draft, test and repeat cycle.
- `tune description: <skill path>`: the same playbook, for the description.
- `new skill via authoring-a-skill: <kebab-name>`: the same playbook makes the skill. Do not invent its shape.

Check each changed skill before you report: strict YAML front matter, `name` equal to the folder, a whole description.

## 6. Report to the owner

A short list, no introduction:

- Edits applied: `<skill path>`, the change, one line each.
- New skills: `<skill path>`, one line each (rare).
- Backlog items: one line each, with the task if the owner approved one.
- Dropped: one line for each rejected finding, with the reason of the synthesizer.
