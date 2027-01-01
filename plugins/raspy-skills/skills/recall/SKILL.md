---
name: recall
description: "Rebuild your recent work context from session records, live state and the shared record, then give a short brief of the current state. Use for 'recall my work on X', 'catch me up', 'where did I leave off'."
---

# Recall

Before you start or resume work, rebuild the recent work context of the owner. Give a short brief of the current state and the next action. Read only what the threads in scope need.

The context is in two records:

- **Session records** hold what you did and decided. Claude Code: `~/.claude/projects/<workspace path with / and . as ->/*.jsonl` (`/srv/my.proj` becomes `-srv-my-proj`). Codex: `~/.codex/sessions/<yyyy>/<mm>/<dd>/*.jsonl`, filtered by `cwd`. Each line is one event. Read only the records of the active workspace. For a client with no records that you can read, say so and build the brief from git, the Git host and the shared record.
- **The shared record** holds what occurred around the same code: symptoms that people report again, fixes that landed and were reverted, errors that still occur. The skill `why` searches it: source control, the task tracker, chat, long documents, error tracking. A feature with many bugs has most of its history there.

## Steps

1. **Route.** One specific earlier session to resume: the playbook `session-pickup` of the skill `raspy`. Habits to make into a skill: the skill `automate-me`. If the owner gave a full state (paths, branch, the change), use it and skip the search.
2. **Fix the scope before you search.** Set the window ("recent" is a real range, default the last 7 days), the topic if named and the workspace (default the active one; never a different project unless asked). State the scope to the owner. Never change "all" to "recent N" silently.
3. **Search the session records.** Start parallel subagents, each with one part of the records, on a fast, low-cost model where the client has one (the tier `mechanical`). For one or two sessions, or with no subagent tool, search directly. The raw records stay in the subagents. Tell each subagent to:
   - order candidates by modification time (`ls -t`), never by file name;
   - search for the topic first, then read only the matching sessions, and only their relevant regions;
   - skip the current session and noise (subagent, eval and test sessions);
   - return one block for each session, each item with the session id: topic, goal of the owner, decisions, open threads, problems and corrections, artifacts (pull requests, tasks, branches).
4. **Sweep the shared record** when the topic names a feature, file, subsystem, area or bug. This is the default, also for "my work on X". Skip it only for activity recall with no named target ("what did I do this week"). Give it to the source investigators of the skill `why`, in parallel with step 3, with this question: what is the current state, what was tried and did not hold, what do people still report. The rules of `why` apply: its source playbooks, one investigator for each source, a null result is a finding, name each MCP server that is not available.
5. **Verify against live state.** Check each pull request, branch and task from steps 3 and 4 with `git` and the Git host where the repository has one. When the answer depends on what an agent did (tools, files, errors), read the full session record, not an excerpt.
6. **Write the brief.** Group by thread. Stay on the named topic.

## Brief

- **Capsule.** At most 5 bullets: what this work is and its overall state.
- **Threads.** One line each, with exactly one status tag first: `[merged #N]`, `[open PR #N]`, `[in flight <branch>]`, `[verified, uncommitted]`, `[reverted #N]` or `[planned, not started]`.
- **Problems.** At most 5, those that recur. Include symptoms that people report again and each fix that landed and was reverted.
- **Next move.** The one most useful next action, concrete.

Leave out an adjacent feature or task unless it blocks this one. If the brief is longer than one screen, cut detail before threads. Apply the skill `unslop`. Cite session findings by session id and shared-record findings by source (pull request number, task number, chat link, error-tracker issue). Remove private context before public output.
