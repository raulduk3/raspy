#!/usr/bin/env bash
# The command guard: refuse the shell commands an agent must never run. The rules are the same for each client. A
# client with hooks of this form runs the script itself; Pi and Antigravity run it through a wrapper of this plugin.
#
#   pre-tool-use-guard.sh [--rules DIR] < hook input
#
# Reads the hook input on stdin (JSON with tool_name, tool_input.command, cwd and, for a terminal tool, the
# folder tool_input.cwd), exits 2 with the reason on stderr to block, exits 0 to allow. --rules names the one folder
# of the machine rules, for a test. No variable moves that folder: a session could then turn the rules off.
# Blocked, regardless of repository:
#   - git push to develop, main or master, in any spelling (`git push origin develop`, refspecs
#     such as HEAD:refs/heads/main, x:main, +ref, `git -C dir push`), except at tier 1, where a
#     non-force push of main or master is allowed (the git pre-push hook checks fast-forward). A push
#     of develop is refused at tier 1 also;
#   - a push of a wip/ branch, at every tier;
#   - force pushes, and history rewrites of anything shared: push --force*, rebase, reset --hard,
#     commit --amend, filter-branch;
#   - git merge while main, master or develop is the current branch, and gh pr merge, ready and
#     approve, and a gh api call that merges;
#   - --no-verify on commit or push, and a change of core.hooksPath (a read passes);
#   - git branch -D, git worktree remove and git clean aimed at another worktree than the own one;
#   - checkout, switch, merge, reset, pull, cherry-pick, revert and stash pop/apply in a worktree
#     where another live agent process has its working directory (a shared bench);
#   - rm of the root, a system folder of the first level, the home or the folder of the homes, and of all
#     the content of one of them; git add of a file with a secret name (.env, a private key, a key store);
#   - a change of the source control tier: a commit that changes the line `Source control tier` of AGENTS.md, and a
#     command that writes that line or the registry of the tiers. Only the owner changes a tier;
#   - a git worktree or clone in /tmp, /dev/shm or /run/user: often memory, and swept;
#   - each command that a rule of the machine refuses (docs/machine-rules.md).
# The git and gh rules live in hooks/guard_git.py, and the delete rule and the secret file rule in
# hooks/guard_files.py. They match command words, not text in quotes.
# Tier 3 repositories (and a checkout that no source gives a tier) also refuse tool or model attribution, of each
# tool, and a push of a branch with the name of a tool. The tier comes from lib/raspy_rules/tiers.py.
# An operator who needs one of these runs it in a terminal, not through the agent.
set -euo pipefail

rule_folders=(/etc/raspy/guard.d)
[ -z "${HOME:-}" ] || rule_folders+=("$HOME/.config/raspy/guard.d")
[ "${1:-}" != --rules ] || rule_folders=("${2:?}")

input="$(cat)"
command="$(printf '%s' "$input" | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d.get("tool_input",{}).get("command",""))' 2>/dev/null || true)"
[ -n "$command" ] || exit 0

# The folder of the command: the terminal tool gives its own folder (tool_input.cwd, when it is a full path);
# each other tool runs in the folder of the session.
cwd="$(printf '%s' "$input" | python3 -c 'import json,sys; d=json.load(sys.stdin); own=d.get("tool_input",{}).get("cwd"); print(own if isinstance(own,str) and own.startswith("/") else d.get("cwd",""))' 2>/dev/null || true)"

# The tier of the repository. Tier 3 gets the professional rules. A path with no tier, and a
# lookup that fails, count as tier 3.
# macOS before 12.3 has no `readlink -f`.
real_path() { readlink -f "$1" 2>/dev/null || python3 -c 'import os,sys; print(os.path.realpath(sys.argv[1]))' "$1"; }
guard_dir="$(dirname "$(real_path "$0")")"
tiers_py="$guard_dir/../lib/raspy_rules/tiers.py"
tier=3
if [ -f "$tiers_py" ]; then
  found_tier="$(python3 -I "$tiers_py" --field tier "${cwd:-$PWD}" 2>/dev/null || true)"
  case "$found_tier" in 1|2|3|4) tier="$found_tier" ;; esac
  found_off="$(python3 -I "$tiers_py" --field off "${cwd:-$PWD}" 2>/dev/null || true)"
fi
professional=0
[ "$tier" = 3 ] && professional=1
# Where the registry line turns the Git rules off, the rules of a professional repository do not apply.
case ",${found_off:-}," in *,git,*) professional=0 ;; esac

refuse() {
  printf 'raspy guard: %s\n' "$1" >&2
  exit 2
}

# Normalize whitespace for matching; keep the original for messages.
flat="$(printf '%s' "$command" | tr '\n' ' ' | tr -s ' ')"

# Match git's common global options too.
flat="$(printf '%s' "$flat" | python3 -c '
import re,sys
s=sys.stdin.read()
arg=r"(?:\"[^\"]*\"|\x27[^\x27]*\x27|[^ ;&|]+)"
s=re.sub(r"\bgit\s+(?:(?:-C|-c|--git-dir|--work-tree)\s+"+arg+r"\s+)+", "git ", s)
print(s)
')"

# Git and gh rules. The helper reads shell words, so text in quotes and search patterns never
# matches. It runs with the tier lookup of the repository that the command names.
guard_status=0
guard_reason="$(printf '%s' "$command" | python3 -I "$guard_dir/guard_git.py" --cwd "${cwd:-$PWD}" 2>/dev/null)" || guard_status=$?
case "$guard_status" in
  0) ;;
  2) refuse "$guard_reason" ;;
  *) refuse "the git rule helper could not run, so this command is refused" ;;
esac

# A checkout in memory: /tmp, /dev/shm and /run/user are often RAM (tmpfs), and /tmp is swept, so a
# worktree there can use the memory of the machine and can lose uncommitted work.
if printf '%s' "$flat" | grep -Eq '(^|[;&|] *)git +(worktree +add|clone)\b[^;&|]*[ =]["\x27]?(/tmp|/dev/shm|/run/user)(/|["\x27 ]|$)'; then
  refuse "no worktree or clone in /tmp, /dev/shm or /run/user (memory, and swept); put a worktree in a folder of its repository that Git ignores, and a clone in the folder of your projects"
fi

# Tier 3 repositories: no tool or model attribution reaches the ledger.
if [ "$professional" = "1" ]; then
  # The tier in one sentence: its source and how the owner changes it (lib/raspy_rules/tiers.py, the field note).
  tier_note() { python3 -I "$tiers_py" --field note "${cwd:-$PWD}" 2>/dev/null || true; }
  ghost="no tool or model attribution reaches the history of a tier 3 repository"
  attribution='co-authored-by:.*(anthropic|openai|claude|codex|copilot|chatgpt|gemini|antigravity|cursor|devin|aider|\[bot\]|noreply@)|(^|[^a-z])generated with'
  if printf '%s' "$flat" | grep -Eq '(^|[;&|] *)git +(-C +[^ ]+ +)?commit\b' && printf '%s' "$flat" | grep -Eiq "$attribution"; then
    refuse "$ghost: remove the Co-authored-by line or the generated-with line of the commit. $(tier_note)"
  fi
  if printf '%s' "$flat" | grep -Eq '(^|[;&|] *)gh +(pr +(create|edit|comment)|issue +(create|comment|edit))\b' && printf '%s' "$flat" | grep -Eiq "$attribution"; then
    refuse "$ghost: remove the Co-authored-by line or the generated-with line of the pull request or issue text. $(tier_note)"
  fi
fi

# The rules that the machine adds (docs/machine-rules.md): each file NAME.rule of the system folder, then of the folder
# of the user. A rule gets the command on stdin. Status 0 permits it, and status 2 refuses it with the reason on
# stdout. Each other status refuses the command: a rule that cannot run is no rule.
for folder in "${rule_folders[@]}"; do
  if [ -d "$folder" ] && ! { [ -r "$folder" ] && [ -x "$folder" ]; }; then
    refuse "the rules of this machine in $folder cannot be read, so this command is refused"
  fi
  for rule in "$folder"/*.rule; do
    [ -e "$rule" ] || [ -L "$rule" ] || continue
    rule_status=0
    rule_reason="$(printf '%s' "$command" | RASPY_GUARD_CWD="${cwd:-$PWD}" RASPY_GUARD_TIER="$tier" "$rule" 2>/dev/null)" || rule_status=$?
    case "$rule_status" in
      0) ;;
      2) refuse "${rule_reason:-a rule of this machine refuses this command} (rule of this machine: $rule)" ;;
      *) refuse "the rule $rule of this machine could not run (status $rule_status), so this command is refused" ;;
    esac
  done
done

exit 0
