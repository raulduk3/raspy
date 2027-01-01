### Visual parity

**You own pixel-exact equivalence. The baseline is the specification. Do not change it.** Verify with an image diff, not by eye.

1. Make the baseline before any migration: a harness that takes screenshots of the component in each state, and of the target when you match two implementations. With no baseline, make no parity claim.
2. Do not change the harness or the baseline. Do not restructure a component to make a diff pass. If the baseline looks wrong, stop and ask the owner.
3. Migrate shared primitives first. Then migrate one component at a time, each in its own worktree with one worker (the principle **Separate Before Serializing Shared State**).
4. Diff each component against its baseline on the real surface (the skill `run` or the browser tools of the client). A diff that is not zero fails. Examine the pixel delta and repeat until the diff is zero.
5. Run the playbook `opening-a-pr` for each component or safe batch.

**Reply:** the components migrated, the diff result for each, the baseline harness location, what remains.
