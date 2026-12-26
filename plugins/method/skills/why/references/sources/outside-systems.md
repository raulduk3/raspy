# Outside systems

## Rules for all outside systems

- Use an outside system only when the session has a connector (an MCP server) or a command for it. If it has none, or authentication fails, stop and report the gap. Never invent a finding.
- The tool names below are examples from one connector. Read the tool list of the session first and adapt, also for a different system of the same category (Jira for Linear, Grafana for Datadog).
- Search wide first, then narrow. Set a time window near the ship date of the target, usually 30 days before and after.
- A page or item that you cannot open is a gap. Data older than the retention of the system is a gap, not an empty result.
- A correlation in time suggests a cause. It does not prove one. Compare with the exact commit and the other changes in the same window.
- Return for each item: type, title, identifier or link, author, dates, the exact quote or query, and the strength of its relation to the target (direct, circumstantial, weak).

## Linear (issue / ticket tracker)

1. Get each ticket ID from the anchor with `get_issue`. Read the comments.
2. Search by feature name, key symbol and business term with `list_issues`. Try different phrasings.
3. From a sub-issue, get the parent. The parent frequently holds the reason.
4. Read the documents of the project (`get_project`). Check the labels (`customer-request`, `incident-followup`, `compliance`) and the milestones.

Traps: a ticket opened again with a different scope; template text; old tickets for a plan that changed; duplicate chains (follow them to the canonical ticket).

Also return: labels, parent issue, project, created and closed dates.

## Notion (long-form documents)

1. Search with `notion-search`: the feature name, key symbols, author names, error strings, the ship period.
2. Read each candidate page in full with `notion-fetch`. Follow backlinks and child pages (alternatives, appendices).
3. Query meeting notes with `notion-query-data-sources` and `notion-query-meeting-notes`.

Traps: a specification older than the implementation (report each difference from the code); template text; several drafts (find the final one).

Also return: the section of the quote, linked pages, final or draft.

## Slack (real-time team chat)

1. Search messages of the pull request author near the merge date.
2. Search the feature name, key symbols, the error string, and the pull request URL or `/pull/<number>`.
3. Narrow to probable channels: `#eng-*`, `#proj-*`, `#incident-*`, `#sev-*`, the channel of the owning team.
4. For each relevant message, get the full thread.

Traps: direct messages are not searchable; a casual remark is not a decision.

Also return: channel, participants, date range, each quote with its author.

## Datadog (infrastructure observability)

1. Find the owning service: `search_datadog_services`, `search_datadog_service_dependencies`.
2. Dashboards and monitors first: `search_datadog_dashboards`, `search_datadog_monitors`. Record their queries and thresholds. A monitor threshold frequently explains a clamp value in the code.
3. Metrics: `search_datadog_metrics`, `get_datadog_metric_context`, `get_datadog_metric`. Look for a spike near the change date.
4. Logs: `search_datadog_logs` with `use_log_patterns=true`; `analyze_datadog_logs` only for counts. Always set a time window.
5. Traces: `aggregate_spans`, `search_datadog_spans`, `get_datadog_trace` for timeouts, retries and slow paths.
6. Incidents: `search_datadog_incidents`, `get_datadog_incident`.

Traps: a chart or a metric shows what its author watched, not why a line of code exists; metrics can be renamed or deleted.

## Sentry (error / exception tracking)

1. Orient: `find_organizations`, `find_projects`.
2. Search issues with `search_issues`: the exception classes that the target handles, its function or class name, its error strings, its file path.
3. Narrow with `search_issue_events` and `get_issue_tag_values`. Record first seen, last seen, affected releases and the frequency over time.
4. Get the full event with `get_sentry_resource`. Does the stack trace go through the target?
5. Find releases near the commit date with `find_releases`.
6. `analyze_issue_with_seer` gives a hypothesis only. The events and stack traces are the evidence.

Traps: a rename can move the same error to a new issue ID; a release has many commits; "resolved" is a manual mark, not a fix; a low count can come from sampling.

Also return: project, event count and sampling rate, a stack trace excerpt that shows the target.

## Databricks (product analytics warehouse)

1. Use `execute_sql_read_only`. If it returns a `statement_id`, use `poll_sql_result`. Do not run the query again.
2. Schemas are specific to the company. Confirm each table before you query it: `SHOW TABLES IN <db>.<schema> LIKE '*<keyword>*'`, `DESCRIBE TABLE <table>`.
3. Filter each query on the timestamp column. Prefer typed, deduplicated models to raw event tables.

Queries that give evidence:

- **Usage over time**: daily event counts in the window. A step from zero at the merge suggests a launch. A fall to zero suggests a removal.
- **Origin of a threshold**: median, p99 and max of the relevant property in the 14 days before the change. A p99 equal to the constant suggests that data gave the number.
- **Experiment or flag**: find the exposure table (`LIKE '*experiment*'`), then count exposure by variant for the flag key.
- **Expensive queries**: `system.query.history` filtered by `statement_text ILIKE '%<symbol>%'`, sorted by `total_duration_ms`.
- **Lineage**: if the target reads or writes a model, the git history of the model can hold the reason. Record this as a lead for the source control investigator.

Traps: a step in volume can come from new instrumentation; properties change over time; notebooks are not reachable through SQL (report a gap).

Also return: the full table name, the exact query, a compact numeric summary. Do not return raw rows.
