# Incident and postmortem context

This is an angle across sources, not a source. Incidents frequently cause defensive code. If the target looks defensive (null checks, retry logic, timeouts, rate limits, feature flags), search for incident history inside your assigned source. Skip this for code that does not look defensive.

- **Git**: commit messages such as "fix for incident" or "add defensive check", and a "revert" followed by "re-apply with...".
- **Ticket tracker** (Linear): tickets with the labels `incident`, `sev-*`, `postmortem-action-item`, `reliability`.
- **Documents** (Notion): postmortems that name the target file, the feature or the error string.
- **Chat** (Slack): the `#sev-*` and `#incident-*` channels near the dates when the target code was added.
- **Observability** (Datadog): `search_datadog_incidents` for incident records with timelines; dashboards and monitors made as postmortem action items.
- **Error tracking** (Sentry): issues whose first-seen and last-seen dates fit the ship date of the target; stack traces through the target.
- **Warehouse** (Databricks): events that classify an error condition. A fall in that count after the target shipped is circumstantial support.

If you find an incident link, read the full postmortem. Its "Action Items" section usually ties to code changes.

The evidence is strongest when sources corroborate each other: one incident ID appears in a ticket, a postmortem and a chat thread that links to the target pull request.
