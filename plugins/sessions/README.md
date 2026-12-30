# sessions

A title in one format for each session of a coding agent (Claude Code, Codex and Pi), and the account commands. An Antigravity session keeps its automatic title.

The tool needs Python 3. It uses no package outside the standard library. The Pi extension needs Node.

## What the plugin adds

| Part | What it does |
| --- | --- |
| `bin/ai-title` | Formats and checks a session title. See [docs/session-naming.md](docs/session-naming.md). |
| `bin/ai-title-bundle` | Writes one installer of the session titles, the guard and the Git hooks for a machine without the tools. It needs the plugin `rules`. |
| `hooks/session-title.py` | The Claude Code hook that gives each new session a title. `hooks/hooks.json` registers it. |
| `hooks/codex-session-title.py` | The same hook for Codex. `ai-guardrails install` of the plugin `rules` links it into `~/.codex/hooks`. |
| `pi/session-title.mjs` | The same function for Pi. `ai-guardrails install` copies it to `~/.pi/agent/extensions/session-title.ts`. |
| `bin/ai-account` | The account registry and the resolver: which account a new session gets. |
| `bin/ai-usage` | What each account has left, from the one usage record. |

## Commands

```
ai-title format 'fix(ui): Align the captions' --client claude-desktop
ai-title check TITLE
ai-account list
ai-usage
```

## Tests

```
python3 -m unittest discover -s tests -p 'test_*.py'
node pi/check-session-title.mjs
```
