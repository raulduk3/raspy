#!/usr/bin/env python3
"""Claude Code SessionStart hook of the plugin: tell the agent the rules that the guards apply here.

With the plugin alone no instruction file names the tiers, so an agent would learn each rule from a refusal. This hook
gives a short text: the tier of the repository, its source, how the owner changes it, and what the guards refuse.
Input: the hook input on stdin (JSON with cwd). Output: the JSON answer of a SessionStart hook. It never fails a start.

A machine whose settings hold the hooks sets RASPY_HOOKS=settings and gives the full session entry in its instruction
file, so this hook does not run there.
"""
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'lib'))
from raspy_rules import tiers  # noqa: E402

MACHINE_RULES = (Path('/etc/raspy/guard.d'), Path.home() / '.config/raspy/guard.d')   # docs/machine-rules.md
COMMON = (
    'git add of a file with a secret name (.env, *.pem, a private key), and a change of such a file that exists. A read '
    'of it is not refused: do not copy its content into a reply, a log or a commit',
    'rm of a home folder or a system folder',
    'a worktree or a clone in /tmp',
)
GIT = (
    'a force push, git rebase, git reset --hard, git commit --amend, and --no-verify',
    'a push of a wip/ branch, and a change of core.hooksPath',
    'a change of the tier: the line `Source control tier` of AGENTS.md and the registry of the tiers belong to the owner',
    'gh pr merge, ready and approve: the owner does these',
    'a move of HEAD in a worktree where a different live agent works, and a delete of the worktree or branch of a '
    'different session',
)
BRANCHES = (
    'a push of main, master or develop, a git push with no branch name, and a merge into one of these branches. Make a '
    'branch type/short-description, push it with git push -u origin <branch>, and open a pull request. The owner merges')
FORK = ('a push of main, master or develop, a git push with no branch name, and a merge into one of these branches. This '
        'repository is a fork: keep the work on one local/* patch branch, never push upstream and open no pull request')
TRUNK = ('a push of develop, and a merge into main or master that is not --ff-only. At this tier a push of main or master '
         'is permitted')
ATTRIBUTION = ('a commit, a pull request or an issue with a Co-Authored-By line of a tool or a generated-with line, and a '
               'branch with the name of a tool, such as claude/ or codex/. This rule wins over a default of the client')


def text(folder):
    record = tiers.resolve(folder)
    tier, off = record['tier'], 'git' in record['off'].split(',')
    parts = ['The plugin rules of raspy guards this session. A hook refuses a forbidden command before it runs and gives '
             'the reason. Do not work around a refusal: tell the user, who can run the command in a terminal.']
    rules = []
    if tier != '0':
        parts.append(tiers.note(record))
        if off:
            parts.append('The Git rules are off for this repository (off=git in the registry).')
        else:
            rules += [{'1': TRUNK, '4': FORK}.get(tier, BRANCHES), *GIT] + ([ATTRIBUTION] if tier == '3' else [])
    parts.append('The guards refuse:\n' + '\n'.join(f'- {rule}.' for rule in (*rules, *COMMON)))
    if any(folder.is_dir() and any(folder.glob('*.rule')) for folder in MACHINE_RULES):
        parts.append('This machine adds its own rules. The refusal gives the reason.')
    parts.append('The user can type /rules:develop for the full session entry: the context, the output format and the '
                 'source control rules.')
    return '\n\n'.join(parts)


def main():
    try:
        given = json.load(sys.stdin)
        cwd = given.get('cwd') if isinstance(given, dict) else None
        answer = text(cwd if isinstance(cwd, str) and os.path.isdir(cwd) else os.getcwd())
    except (ValueError, OSError) as error:
        print(f'raspy: no rules at the session start: {error}', file=sys.stderr)
        return 0
    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'SessionStart', 'additionalContext': answer}}))
    return 0


if __name__ == '__main__':
    sys.exit(main())
