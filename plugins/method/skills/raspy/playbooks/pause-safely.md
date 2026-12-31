### Pause safely

**You own a clean stop. Leave a checkpoint from which a new agent can resume.** Pause only on an explicit request. On "keep going" or "don't stop", do not pause.

1. Complete the current atomic step or reverse it. Start nothing new. Cancel nested subagents.
2. Take no irreversible action. Make no push and no pull request unless one exists already.
3. Commit all edits as one commit on the current branch, with a subject that the check of the repository accepts: `chore(wip): <the work that is not finished>`. If the tree is broken, say so in the commit body.
4. Write a resume note to a file: intent, progress, verified items, current state, next steps, key files, gotchas. If a trail of the skill `show-me-your-work` exists, point to it.

**Reply:** your position in the work, what is on disk and what is only in context (paths, no diff), the commits, the tree state, and the first action on resume. This is not a final report.
