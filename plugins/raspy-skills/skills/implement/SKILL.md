---
name: implement
description: "Implement the issues of one goal: one subagent for each issue in its own worktree, one goal branch, and one review at the end. Each issue changes the specification, the code and the tests together. Use for 'implement the issues', 'implement the goal' or 'build this'."
---

# implement

Build the issues of one goal on one goal branch. You are the overseer: the session that coordinates. Subagents write
the code. Where the client has no subagents, build the issues yourself, one after the other, and do the review of
step 6 in a new session.

The tracker holds the state, not your memory and not a plan file. A new session must be able to continue from the
tracker and the goal branch alone. Only the overseer changes the tracker.

1. **Read.** Read the goal and its issues on the tracker of the repository (the skill `intake` says
   where they are). Keep only the issues that the owner selected and that an agent can finish alone or with
   a review of the owner. Mark the selection in the list of issues of the goal, so that a new session knows it.
   With no issues on the tracker, apply the skill `intake` first: a report or a set of findings is not a set of
   issues. Do not start step 3 while a decision of the owner is open.
2. **Branch.** Find the tier: the line of the repository in `~/.config/raspy/repos.conf`, else the line `Source control tier: N` of `AGENTS.md` in the repository root, else tier 3.
   A folder with no Git is tier 0: see "With no Git" below.
   Make one goal branch from the base: `type/short-description`. The base is the branch in the `repos.conf` line,
   else `develop` at tier 3 where that branch exists, else the default branch. At tier 1
   one change is made on the base. A goal with parallel issues uses one local goal branch that is never pushed,
   and the base then moves to it by a fast-forward (step 7).
   Write the name of the branch in the goal. With the tracker `files`, the state is on the goal branch: commit the
   goal and the issues there before the first subagent starts. With the tracker `private`, commit no goal and no issue. Where a goal branch exists already, continue on it.
3. **Fan out.** Start one subagent for each selected issue that no open issue blocks, all in one message, each in its
   own git worktree cut from the goal branch. Issues that touch the same files run one after the
   other. A live session that has the context of an issue can be its worker: send it a new brief that replaces
   each read-only rule of its earlier brief, and give it its own worktree. The brief of a subagent holds: the issue text, the parent goal, the check command, and these
   rules:
   - Change the specification items that the issue names, the code and the tests in the same commits.
     Where the repository has a specification, edit its files directly, then run `raspy-spec check`.
   - Write a test that fails first, then the code that makes it pass, one behavior at a time.
   - Run the check of the repository before the report.
   - Commit on the branch of the worktree. Do not push.
   - Report done or blocked, with the output of the check.
4. **Join.** Where an issue asks for a review of the owner, show the result and wait for the yes. Merge each
   finished branch into the goal branch, one at a time. Run the check after
   each merge. Send a conflict or a failed check back to a subagent with the output. After each merge with a check
   that passes, mark the issue done on the tracker: close it on GitHub, or set its status (and commit the file with the tracker `files`). Give
   a blocked issue its reason in the section "Status".
5. **Repeat.** Read the tracker again. Start each selected issue that has no open blocker (steps 3 and 4), until
   none remains.
6. **Review.** Start one new subagent that did not write the code and did not find the defects that the issues
   correct. It reads the full diff of the
   goal branch against the goal and reports each defect with file and line. It uses the skill
   `spec-lint` where the repository has a specification. For a large or contested change, use the skill
   `interrogate` in place of the one subagent. Correct the defects that are real, then run the check one time.
7. **Hand over.** End the goal as the tier says. Do not merge a pull request.
   - Tier 1: move the base to the goal branch (`git switch <base>`, `git merge --ff-only <branch>`). You can push
     the base. No pull request.
   - Tier 2: push the goal branch and open one pull request. The owner merges it.
   - Tier 3: push the goal branch one time and open one draft pull request. On a bare repository with no Git host,
     make the push only. The owner or the project merges it. For a project of other people, first read
     "A project of other people" of the playbook `opening-a-pr`.
   - No remote, at tiers 2 and 3: stop at the finished goal branch. Give the owner its name and the commands that
     merge it: `git switch <base>`, then `git merge --no-ff <branch>`.

   The pull request names the goal and closes it, except with the tracker `private`: then it links only to a public issue of the project, where one exists, and names no private file. The issues are done already. The playbook `opening-a-pr` of the skill `raspy` gives
   the form of its title and description; the pull request template of the repository wins where one exists.

With no Git (tier 0), there is no branch, no worktree, no merge and no pull request. Ask the owner first if you must
make the folder a Git repository. If not, build the issues in the folder one after the other, run the check after each
issue where one exists, and mark the issue done in `docs/tasks/`. Do the review on the changed files. At the end, tell
the owner which files changed.

The check is the one command that proves the repository: `bin/check`, else the script `check` of `package.json`,
else `scripts/check`, else the command that the instructions of the repository name.

Tell the owner at the end: the issues done, the issues blocked with the reason, the result of the check,
and the link of the pull request or the name of the branch.

The method comes from the skills implement-spec and tdd by Matt Pocock (MIT).
