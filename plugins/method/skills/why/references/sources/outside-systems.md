# Outside systems

## Rules for all outside systems

- Use an outside system only when the session has a connector (an MCP server) or a command for it. If it has none, or authentication fails, stop and report the gap. Never invent a finding.
- Read the tool list of the session first. It shows which product the session has in your category and what its tools can search.
- Search wide first, then narrow. Set a time window near the ship date of the target, usually 30 days before and after.
- A page or item that you cannot open is a gap. Data older than the retention of the system is a gap, not an empty result.
- A correlation in time suggests a cause. It does not prove one. Compare with the exact commit and the other changes in the same window.
- Return for each item: type, title, identifier or link, author, dates, the exact quote or query, and the strength of its relation to the target (direct, circumstantial, weak).

## Issue / ticket tracker

1. Get each ticket ID from the anchor. Read the comments.
2. Search by feature name, key symbol and business term. Try different phrasings.
3. From a sub-issue, get the parent. The parent frequently holds the reason.
4. Read the documents, the labels and the milestones of the project.

Traps: a ticket opened again with a different scope; template text; old tickets for a plan that changed; duplicate chains (follow them to the canonical ticket).

Also return: labels, parent issue, project, created and closed dates.

## Long-form documents

1. Search for the feature name, key symbols, author names, error strings and the ship period.
2. Read each candidate page in full. Follow backlinks and child pages (alternatives, appendices).
3. Search meeting notes where the system has them.

Traps: a specification older than the implementation (report each difference from the code); template text; several drafts (find the final one).

Also return: the section of the quote, linked pages, final or draft.

## Real-time team chat

1. Search messages of the pull request author near the merge date.
2. Search the feature name, key symbols, the error string and the pull request URL.
3. Narrow to probable channels: the project, incidents, the owning team.
4. For each relevant message, get the full thread.

Traps: private messages are possibly not searchable; a casual remark is not a decision.

Also return: channel, participants, date range, each quote with its author.

## Infrastructure observability

1. Find the owning service and its dependencies.
2. Read dashboards and monitors first. Record their queries and thresholds. A monitor threshold frequently explains a clamp value in the code.
3. Look for a spike in the metrics near the change date.
4. Search logs by pattern, always in a time window. Read traces for timeouts, retries and slow paths.
5. Search incident records.

Traps: a chart or a metric shows what its author watched, not why a line of code exists; metrics can be renamed or deleted.

## Error / exception tracking

1. Search for the exception classes that the target handles, its function or class name, its error strings and its file path.
2. Record first seen, last seen, affected releases and the frequency over time.
3. Open the full event. Does the stack trace go through the target?
4. Find releases near the commit date.
5. An automatic analysis of the tool gives a hypothesis only. The events and stack traces are the evidence.

Traps: a rename can move the same error to a new issue ID; a release has many commits; "resolved" is a manual mark, not a fix; a low count can come from sampling.

Also return: project, event count and sampling rate, a stack trace excerpt that shows the target.

## Product analytics warehouse

1. Use a read-only query tool. Confirm that each table exists and read its schema before you query it.
2. Filter each query on the timestamp column. Prefer typed, deduplicated models to raw event tables.

Queries that give evidence:

- **Usage over time**: daily event counts in the window. A step from zero at the merge suggests a launch. A fall to zero suggests a removal.
- **Origin of a threshold**: median, p99 and max of the relevant property in the 14 days before the change. A p99 equal to the constant suggests that data gave the number.
- **Experiment or flag**: find the exposure table, then count exposure by variant for the flag key.
- **Lineage**: if the target reads or writes a model, the git history of the model can hold the reason. Record this as a lead for the source control investigator.

Traps: a step in volume can come from new instrumentation; properties change over time.

Also return: the full table name, the exact query, a compact numeric summary. Do not return raw rows.
