# Session naming

One contract for what a session is called and what is recorded about it. A session has a
**title** (what it is about, below) and **launch facts** (who ran it, where, on what). The
title is set through the owning runtime; the launch facts are recorded by the launcher in
the [session index](session-index.md). Neither is a file name.

## Launch facts

| Fact | Meaning | Recorded by |
| --- | --- | --- |
| owner | `user` (the owner, with his roles Engineer and Ops) or the agent `assistant`; `ops` and `engineer` only on an old session of the removed users | the index, from the home it read |
| runtime | `claude`, `codex`, `pi` | the index adapter |
| place | the working directory (`cwd`) | the native record |
| kind | `chat` (owner present), `work`, `run` (unattended) | `agent-run` of the server, via `ingest --launch` |
| portal | `term`, `desk`, `phone`, `none` | `agent-run` of the server |
| model, account | the model and the account the launch resolved | `agent-run` (account from the resolver); else the transcript |
| when | first and last timestamps in the transcript | the index, from the transcript |

`ai-session list` and `show` print these; `list --owner AGENT` and `--search` find by them.

# Automatic session naming

All agents and contexts may name **their own session** automatically when the task becomes
clear, and refresh their own generated title when scope materially changes. This includes
Assistant in Pi, Engineer and Ops in Claude Code, OpenRig control seats, Claude Code, Codex, editor chats, delegated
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
| `who` | Person or agent that started the session: the launcher's `RASPY_SESSION_WHO` (`loop#12`, `workers-issue-12@dev`), else the role of a main session that Claude Code started with `--agent engineer` or `--agent ops`, else the Unix user (`owner`, `assistant`). |
| `client` | `claude-cli`, `claude-desktop`, `claude-sdk`, `claude-vscode`, `claude-ai`, `codex-cli`, `codex-exec`, `codex-vscode`, `codex-app`, `chatgpt`, `pi`, `zed`, `copilot`, `vscode`. Add `:account` for a non-default account (`claude-cli:acme`). |
| `provider/model` | `anthropic/opus-5-5`, `openai/gpt-5-codex`, `openrouter/kimi-k2.6`, `local/...`. Launchers set `RASPY_SESSION_PROVIDER` and `RASPY_SESSION_MODEL`. The model is the one at session start. |
| `type` | `interactive`, `headless`, `subagent`, `seat` (OpenRig), `loop`, `scheduled`, `web` (ChatGPT, claude.ai), `cloud`. Launchers set `RASPY_SESSION_TYPE`. |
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
| Pi roles | The role launcher may give a new conversation its title (`ai-session conversation create --title`). Check the installed Pi for a native session-name control before using one. |
| OpenRig | Name the underlying harness conversation through a supported control. Rig names, seat IDs, member labels and native conversation titles are distinct; changing one does not prove the others changed. |
| VS Code / other clients | Use the client's exposed native naming action if available. Otherwise retain its automatic title or suggest a concise title; do not invent a rename API. |
| Filesystem index | `ai-session title` is an **index-only** display override. See [Session index](session-index.md). It never renames a native conversation. |

Confirm the returned label/title after a native operation when that interface supports a
read. Report an unavailable control accurately; do not claim successful native naming from
an index update, message send, terminal title or instruction alone.

## Launchers

Every launcher builds its title with `bin/ai-title format` and exports `RASPY_SESSION_WHO`,
`RASPY_SESSION_ACCOUNT`, `RASPY_SESSION_PROVIDER`, `RASPY_SESSION_MODEL` and `RASPY_SESSION_TYPE`.

- **Loop headless worker** (`skills/implement/scripts/implement.sh`): purpose from the branch kind, area from
  the first issue scope path (then an `area:` label, then `repo`), who `loop#<issue>`, type `loop`.
  The title is one argv for `claude --name`, never shell code. `worker-run.py` passes the
  `RASPY_SESSION_*` names to the worker. `resume` starts a new attempt; it does not rename or resume an
  existing native conversation.
- **OpenRig seats** (`ol-workspace`, a command of the teams, not in this plugin): who is the seat name, type `seat`. OpenRig builds the
  harness command and always passes the seat name as `--name`, so a seat title is not set at launch.
  The environment goes into `<cwd>/.claude/settings.local.json` (Claude only; Codex has no
  per-seat environment). Hooks and the renamer set the title. The tmux window is renamed to
  `project:purpose(area)`; the rig and tmux session names stay.
- **Pi roles** (`bin/ai`, and the role launcher of the machine, which is not in this plugin): the stored conversation title is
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
  Host is `cloud`, client is `claude-ai`. Rig seats use type `seat` and the seat name
  (`role@rig`) as who. Other cloud sessions use who `owner` and type `cloud`. Renaming keeps a
  session archived.
- New web chats are named by hand or by running this procedure again. No hook names them.

## References

- [Claude Code CLI reference](https://code.claude.com/docs/en/cli-reference) and
  [interactive mode](https://code.claude.com/docs/en/interactive-mode).
- [Codex app-server](https://developers.openai.com/codex/app-server), `thread/name/set`.

These controls are version-dependent. Check the installed interface before expanding the
integration; naming must not weaken sandboxes, change credentials, or create another service.

## Machines without the platform

A machine without the machine layer release (for example the laptop, the owner's desktop)
gets the same naming from one self-contained installer. It needs only `python3`.

1. On the server, write the installer: `bin/ai-title-bundle > ~/.local/share/raspy-naming/naming-install.py`.
2. On the other machine, run: `ssh server 'cat ~/.local/share/raspy-naming/naming-install.py' | python3 - install`.
3. Check it: `python3 ~/.local/share/raspy-naming/bin/ai-title check "<a title>"`, or run the
   installer again with `status` in place of `install`.

The installer puts the formatter and hooks in `~/.local/share/raspy-naming`. It adds the
Claude Code hook to `~/.claude/settings.json` and to each `~/.claude-accounts/*/settings.json`.
The Claude Code CLI, the desktop app and the IDE extensions read these files. It adds the Codex
hook to `~/.codex/hooks.json`, and the naming rule and the owner's words
(`owner-words.md` of the session entry, see "Owner words" below) to each global prompt file. It keeps all other
settings, backs up each changed file to `~/.local/state/raspy-naming/backup/`, and is safe
to run again after an update.

### Client machines: all the portable rules (the laptop)

On a client machine, local agents (the Claude desktop app, Claude Code, Codex and pi) must follow
the same rules as on the server. Zed needs nothing here: it opens projects on server over SSH and
reads the server's homes. Use the client installer in place of `naming-install.py`. It does all that
`naming-install.py` does, and it also adds these portable parts:

- the STE writing standard from `ste100.md` of the session entry, in its `ste100: begin/end` markers, in
  each global prompt file;
- the commit rule, and this rule: "Engineering work on a platform repository runs on server over SSH";
- the Claude Code PreToolUse guard (`hooks/pre-tool-use-guard.sh`) in each Claude Code home;
- the global git hooks (`hooks/git`) through `git config --global core.hooksPath`.

It leaves out the parts that need the server: `raspy-implement`, the `/opt` release, the platform skills and
the accounts. It does not change the Codex sandbox or approval settings, or any credential.

1. On the server, write the installer: `bin/ai-title-bundle --client > ~/.local/share/raspy-naming/client-install.py`.
2. On the Mac, read the changes first: `ssh server 'cat ~/.local/share/raspy-naming/client-install.py' > ~/client-install.py`.
3. On the Mac, run it: `python3 ~/client-install.py install`.
4. Read the notes that it writes to stderr. Fix each note by hand, then run step 3 again.
5. Check it: `python3 ~/client-install.py status`. It writes `ok` when every part is in place.
6. Restart the Claude desktop app, Claude Code and Codex, so that they read the new files.

The installer replaces the `naming-install.py` block with its own block, so each prompt file has
one copy of the title rule. It wraps STE text that has no markers in the markers only when the text
is the same as `ste100.md` of the session entry. Otherwise it leaves the text and writes a note. It sets
`core.hooksPath` only when it is unset, names a folder of this installer or points into an install of raspy or of the machine layer. A repository that the
Mac's `~/.config/raspy/repos.conf` does not name is tier 3, so the guard and the git hooks
apply the strictest rules there. Backups go to `~/.local/state/raspy-naming/backup/`.

## Owner words

`owner-words.md` of the session entry gives each of the owner's short words one meaning, and holds the
ask-first rule. It is the one source file. The owner decides each meaning.

The word list and the writing standard of an owner are personal, so no plugin holds the `owner-words.md` or the
`ste100.md` of a machine. The plugin `rules` holds only the form of a word list, as an example, beside its public
session entry.
`ai-title-bundle` reads them from the folder that `RASPY_SESSION_ENTRY` names, for example
`RASPY_SESSION_ENTRY=$RASPY_MACHINE_HOME/skills/develop`. Without the variable or a
file, the bundle has no owner words (with `--client`, no writing standard) and writes a note to stderr.

| Machine | Claude Code | Codex | Pi |
| --- | --- | --- | --- |
| the server (platform release) | `ai-guardrails install` puts `@$RASPY_MACHINE_HOME/skills/develop/owner-words.md` in the block of `~/.claude/CLAUDE.md` and of each `~/.claude-accounts/*/CLAUDE.md`. An activation updates it. | `ai-guardrails install` puts the text in the block of `~/.codex/AGENTS.md`. | `ai-guardrails install` puts the text in the block of `~/.pi/agent/APPEND_SYSTEM.md`. |
| A machine without the platform | `naming-install.py` (from `bin/ai-title-bundle`) puts the text in its block of `~/.claude/CLAUDE.md`. | The same, in `~/.codex/AGENTS.md`. | The same, in `~/.pi/agent/APPEND_SYSTEM.md`, when `~/.pi/agent` exists. |

Codex and Pi have no include, so they get a copy of the text. Antigravity reads the file of Codex where its rules link `~/.gemini/AGENTS.md` exists. `ai-guardrails status` and
`naming-install.py status` report a copy that is out of date. After a change to the word list,
do these steps:

1. On the server, activate the release, then run `ai-guardrails install` for each home.
2. Write the installer again: `bin/ai-title-bundle > ~/.local/share/raspy-naming/naming-install.py`.
3. On each other machine, run the installer (see "Machines without the platform").

To prove it, open a new session of each agent and ask "what does push mean?".

`ai-prompt-verbs --project <part of the path>` counts the vague verbs in the local Claude, Codex
and Pi prompts. `--since` and `--until` set a time window. `--save rows.jsonl` keeps the rows,
and `--rows rows.jsonl` counts them again. The extraction rules are in
`lib/raspy_sessions/prompt_verbs.py`.
