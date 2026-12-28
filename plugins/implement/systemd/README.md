# User timers

`raspy-implement-tidy.timer` runs `skills/implement/scripts/tidy-all.sh` each day at 04:30. The script runs
`implement.sh tidy <repo> --apply` for each line in `repos.conf`. Tidy bundles each ref first. It keeps
the rig worktree, the worker slots, every worktree with changes, the base and each trunk in the
`keep=` field of the `repos.conf` line.

Install it as the owner:

```bash
mkdir -p ~/.config/systemd/user
ln -sf /opt/raspy/current/plugins/implement/systemd/raspy-implement-tidy.service ~/.config/systemd/user/
ln -sf /opt/raspy/current/plugins/implement/systemd/raspy-implement-tidy.timer ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now raspy-implement-tidy.timer
```
