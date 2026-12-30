# Session naming

One contract for the title of a session. The title says what the session is about. The owning runtime sets it. It is not a file name.

# Automatic session naming

All agents and contexts may name **their own session** automatically when the task becomes
clear, and refresh their own generated title when scope materially changes. This includes
Assistant in Pi, Engineer and Ops in Claude Code, Claude Code, Codex, editor chats, delegated
agents, headless workers, and personal/nonengineering work. No naming-only approval is
needed. This is permission to use available naming controls, not a claim every client
exposes one to the agent.

## One format everywhere

Every session title on every client uses one format. `bin/ai-title` formats and checks it;
`lib/raspy_sessions/naming.py` is the only implementation.

```
[host/project] purpose(area): Description #ref · who · client · provider/model · type · YYYY-MM-DD
```

| Field | Value |
| --- | --- |
| `host` | Short host name where the session runs (`server`), or `web` for ChatGPT and claude.ai. |
| `project` | Repository name (a worktree names its main repository), `home`, or `none`. |
| `purpose` | Engineering kinds (`PURPOSES` in `lib/raspy_sessions/naming.py`: `feat`, `fix`, `refactor`, `docs`, `test`, `chore`, `loop`, `review`, `spike`, `forensics`, `ops`), or `chat`, `plan`, `research`, `write`, `admin`, `learn`, `personal`. |
| `area` | Commit scope for engineering; a one-word topic otherwise (`travel`, `acme`). `misc` when unknown. |
| `Description #ref` | Sentence case. `#ref` is the pull request or issue number when one exists. `purpose(area): Description #ref` is at most 80 characters. |
| `who` | Person or agent that started the session: the launcher's `RASPY_SESSION_WHO` (for example `worker@parent`), else the role of a main session that Claude Code started with `--agent engineer` or `--agent ops`, else the Unix user (`owner`, `assistant`). |
| `client` | `claude-cli`, `claude-desktop`, `claude-sdk`, `claude-vscode`, `claude-ai`, `codex-cli`, `codex-exec`, `codex-vscode`, `codex-app`, `chatgpt`, `pi`, `zed`, `copilot`, `vscode`. Add `:account` for a non-default account (`claude-cli:acme`). |
| `provider/model` | `anthropic/opus-5-5`, `openai/gpt-5-codex`, `openrouter/kimi-k2.6`, `local/...`. Launchers set `RASPY_SESSION_PROVIDER` and `RASPY_SESSION_MODEL`. The model is the one at session start. |
| `type` | `interactive`, `headless`, `subagent`, `seat`, `loop`, `scheduled`, `web` (ChatGPT, claude.ai), `cloud`. Launchers set `RASPY_SESSION_TYPE`. |
| date | Date the session started. |

Example: `[server/raspy] feat(platform): Unify session naming · owner · claude-desktop · anthropic/opus-5-5 · interactive · 2026-11-06`.

- Launchers set `RASPY_SESSION_WHO`, `RASPY_SESSION_ACCOUNT`, `RASPY_SESSION_PROVIDER`, `RASPY_SESSION_MODEL`
  and `RASPY_SESSION_TYPE` when they start an agent.
- A session that another agent starts (a spawned worker, a delegated session, a cloud task)
  uses type `subagent` and `who` = `<worker-handle>@<parent-handle>`, for example
  `renamer@session-naming`. The parent sets the title right after the start, to the output of
  `ai-title format '<purpose(area): Description>' --client claude-desktop --type subagent --who <worker>@<parent> --cwd <its folder>`.
- Hooks and extensions add the context fields. A model changes only `purpose(area): Description #ref`;
  it never changes host, project, who, client, model, type or date. In the Claude desktop app it sends the full title that the hook gives it, because the app shows the title the tool sent. The Claude hook wraps a bare
  `purpose(area): ...` title (and repairs a damaged full title) on the next prompt. A title with no
  model-written part is replaced once per session, from the first prompt; injected client text such as
  "You are operating in a git worktree" is skipped.
- A title from before the scheme gets a purpose and area from evidence: branch kind and slug,
  old title, first prompts, then a model classification. `ai-title guess` is only the first guess.
  `chat` and `misc` are for sessions where no evidence points elsewhere.
- Do not put secrets, account identifiers, customer data, raw prompts or billing details
  in `what`. The formatter redacts obvious tokens; that is a backstop, not permission.
- Preserve native session/thread IDs, account selection, ownership and worktree bindings.
  Naming does not take over a session, resume it, change its scope, or authorize execution.
- `ai-title check` reports titles that do not conform.

## Use the owning runtime

| Surface | Supported path and boundary |
| --- | --- |
| Claude desktop (Code tab) | Load the deferred tool `mcp__ccd_session_mgmt__set_session_title` with ToolSearch, then call it with `session_id: "self"` and the full title the hook gives, with only `purpose(area): Description #ref` changed. A `PostToolUse` hook on that tool records the middle part; when the model sent a title without the other fields, or a middle part that is not standard, it tells the model the exact title to send again. The `Stop` hook blocks the end of a turn (at most twice in a session) until such a title exists and passes `naming.style_problems`. The app can put back its own old copy of a title; the hook reads the last short-form rename from the transcript and writes it again on each prompt. No hook event after a prompt can set a title, so an old title can show until the next prompt. |
| Claude Code CLI | Installed CLI `-n/--name` sets a new session's display name. The interactive `/rename` command is a user-facing native control; do not assume an agent can invoke slash commands as tools. |
| Codex | New threads are named by `hooks/codex-session-title.py` (SessionStart, UserPromptSubmit, PostToolUse, Stop) through the app-server control socket `~/.codex/app-server-control/app-server-control.sock`: WebSocket, JSON-RPC `thread/name/set`, the call that `/rename` and the desktop app use. It reads the thread table read-only to find the client (`cli`, `exec`, `vscode`, desktop app, subagent), never writes SQLite, never changes a conforming title and skips resumed threads. PostToolUse only wraps a model-written `purpose(area): Description`, so a long turn gets the full title at once. A spawned thread has no user prompt: its title comes from `agent_path`, and its who is `<nickname>@<parent area>`. `ai-guardrails install` links the hook and lists it in `hooks.json`. Codex runs a hook only after its hash is trusted: `codex_control.trust_hooks` writes that through the app-server config writer. Persona homes without a daemon trust the hook in the Codex hook review. |
| Pi | `pi/session-title.mjs` names a new session on `session_start` and on the first input, sets the terminal title, and gives the agent a `session_title` tool. Roles load it in `role-resources.mjs` with the role as `who`. `ai-guardrails install` copies it to `~/.pi/agent/extensions/session-title.ts` for plain `pi`. |
| Antigravity | No hook gives a title to an Antigravity conversation. It keeps its automatic title. |
| Pi roles | The role launcher may give a new conversation its title. Check the installed Pi for a native session-name control before using one. |
| VS Code / other clients | Use the client's exposed native naming action if available. Otherwise retain its automatic title or suggest a concise title; do not invent a rename API. |

Confirm the returned label/title after a native operation when that interface supports a
read. Report an unavailable control accurately; do not claim successful native naming from
an index update, message send, terminal title or instruction alone.

## Launchers

Every launcher builds its title with `bin/ai-title format` and exports `RASPY_SESSION_WHO`,
`RASPY_SESSION_ACCOUNT`, `RASPY_SESSION_PROVIDER`, `RASPY_SESSION_MODEL` and `RASPY_SESSION_TYPE`.

- **Pi roles** (the role launcher of the machine, which is not in this plugin): the stored conversation title is
  `ai-title format --client pi`, who is the role. The launch JSON carries `sessionTitle`.
- **`ai-account run`**: exports `RASPY_SESSION_ACCOUNT` and `RASPY_SESSION_PROVIDER`.

## Web and desktop titles

This procedure renames the sessions that live in apps and websites to the one format. Run it
again to name new chats.

1. Claude desktop (Code tab). List sessions with `list_sessions` (include archived).
   Skip sessions where `isRunning` is true and the parent session.
2. Use `get_session` for `createdAt` and `model`. Decide `purpose(area)` for each session
   from its title, branch and folder. Do not leave `chat(misc)` unless nothing fits.
3. Build the title with `ai-title format "<purpose(area): Description>" --client claude-desktop
   --cwd <cwd> --provider anthropic --model <model> --type interactive --date <created>`.
   Let `ai-title` derive the project from the folder.
4. Set it with `set_session_title`.
5. ChatGPT and claude.ai. Use Claude in Chrome and the owner's sign-in. Host is `web`,
   project is `none` unless the chat clearly belongs to a project, client is `chatgpt` or
   `claude-ai`, type is `web`. Save the old titles to a CSV first.
6. List chats with the page's own read endpoints: `/backend-api/conversations` on ChatGPT and
   `/api/organizations/<org>/chat_conversations` on claude.ai. Rename with the page's own
   call: `PATCH /backend-api/conversation/<id>` (ChatGPT) or `PUT .../chat_conversations/<id>`
   (claude.ai). Do five first, check the result, then do the rest slowly.

Notes:

- The claude.ai sidebar can show a cached old title until the chat opens. The server value is
  the new one.
- The Claude desktop title store is separate from the CLI transcripts. See the earlier sections.
- Claude Code cloud sessions on claude.ai/code are renamed with the page's own call:
  `PUT /v1/code/sessions/session_<id>` with `{"title": ...}` and the header
  `anthropic-version: 2023-06-01`. List them with `GET /v1/code/sessions?statuses=archived`.
  Host is `cloud`, client is `claude-ai`. Cloud sessions use who `owner` and type `cloud`. Renaming keeps a
  session archived.
- New web chats are named by hand or by running this procedure again. No hook names them.

## References

- [Claude Code CLI reference](https://code.claude.com/docs/en/cli-reference) and
  [interactive mode](https://code.claude.com/docs/en/interactive-mode).
- [Codex app-server](https://developers.openai.com/codex/app-server), `thread/name/set`.

These controls are version-dependent. Check the installed interface before expanding the
integration; naming must not weaken sandboxes, change credentials, or create another service.
