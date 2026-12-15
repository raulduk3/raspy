#!/usr/bin/env bash
# tidy-all: run `loop.sh tidy <repo> --apply` for every repository in repos.conf (SRS-SC-13).
# The daily user timer runs it (integrations/systemd/raspy-loop-tidy.timer). tidy bundles each ref
# before it deletes it, and keeps the rig worktree, the worker slots and every dirty worktree.
set -u
here="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
# The settings folder had the name ~/.config/dev-platform before, and the variable DEV_PLATFORM_REPOS. A home that has
# only the older folder keeps it; the older variable is read when the new one is not set.
settings_dir="$HOME/.config/raspy"; [ -d "$settings_dir" ] || [ ! -d "$HOME/.config/dev-platform" ] || settings_dir="$HOME/.config/dev-platform"
CONF="${RASPY_REPOS:-${DEV_PLATFORM_REPOS:-$settings_dir/repos.conf}}"
[ -f "$CONF" ] || { echo "tidy-all: no $CONF"; exit 0; }
status=0
while read -r repo _; do
  case "$repo" in ''|'#'*) continue ;; esac
  echo "== $repo"
  OL_PORTAL=unit RASPY_LOOP_TIDY_UNIT=1 DEV_LOOP_TIDY_UNIT=1 bash "$here/loop.sh" tidy "$repo" --apply </dev/null || status=1
done < "$CONF"
exit "$status"
