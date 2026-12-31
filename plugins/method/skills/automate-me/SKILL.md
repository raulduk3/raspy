---
name: automate-me
description: "Write or update one personal `<handle>-mode` skill from the owner's work habits, with evidence from the session records and direct questions. Use for \"automate me\" or \"update my mode skill\"."
---

# Automate me

The output is one `<handle>-mode` skill that tells agents how the owner works. For a skill about one task or one narrow workflow, use only the playbook `authoring-a-skill` of the skill `raspy` (the file `playbooks/authoring-a-skill.md` in its folder).

## 0. Find an existing mode skill

Search at each depth for `<handle>-mode/SKILL.md` in `.claude/skills/`, `.agents/skills/`, `~/.claude/skills/` and `~/.agents/skills/`.

If one exists and the owner did not say "update", ask the owner, with the question tool of the client or with numbered options:

1. Update the existing skill (the default).
2. Start again. Ask for the reason first.

For an update:

- Step 1 reads only the records after the last edit (`git log -1 --format=%cI <path>`, or the modification time of the file where it is in no repository).
- Step 2 asks what changed and what is missing.
- Step 4 edits the file in place. Keep each section that the owner did not contradict. Revise a section that has new evidence. Add a section only for a new rule.

## 1. Read the session records

Read only the records of the active workspace. Other workspaces hold private conversations.

- Claude Code: `~/.claude/projects/<workspace path with / and . as ->/*.jsonl`
- Codex: `~/.codex/sessions/<yyyy>/<mm>/<dd>/*.jsonl`, filtered by `cwd`
- A different client: its records, where you can find and read them. With no records, skip this step, say so, and get the habits from step 2.

1. Divide the last 2 to 4 weeks into 3 slices.
2. Start one subagent for each slice, in parallel. Give each the record path and the signal list.
3. Each subagent returns a short list of patterns with pointers to the evidence.

Signals:

- reply preferences: length, tone, format, corrections such as "make it simpler";
- delegation: subagents, model tiers, parallel work, special workflows;
- verification: the meaning of "done", unit tests or live reproduction, reviewers;
- code and prose rules: style, principles, lint and format tools;
- process: worktrees, commits, pull requests, review and merge tools;
- skills: corrections of a skill during a task, proposals for new skills.

A pattern in 2 or more slices has high confidence. Usually discard a pattern from one slice.

## 2. Ask the owner

1. Ask one or two structured questions with 4 to 6 options each. Permit many answers for a question about categories.
2. Start with a general question ("Which areas are most important?"). Then ask about the selected areas.
3. Last, ask one open question for items that the options did not include.

Do not ask 20 questions.

## 3. Group the findings

Use only the sections that apply:

- **Response style**: length, tone, format.
- **Autonomy**: how much to do without a question, use of MCP tools.
- **Understand first**: which skills to use to scope or examine a change.
- **Subagents**: default, parallel work, tier for each task, special workflows.
- **Prose and code rules**: principles, lint tools, style guides.
- **Review and verify**: reproduction, verification skills, tools for live tests.
- **Process**: worktrees, commits, pull requests, review and merge tools.
- **Skills**: how to write skills, correct the skill first, proposals for new skills.

Read the skill `raspy` for the level of detail. Do not copy its content.

## 4. Write the draft

Write the skill with the playbook `authoring-a-skill`.

- Path: keep the category folder of an existing mode skill. For a new skill, use `.claude/skills/<handle>-mode/SKILL.md`, or `.claude/skills/<handle>/<handle>-mode/` if the repository has a folder for that handle. Use `~/.claude/skills/<handle>-mode/` if the owner prefers a personal skill.
- Handle: the first name of the owner, or an identifier that the owner selects.
- `description`: one double-quoted YAML line. It triggers on the handle, `/<handle>-mode` and "work in their style", not on general words such as "write code".
- Where the client has a field that stops an automatic start (for example `disable-model-invocation: true`), set it by default. Omit it only if the owner wants the mode in each turn.

## 5. Revise the prose

1. Apply the skill `unslop` and the rules of the playbook to each line.
2. Show the draft to the owner. Revise it from the answer. Repeat.
3. Remove text that does not change what an agent does.

## 6. Save it

A skill in the home folder needs no commit. For a skill in a repository, commit it by the source control rules of that repository. Do not push to its base branch unless those rules permit it.

## Rules for the content

- Write a rule only if it occurred more than once. A preference that the owner also contradicted is not a rule.
- Write operational text. Write no metaphors.
- Name other skills and principle documents by name or path. Do not paste or repeat their text.
- Add a section only for a specific rule that is not the default. "Communicate clearly" is not a section. "Short paragraphs. Tables for comparisons." is.
- Write "the owner" in instructions, not the name of a person.

## Evaluation

Do not run a benchmark loop. Ask the owner if the skill reads as the owner works and if something is missing.

Tune the description only if the skill triggers incorrectly in use.
