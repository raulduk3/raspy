### Worktree and simulator cleanup

This playbook is not available on this platform. Its audit script reads only the chats of Cursor, so it can call a worktree `safe` while a Claude Code, Codex or Pi session uses it. Do not follow any step of it, and do not run `scripts/worktree-audit.sh`.

Do this instead:

- Read the state only: `git worktree list`, `git status` and the peer sessions of the client.
- Remove only a worktree that this session made. Never remove the worktree of another session, also not with `rm`.
- Give the owner the list of the other worktrees with the evidence for each one. The owner decides.

See `docs/source-control.md` of the plugin `rules` of raspy and `docs/pstack-platform.md`.
