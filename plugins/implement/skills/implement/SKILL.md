---
name: implement
description: "Implement the issues of one goal: one subagent for each issue in its own worktree, one goal branch, and one review at the end. Each issue changes the specification, the code and the tests together. Use for 'implement the issues', 'implement the goal' or 'build this'."
---

# implement

Build the issues of one goal on one goal branch. You coordinate. Subagents write the code. Where the client
has no subagents, build the issues yourself, one after the other, and do the review of step 6 in a new session.

1. **Read.** Read the goal and its issues on the tracker of the repository (the skill `intake` says
   where they are). Keep only the issues that the owner selected, that an agent can finish alone and that
   no open issue blocks.
2. **Branch.** Find the tier: the line of the repository in `~/.config/raspy/repos.conf`, else the line `Source control tier: N` of `AGENTS.md` in the repository root, else tier 3.
   Make one goal branch from the base: `type/short-description`. The base is the branch in the `repos.conf` line,
   else `develop` at tier 3 where that branch exists, else the default branch. At tier 1 the goal branch is
   local: you never push it, and step 7 moves the base to it. At tier 4 its name is `local/short-description`.
3. **Fan out.** Start one subagent for each issue that can start now, all in one message, each in its
   own git worktree cut from the goal branch. Issues that touch the same files run one after the
   other. The brief of a subagent holds: the issue text, the parent goal, the check command, and these
   rules:
   - Change the specification items that the issue names, the code and the tests in the same commits.
     Where the repository has a specification, edit its files directly, then run `raspy-spec check`.
   - Write a test that fails first, then the code that makes it pass, one behavior at a time.
   - Run the check of the repository before the report.
   - Commit on the branch of the worktree. Do not push.
   - Report done or blocked, with the output of the check.
4. **Join.** Where an issue asks for a review of the owner, show the result and wait for the yes. Merge each
   finished branch into the goal branch, one at a time. Run the check after
   each merge. Send a conflict or a failed check back to a subagent with the output.
5. **Repeat** steps 3 and 4 for the issues that are now free, until none remains.
6. **Review.** Start one new subagent that did not write the code. It reads the full diff of the
   goal branch against the goal and reports each defect with file and line. It uses the skill
   `spec-lint` where the repository has a specification. For a large or contested change, use the skill
   `interrogate` in place of the one subagent. Correct the defects that are real, then run the check one time.
7. **Hand over.** End the goal as the tier says. Do not merge a pull request.
   - Tier 1: move the base to the goal branch (`git switch <base>`, `git merge --ff-only <branch>`). You can push
     the base. No pull request.
   - Tier 2: push the goal branch and open one pull request. The owner merges it.
   - Tier 3: push the goal branch one time and open one draft pull request. On a bare repository with no forge,
     make the push only. The owner merges it.
   - Tier 4: never push upstream. The work stays on the `local/*` branch.
   - No remote, at tiers 2 and 3: stop at the finished goal branch. Give the owner its name and the commands that
     merge it: `git switch <base>`, then `git merge --no-ff <branch>`.

   The pull request names the goal and closes its issues. The playbook `opening-a-pr` of the skill `raspy` gives
   the form of its title and description.

The check is the one command that proves the repository: `bin/check`, else the script `check` of `package.json`,
else `scripts/check`, else the command that the instructions of the repository name.

Tell the owner at the end: the issues done, the issues blocked with the reason, the result of the check,
and the link of the pull request or the name of the branch.

The method comes from the skills implement-spec and tdd by Matt Pocock (MIT).
