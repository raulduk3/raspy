---
name: implement
description: "Implement the issues of one goal: one subagent for each issue in its own worktree, one integration branch, and one review at the end. Each issue changes the specification, the code and the tests together. Use for 'implement the issues', 'implement the goal' or 'build this'."
---

# implement

Build the issues of one goal on one integration branch. You coordinate. Subagents write the code.

1. **Read.** Read the goal and its issues on the tracker of the repository (the skill `intake` says
   where they are). Keep only the issues that the owner selected, that an agent can finish alone and that
   no open issue blocks.
2. **Branch.** Make one integration branch from the base: `type/short-description`. At tier 1 work on
   the base. Read the tier from the line of the repository in `~/.config/raspy/repos.conf`.
3. **Fan out.** Start one subagent for each issue that can start now, all in one message, each in its
   own git worktree cut from the integration branch. Issues that touch the same files run one after the
   other. The brief of a subagent holds: the issue text, the parent goal, the check command, and these
   rules:
   - Change the specification items that the issue names, the code and the tests in the same commits.
     Where the control of the specification is on, use the write commands of `raspy-spec`.
   - Write a test that fails first, then the code that makes it pass, one behavior at a time.
   - Run the check of the repository before the report.
   - Commit on the branch of the worktree. Do not push.
   - Report done or blocked, with the output of the check.
4. **Join.** Merge each finished branch into the integration branch, one at a time. Run the check after
   each merge. Send a conflict or a failed check back to a subagent with the output.
5. **Repeat** steps 3 and 4 for the issues that are now free, until none remains.
6. **Review.** Start one new subagent that did not write the code. It reads the full diff of the
   integration branch against the goal and reports each defect with file and line. It uses the skill
   `spec-lint` where the repository has a specification. Correct the defects that are real.
7. **Hand over.** Push the integration branch and open one pull request that names the goal and closes
   its issues. The owner merges it. Do not merge.

Tell the owner at the end: the issues done, the issues blocked with the reason, the result of the check
and the link of the pull request.

The method comes from the skills implement-spec and tdd by Matt Pocock (MIT).
