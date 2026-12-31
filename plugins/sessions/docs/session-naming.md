# Session naming

One contract for the title of a session. The title says what the session is about. The owning runtime sets it. It is not a file name.

# Automatic session naming

All agents and contexts may name **their own session** automatically when the task becomes
clear, and refresh their own generated title when scope materially changes. This includes
Claude Code, Codex, Pi, Antigravity, editor chats, delegated
agents, headless workers, and personal/nonengineering work. No naming-only approval is
needed. This is permission to use available naming controls, not a claim every client
exposes one to the agent.

## One format everywhere

Every session title on every client of one machine uses one format. `bin/ai-title` formats and checks it;
`lib/raspy_sessions/naming.py` is the only implementation. The hooks and the Pi extension call it, also to
read the first prompt: one reader and one limit of 60 characters for the description.

The full form has eight fields. It is the default:

```
[host/project] purpose(area): Description #ref · who · client · provider/model · type · YYYY-MM-DD
```

## Select the fields

The full form is for a person with more than one machine, account or client. For one person with one machine,
one account and one client, four fields are the same in each title. A setting selects the fields. The middle
part `purpose(area): Description #ref` is in each form.

| Field | Meaning for one person with one machine | Meaning with many machines, accounts or clients |
| --- | --- | --- |
| `host` | None: it is always the same. | Tells the machines apart, and `web` and `cloud`. |
| `project` | Yes. | Yes. |
| `who` | None, except for a session that an agent started (`worker@parent`). | Tells the person, a role and a worker apart. |
| `client` | None: the client shows it. | Tells the clients and the accounts apart. |
| `model` | Small: it is the model at the start of the session. | Tells the providers and the models apart. |
| `type` | None: almost always `interactive`. | Tells a person's session from a headless, scheduled or delegated one. |
| `date` | Small: each client shows the date of a session. | Useful in a list across clients. |

| Value | Fields | Example |
| --- | --- | --- |
| no setting, or `full` | all | `[laptop/my-app] fix(ui): Align the captions · sam · claude-cli · anthropic/sonnet-5-6 · interactive · 2026-12-31` |
| `short` | `project` | `[my-app] fix(ui): Align the captions` |
| names with commas, for example `project,date` | the named fields, in the sequence of the full form | `[my-app] fix(ui): Align the captions · 2026-12-31` |
| `none` | no field | `fix(ui): Align the captions` |

- The variable `RASPY_TITLE_FIELDS` gives the value. For Claude Code, the `env` block of `~/.claude/settings.json` is
  a good place: `{"env": {"RASPY_TITLE_FIELDS": "short"}}`. For Codex, Pi and Antigravity, set it in the environment of the shell, or use the file.
- Without the variable, `fields` in the file `~/.config/raspy/title.json` gives the value: `{"fields": "short"}` or
  `{"fields": ["project", "date"]}`.
- A name that is no field is ignored. A setting with no good name gives the full form.
- `ai-title format`, `check` and `parse`, the three hooks and the Pi extension follow the setting.
  `ai-title fields` prints the active fields.
- A title in a different form does not conform. After a change of the setting, a hook changes the title of a session
  to the new form on its next prompt.
- With `host` and `project`, the title starts with `[host/project]`; with one of them, `[project]` or `[host]`.

## The fields

| Field | Value |
| --- | --- |
| `host` | Short host name where the session runs (`laptop`), or `web` for ChatGPT and claude.ai. |
| `project` | Repository name (a worktree names its main repository), `home`, or `none`. |
| `purpose` | Engineering kinds (`PURPOSES` in `lib/raspy_sessions/naming.py`: `feat`, `fix`, `refactor`, `docs`, `test`, `chore`, `loop`, `review`, `spike`, `forensics`, `ops`), or `chat`, `plan`, `research`, `write`, `admin`, `learn`, `personal`. |
| `area` | Commit scope for engineering; a one-word topic otherwise (`travel`, `acme`). `misc` when unknown. |
| `Description #ref` | Sentence case. `#ref` is the pull request or issue number when one exists. `purpose(area): Description #ref` is at most 80 characters. |
| `who` | Person or agent that started the session: the launcher's `RASPY_SESSION_WHO` (for example `worker@parent`), else a `who` of the form `worker@parent` that the title already holds, else the agent of a main session that Claude Code started with `--agent NAME`, else the Unix user. |
| `client` | The name of the program. The hooks give `claude-cli`, `claude-desktop`, `claude-sdk`, `claude-vscode`, `codex-cli`, `codex-exec`, `codex-vscode`, `codex-app`, `pi` and `antigravity`. There is no list of permitted clients: `ai-title format --client` takes each name. `:account` follows when a launcher names an account in `RASPY_SESSION_ACCOUNT` (`claude-cli:acme`). |
| `provider/model` | Information only: what the client reports. Examples: `anthropic/opus-5-5`, `openai/gpt-5-codex`, `openrouter/kimi-k2.6`, `qwen3`. No provider and no model is required, refused or assumed. With no known provider, the field is the model. With no known model, the title has no model field. A launcher can set `RASPY_SESSION_PROVIDER` and `RASPY_SESSION_MODEL`. Without them the Claude Code hook takes the model from the hook input, `ANTHROPIC_MODEL`, the command line of the client (Linux only), the transcript, then `settings.json`; it gives the provider `anthropic` only when the model name holds `claude`. The Codex hook takes the provider and the model from the thread record. The Pi extension takes them from Pi. The Antigravity hook takes the model from the hook input; `auto` is no model. The model is the one at session start. |
| `type` | `interactive`, `headless`, `subagent`, `seat`, `loop`, `scheduled`, `web` (ChatGPT, claude.ai), `cloud`. A launcher can set `RASPY_SESSION_TYPE`; without it a hook gives `interactive`, `headless` or `subagent`. |
| date | Date the session started. |

Example: `[laptop/raspy] feat(platform): Unify session naming · sam · claude-desktop · anthropic/opus-5-5 · interactive · 2026-11-06`.

- A launcher, where a machine has one, can set `RASPY_SESSION_WHO`, `RASPY_SESSION_ACCOUNT`, `RASPY_SESSION_PROVIDER`,
  `RASPY_SESSION_MODEL` and `RASPY_SESSION_TYPE` when it starts an agent. No variable is necessary.
- A session that another agent starts (a spawned worker, a delegated session, a cloud task)
  uses type `subagent` and `who` = `<worker-handle>@<parent-handle>`, for example
  `renamer@session-naming`. The parent sets the title right after the start, or tells the child to set it, to the output of
  `ai-title format '<purpose(area): Description>' --client claude-desktop --type subagent --who <worker>@<parent> --cwd <its folder>`.
  The sign in `who` is the usual `@`; the full-width sign U+FF20 that a client can store is read as `@`.
- The hook of the child keeps that title. The rule: a `who` of the form `<worker>@<parent>` in the title makes the
  session a child, so the hook keeps that `who` and gives the type `subagent`. The hook sets host, project, client,
  model and date from its own data, and it tells the model the exact title when one of them differs. A `who` with
  no `@`, or a type with no such `who`, is not kept. With a setting that leaves `who` and `type` out, the title of
  a child has the selected fields only.
- Hooks and extensions add the context fields. A model changes only `purpose(area): Description #ref`;
  except for the `who` of a child, it never changes host, project, who, client, model, type or date. In the Claude desktop app it sends the full title that the hook gives it, because the app shows the title the tool sent. The Claude hook wraps a bare
  `purpose(area): ...` title (and repairs a damaged full title) on the next prompt. A title with no
  model-written part is replaced once per session, from the first prompt; injected client text such as
  "You are operating in a git worktree" is skipped.
- A title with no purpose gets a first guess of the purpose and the area from the branch and the words
  (`ai-title guess`). The model of the session corrects the guess. `chat` and `misc` are for sessions where
  no evidence points elsewhere.
- Do not put secrets, account identifiers, customer data, raw prompts or billing details
  in `what`. The formatter redacts obvious tokens; that is a backstop, not permission.
- Preserve native session/thread IDs, account selection, ownership and worktree bindings.
  Naming does not take over a session, resume it, change its scope, or authorize execution.
- `ai-title check` reports titles that do not conform.

## Use the owning runtime

| Surface | Supported path and boundary |
| --- | --- |
| Claude desktop (Code tab) | Load the deferred tool `mcp__ccd_session_mgmt__set_session_title` with ToolSearch, then call it with `session_id: "self"` and the full title the hook gives, with only `purpose(area): Description #ref` changed. A `PostToolUse` hook on that tool records the middle part; when the model sent a title without the other fields, or a middle part that is not standard, it tells the model the exact title to send again. The `Stop` hook blocks the end of a turn (at most twice in a session) until such a title exists and passes `naming.style_problems`. The switch `RASPY_TITLE_STOP_BLOCK=0`, or `"stop_block": false` in `~/.config/raspy/title.json`, stops this block; the hook then keeps the title that it guessed until the model or the person renames the session. The app can put back its own old copy of a title; the hook reads the last short-form rename from the transcript and writes it again on each prompt. No hook event after a prompt can set a title, so an old title can show until the next prompt. |
| Claude Code CLI | Installed CLI `-n/--name` sets a new session's display name. The interactive `/rename` command is a user-facing native control; do not assume an agent can invoke slash commands as tools. |
| Codex | New threads are named by `hooks/codex-session-title.py` (SessionStart, UserPromptSubmit, PostToolUse, Stop) through the app-server control socket `~/.codex/app-server-control/app-server-control.sock`: WebSocket, JSON-RPC `thread/name/set`, the call that `/rename` and the desktop app use. It reads the thread table read-only to find the client (`cli`, `exec`, `vscode`, desktop app, subagent), never writes SQLite, never changes a conforming title and skips resumed threads. PostToolUse only wraps a model-written `purpose(area): Description`, so a long turn gets the full title at once. A spawned thread has no user prompt: its title comes from `agent_path`, and its who is `<nickname>@<parent area>`. `ai-title install` lists the hook in `~/.codex/hooks.json`. Codex runs a hook only after you accept it in its hook review. |
| Pi | `pi/session-title.mjs` names a new session on `session_start` and on the first input, sets the terminal title, and gives the agent a `session_title` tool. `ai-title install` copies it to `~/.pi/agent/extensions/session-title.ts`. A launcher of a machine can load it with a `who`. |
| Antigravity | `hooks/antigravity-session-title.py` runs on `PreInvocation`, at the first model call of a turn. It reads the title from the local conversation service of the client (`GetConversation`, the field `annotations.title`) and sets it with `UpdateConversation`, the record that `/rename` changes. The client gives the address in `ANTIGRAVITY_LS_ADDRESS` and `ANTIGRAVITY_CSRF_TOKEN`; the hook uses only an address of this computer. It never changes a conforming title, and it gives the other fields to a middle part that the model or a person wrote. A conversation with a parent gets the type `subagent`. When the hook process has no address, the hook adds one message on `SessionStart` that tells the model to run `ai-title name "purpose(area): Description #ref"` in its shell. `ai-title install` writes the named hook `raspy-title` into `~/.gemini/config/hooks.json`. This path follows the documents in the client (agy 1.6.7); it was examined with a stand-in for the service, not with a live client. |
| VS Code / other clients | Use the client's exposed native naming action if available. Otherwise retain its automatic title or suggest a concise title; do not invent a rename API. |

Confirm the returned label/title after a native operation when that interface supports a
read. Report an unavailable control accurately; do not claim successful native naming from
an index update, message send, terminal title or instruction alone.

## Launchers

raspy holds no launcher. A launcher of a machine builds its title with `bin/ai-title format` and can export
`RASPY_SESSION_WHO`, `RASPY_SESSION_ACCOUNT`, `RASPY_SESSION_PROVIDER`, `RASPY_SESSION_MODEL` and `RASPY_SESSION_TYPE`.
No variable is necessary.

## State

The Claude Code hook keeps one to three small files for each session in `~/.local/state/raspy-naming/titled/`
(`XDG_STATE_HOME` moves the folder): a marker, the last middle part that the model set, and the count of stop
blocks. For each new session it removes the files that are older than 30 days.

## References

- [Claude Code CLI reference](https://code.claude.com/docs/en/cli-reference) and
  [interactive mode](https://code.claude.com/docs/en/interactive-mode).
- [Codex app-server](https://developers.openai.com/codex/app-server), `thread/name/set`.
- The hook document and the conversation service document that the Antigravity client holds.

These controls are version-dependent. Check the installed interface before expanding the
integration; naming must not weaken sandboxes, change credentials, or create another service.
