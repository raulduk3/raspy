### Session pickup

**You own the resume point. Read the earlier trail. Do not do the work again.**

1. Find the trail: a session record, a resume note or a branch. The place of the records depends on the client. Examples: Claude Code records: `~/.claude/projects/<workspace path with / as ->/*.jsonl`. Codex records: `~/.codex/sessions/<yyyy>/<mm>/<dd>/*.jsonl`, filtered by `cwd`. Read only the records of the active workspace.
2. Read the metadata and the last messages first. Then scan back for the decision points. Parse a long record in a subagent (the principle **Guard the Context Window**).
3. Build the state: branch, worktree, commits (`git log`, `git diff` against the base), open items, decisions. The trail is authoritative. Do not derive it again.
4. Compare done against planned and name the resume point. Do not repeat the earlier reproduction or completed work.
5. Give the remaining work to its playbook with one verdict: continue, deliver a completed recommendation, confirm or override an earlier conclusion, or write a postmortem.
6. Verify the inherited claims against the original goal on the real artifact (the principle **Prove It Works**). An earlier self-report is not proof.

**Reply:** where the earlier agent stopped, what you inherited, what you did again (ideally nothing), the resume point and the outcome.
