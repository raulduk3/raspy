# Prove the adoption on one repository

Status: draft
Labels: documentation
Scope: plugins/loop/skills/adopt-repo/, plugins/loop/docs/spec/
Depends on: #44

This task is for a session with the owner, not for a worker: each of the three steps needs an answer of the
owner. It stays `draft`, so the loop does not take it.

Run the skill `adopt-repo` on one repository that the platform does not know. The first candidate is the
repository that showed the need on 2026-12-14: a Python project with a test folder and no check file, two
worktrees with unpushed branches, a record of an older clone at a different folder with the old name of the
remote, and a key in a tracked file. Start only when no other session works in that repository.

Acceptance:

- The page of the adoption exists and has a row for each setting, with the value, the source and the reason.
- `raspy-project examine` of the project prints a reason of the record for each setting of the record.
- The record of the project is correct, `raspy-project sync --check` exits with 0, and `raspy-loop tier` prints
  `registered=1` for the folder.
- `raspy-spec check` of the project reports no fault, and each requirement names a behavior that the code shows.
- The repository has its instruction file on the goal branch of its tier, and the owner landed that branch.
- Each open question of the page has an answer of the owner, or is a task of that project.
- Each fault of the skill text that the proof showed is corrected in the skill.
- The items SRS-PJ-15 to SRS-PJ-20 and the item SDD-3.17 lose `gap: #46`.

Specification: SRS-PJ-15 to SRS-PJ-20 of the plugin loop.
