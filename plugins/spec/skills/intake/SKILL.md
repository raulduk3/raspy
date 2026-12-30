---
name: intake
description: >-
  Turn a goal, meeting notes, a transcript or an email into
  specification changes that the owner accepts and implementable tasks. Works in local
  repositories (task files) and GitHub-backed ones (task issues). By default a repository
  keeps no decision record (`decisions=none`): intake asks the owner, then changes the
  specification. In a repository with `decisions=frozen` it changes no specification: it stops
  and points to the owner's hand edit or the `raspy-spec` write commands. With
  `decisions=open` it also drafts decision records. Use when asked to spec something out,
  plan work, or turn a request into tasks.
---

# intake

Turn one source into the records the loop needs: the specification lines that change, which the
owner accepts first, and tasks a worker can take without asking. Every task cites the
specification; every change cites its task. The specification is the one record of a
requirement. Git records each change, and the commit message gives the reason.

## Which backend

Resolve the repository through `ai-work projects` or the repository's line in
`~/.config/raspy/repos.conf` (`owner/repo checkout local|owner|bot [base] [key=value ...]`).
Read the tier with `raspy-implement tier <path>`. Read the tracker from the line: `tracker=files` or `tracker=github`.

- **tracker=files** (the default for `local` mode): tasks are files under `docs/tasks/`, and
  nothing leaves the machine. `#N` means task N.
- **tracker=github**: tasks are GitHub issues written through
  `ghx <owner/repo> issue create ...` (a command of the plugin `implement`), which picks the identity. `#N` means
  issue N. Use GitHub issues only for this tracker.
- Not listed: the `raspy-implement` commands will refuse it. Propose the project record to the owner:
  `raspy-project connect <path>` shows the record of the folder (`~/.config/raspy/projects/<name>.json`) and writes
  it after the owner confirms each value. Then `raspy-project sync --write` makes the `repos.conf` line from the
  record. Do not edit `repos.conf`: `raspy-project sync` makes it from the records. Or work with the files by hand
  in the same format.

Read the mode from the same record: `spec=single|domains|sections|none` and `decisions=none|frozen|open`
(defaults `single` and `none`). A field of the line changes only through the project record:
`raspy-project set <name> KEY=VALUE --reason TEXT`, which the owner confirms, then `raspy-project sync --write`.

<!-- spec-names: keep -->
Spec names: the requirements document is the SRS, and the design document is the SDD. A tree
with the old names uses SDD for the requirements and TDD for the design. A tree with no SRS file
or folder uses the old names. See [docs/spec-names.md](../../docs/spec-names.md).
<!-- spec-names: end -->

- `decisions=none`: the repository keeps no decision record. Use the **Procedure**. Never write,
  change or rename a file under `docs/decisions/`, and never add a `SPEC-AMENDMENTS.md`:
  the git pre-commit hook and the loop's fold refuse both. Files that are there are history.
  They do not override the current specification. Delete them only on the owner's word. Where the repository's `AGENTS.md` or
  `CONTRIBUTING.md` asks for a decision record or a ledger row, this rule wins: tell the owner.
- `decisions=frozen`: use **Frozen repository** below and not the Procedure. When the
  repository's `AGENTS.md` says that it uses direct specification edits, use Frozen repository
  too, and tell the owner that its `repos.conf` line has no `decisions=frozen`.
- `decisions=open`: use the Procedure with the additions of **Repository with decision records**.

## Frozen repository (`decisions=frozen`)

Intake changes no specification here (SRS-SC-20). This is the one difference from the default
mode. The specification is the only record of a
requirement, and only the owner changes it: by hand, or through an agent that uses the `raspy-spec`
write commands where the project has a specification tree (a project record in `~/.config/raspy/projects/`). The
git pre-commit hook and the loop's fold refuse a change under `docs/decisions/` for every agent.

- Never edit a specification file, and never write, change, rename or delete a file under
  `docs/decisions/`. Old decisions are history. They do not override the current specification.
- Never draft a decision, a decision issue, a `kind: decision` task, an `open.tsv` row or a
  `SPEC-AMENDMENTS.md`.
- The repository's `AGENTS.md` is the contract for its checks and task format. Where it tells intake
  to edit the specification, this rule wins: tell the owner.

1. **Stop** when the source asks for a change of a requirement. Tell the owner in one or two
   sentences, and give the way: the owner changes the specification by hand, or, with a
   specification tree, the owner tells an agent to make the change with the `raspy-spec` write
   commands.
2. **Tasks only.** After the owner changed the specification, or when the source names items that
   the specification already holds, intake may cut tasks for the gaps between the code and those
   items, as in Procedure step 6. Each task cites current IDs in `refs`. A build task changes only
   the `status:`, `tests:` and `code:` lines of the items it cites. Then run the checks that
   `AGENTS.md` names and `spec-lint`, and commit the tasks on the goal's branch.

A self-test of this mode: `raspy-implement tier <path>` prints `decisions=frozen`. A plan that names a
path under `docs/decisions/` or a change of a specification file is wrong.

## Procedure

This is the procedure for `decisions=none`, the default.

1. **Source.** One of: the owner's goal in a sentence or a paragraph; meeting notes, a call
   transcript or an email. Raw
   records stay in the owner's notes and are never copied into a repository. Refer to them by
   date and type only (`client call, 2026-09-17`); no quotes, no private names.
2. **Resolve current requirements.** Use the project's configured specification reader or
   project-local spec tool first, preserving native item IDs and format. With `spec=domains`, read
   the items through `docs/spec/index.json`.
   <!-- spec-names: keep -->
   If none exists, fall back to the SRS (`docs/spec/SRS.md`, old name `docs/spec/SDD.md`) and
   the SDD (`docs/spec/SDD.md`, old name `docs/spec/TDD.md`). The files of the tree show which
   names the repository uses.
   <!-- spec-names: end -->
   Read open tasks with `raspy-implement tasks <owner/repo>` when the tracker is files and `ghx`/GitHub when the tracker is github.
   Then inspect only the code that the design document or the spec reader names.
3. **Map** each takeaway. Already satisfied: nothing. Contradicted or left open: one question
   for the owner. An empty specification (a new repository) leaves everything open; the first
   answers write the first requirements, as the conventions at the top of the requirements
   document and the design document state.
4. **Ask the owner.** For each open point give the context with the spec items quoted, the
   options, the consequences, a recommendation and the one question the owner answers. Ask in
   the conversation, and show the exact sentence that changes. Write no file for the question.
   Stop here until the owner answers. A goal the owner already stated plainly is the acceptance
   of that goal; a choice that the goal does not make is still a question.
   Follow **Open decisions** below for the sequence of the questions.
   A question that waits for a person who is not in the conversation is a task for that person:
   a `kind: decision` task where the line has `tasks=json`, or an issue on the owner's word
   where the tracker is github.
5. **Specification change**, after acceptance, as the first commit on the goal's branch. At
   tier 2 or 3, run `raspy-implement start <owner/repo> <type/slug>` first, then commit the spec and the tasks
   in the rig worktree. At tier 1, commit on `main`. Make no separate `docs/<slug>` branch and no
   separate spec merge. Edit the exact requirement and design lines and give each touched item
   the field `gap: #<task>` (in a document that still has a status field: the status `pending:#<task>`). Where the project has a specification tree with the control on, make each
   change with the `raspy-spec` write commands. The commit message gives the reason of the change,
   the date of the owner's acceptance. Write no decision record and
   no amendment ledger.
6. **Cut tasks** from the spec diff, dependency ordered, each small enough for one worker. Use the
   task backend chosen above; do not hand-write task records when the backend command can create
   and validate them.
   - Cut vertical slices. Each task goes through every layer that it needs (data, logic, interface,
     tests) and gives one result that a person can see or a check can prove. Do not cut one task for
     each layer. Put a cleanup that makes the change easier first, as its own task.
   - One mechanical change with many callers is the exception. Cut it as add, move and remove: one
     task adds the new form beside the old, tasks for one folder or package each move the callers,
     and the last task removes the old form. The check passes after each task.
   - files: `raspy-implement tasks <owner/repo> new "<title>" --scope <prefixes> --depends "#N"|none
     [--labels spec|enhancement|documentation] [--ready]`, run inside the rig worktree; it
     picks the number and writes the file in `docs/tasks/README.md` format.
     <!-- spec-names: keep -->
     Replace the body with what to build, the acceptance criteria and the SRS/SDD items or, in a
     tree with the old names, the SDD/TDD items that govern it.
     <!-- spec-names: end -->
     Then `raspy-implement tasks <owner/repo> check` must report ok.
   - files with `tasks=json` on the `repos.conf` line: add
     `--goal G-n`; the command writes `docs/tasks/<N>.json`. Write the `brief` as you would
     write the body of a Markdown task (what is true now, the change and why, in the
     repository's language for tasks), then the `work` scope and the `acceptance` checks, in
     place of each `TO WRITE:` line.
     <!-- spec-names: keep -->
     Then add `refs` to the SDD/TDD items (old names) or the SRS/SDD items (new names).
     <!-- spec-names: end -->
     Keep each check one statement with its `by`. A task that needs more than eight checks is two
     tasks. A decision, research, ops, writing or data task is a JSON task of that `kind`
     (write the file by hand from `docs/tasks/README.md`); the loop leaves it for a person.
   - github: issues through `ghx` with the same body plus `Scope:` and `Depends on:` lines, a
     milestone and `needs-triage`; the owner labels them `sprint-ready`.
   Fill the `gap: #<task>` fields (or the `pending:#<task>` markers) with the numbers just assigned.
7. **Check** with `spec-lint` and any project-specific spec check on the branch.
8. **Hand over.** The owner lands the goal's branch with the spec change
   as its first commit. With the github tracker, open one draft pull request.

## Open decisions

Find each open decision of the goal before a file changes. The owner makes the decisions. You find
the facts.

1. Write the goal in two sentences. List the open decisions as a tree. A decision is below the
   decision that it depends on.
2. Ask each decision whose parent decisions are settled, in one round. Give each question a number
   and your recommended answer. Write each question so that "yes" accepts the recommended answer.
3. Wait for the answers. Then make the next round. Do not ask a question in the same round as a
   question that it depends on.
4. Stop when no open decision remains. Give one summary: each decision with its answer, each fact
   with its source, and each item that stays open. Change no file before the owner confirms it.

- Do not ask the owner for a fact that a file, a command or a source can give. Find it. Use a
  subagent for a search that reads many files (the section **Guard the Context Window** of the skill `principles`).
- Compare each statement about the behavior of the code with the code. Tell the owner when they
  differ.
- When a word has two possible meanings in the goal, ask which meaning is correct. Use the word
  list of the project where it has one. Propose a new line for that list. Add it only after a yes.
- A plan that needs no record stops after the summary.

When a different person has the knowledge that the goal needs, write a questionnaire for that person.

1. Ask the owner two things only: who gets the questionnaire, and what the owner must be able to
   decide after the answers.
2. Write one Markdown file outside the repository. It has these parts in sequence: the purpose, one
   paragraph of context, how to answer (the date, the effort, and that "I do not know" is a good
   answer), the questions, and a last question for what the list did not ask.
3. Put the most important question first. Put one idea in each question. Add one line of reason only
   where a question can be read in two ways.
4. Give the path. Do not send the file.

The method of this section comes from the skills `grilling`, `grill-with-docs` and `to-questionnaire`
by Matt Pocock (MIT). The text is written for this platform.

## Repository with decision records (`decisions=open`)

Use the Procedure with these additions. Use this mode only where the line says `decisions=open`.

- Step 4: write each question as a decision draft also. With the files tracker it is
  `docs/decisions/NNNN-<slug>.md` from `0000-template.md`, with the next unused four-digit
  number and `Status: proposed`. With the github tracker it is a `decision` issue through `ghx`,
  on the owner's word. After the owner accepts, record `Status: accepted` and the date.
- Step 5: commit the decisions with the spec and the tasks. Set the decision's `Spec:` field,
  and append one row to `docs/spec/SPEC-AMENDMENTS.md` where the repository has that file.
- Step 6: add the decision to the `refs` of each task that depends on it.
- Step 8: cite the decision issue in the draft pull request.

## Where it runs

The specification is decided before it is built. The spec change is the first commit on the
goal's branch, and the build tasks follow it on the same branch. A spec change never rides inside
a build task, and the loop's fold refuses a build branch that edits spec text.

- **From zero:** `new-repo --register --personal`, then intake in the new repository with the
  goal as the source: the engineering role in its project, or Claude Code or Codex opened there (the `ai` menu
  opens any of them in the project). The owner accepts each change. Then `raspy-implement start <owner/repo>
  <type/slug>` makes the goal branch, and the spec commit comes first on it.
- **During a goal:** a worker that finds the spec wrong blocks. The control seat, a policy or
  review seat, or the owner runs intake for that one change and writes it as a task labeled
  `spec`; only that task's branch may change the specification.
- **Many raw notes at once:** give them to intake as one source. It maps each takeaway and asks one
  round of questions for the open points.

Traceability: the owner's acceptance, then the specification change whose commit message gives
the reason, then tasks depending on it, then the worker changes that close them (`Closes #N` in
the worker's `.worker-pr.md`). In a frozen repository the chain starts at the owner's
specification change, and intake starts at the tasks. With `decisions=open` the chain starts at
the decision record.

Keep the scope honest. A simple change the specification already covers goes straight to one
task; do not manufacture questions or tasks for every thought.
