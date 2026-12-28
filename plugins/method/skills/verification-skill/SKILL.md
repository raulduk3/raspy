---
name: verification-skill
description: "Creates or maintains a verification skill of a repository: it starts the real app, drives each feature as a user does and records evidence. Use when a repository has no scripted proof of behavior, or to audit its feature map."
disable-model-invocation: true
---

# Verification skill

A verification skill is a skill of the repository: `.claude/skills/verify-<app>/` or `.agents/skills/verify-<app>/`. It holds a `SKILL.md`, a feature map in `features/` and harness scripts. Its reader is an agent that does not know the app.

If the repository has no verification skill, do "Create". If it has one, do "Maintain".

## Common rules

They apply to the skill that you write and to each run.

- **Proof.** Use the real user path, not internal setters or test endpoints. Record the action and the state that results. Verify side effects (files, rows, messages) with the visible result. Mock only where a production boundary already isolates the external system.
- **Dry runs.** Observe what a dry run or test mode skips (files, network, git refs). Do not trust its name.
- **Evidence.** Cleanup never removes evidence. After each cleanup, check the evidence at its named location.
- **Cleanup.** Stop only what the run started, never a process by name. Clean up after each failed iteration too.
- **Helpers.** Each script of the skill is executable, and the skill body shows its command line.
- **Handles.** Prefer ARIA labels, data attributes, prompt strings and route paths to coordinates and tab order.

## Create

### 1. Examine the repository

Answer from the code. Ask the owner only what you cannot observe.

- **Surface:** what the user touches (web UI, CLI, TUI, desktop app, API, mobile app, library). Select the primary surface and note the others.
- **Run:** the documented local start command, with ports, environment variables, seed data and authentication.
- **Drive:** an existing harness first (Playwright or Cypress specs, expect scripts, PTY helpers, endpoints, a debug port). If none: browser or CDP for web and Electron, tmux or PTY for CLI and TUI, HTTP for services.
- **Observe:** screenshots, terminal records, response bodies, logs, exit codes, database state.
- **Isolate:** whether two instances can run at the same time (ports, data folders, profiles). If not, write in the skill: do not drive a shared instance.

If the checkout does not build or start, correct that first or report it exactly. If an unrelated missing asset stops the start, the skill can create it, marked as verification scaffold, and remove it in cleanup.

### 2. Write the skill

Write `verify-<app>/SKILL.md`. Front matter: `name: verify-<app>` and a `description` with the app, the surface and when to use it. Write each section from the facts of step 1, with no placeholder.

- **Launch:** the exact start command, the ready sign (a log line, a port, a prompt) and the teardown. For a short CLI or TUI: build once, then start each drive in its own PTY or tmux session.
- **Doctor:** one read-only check: process alive, correct build, port owned by the run, authentication valid.
- **Drive:** the harness steps with the real selectors and commands of this repository.
- **Evidence:** what to record and where it goes, with the rules "Proof" and "Dry runs".
- **Cleanup:** the teardown, with the rules "Cleanup" and "Evidence".
- **Helpers:** each script with its command line.

### 3. Start the feature map

Write `features/README.md` and one file for each user feature. Start with the 3 to 5 most important, from routes, commands, menus or documents. Follow the shape of [references/feature-map-example/](references/feature-map-example/README.md).

Each file tells, as the user sees it: what the feature is, how to get to it, how to drive it, and which end state proves it. Its four H2 headings are `Sub-features`, `How to get to it (user POV)`, `Driving it with <harness>` and `Gotchas`.

If the map lists many entry points, a proof through one of them is not complete.

### 4. Prove the skill

1. Follow the new skill once from start to end: launch, doctor, drive ONE feature, record evidence, clean up.
2. Check the evidence after cleanup.
3. Correct each failure and run again.

Do not deliver a skill that never ran.

### 5. Tell the owner

Tell the owner that "Maintain" keeps the map correct. Propose a schedule only on request.

## Maintain

Cover each feature file from source and drive each feature live. Do not prove each sentence.

State one outcome:

- **clean**: each feature got source and live coverage; nothing to change. No branch.
- **changed**: one branch has the proven corrections of documents, harness or map.
- **blocked**: coverage did not finish, or a proven correction cannot land safely. Say exactly why.

Edit only the folder of the verification skill, never product code. If the app does not do what the map says, correct the map (document drift) or report a product regression.

### Steps

0. **Find the target.** Find the skill that has launch and drive sections and a feature map. If there are many, ask the owner. If there is none, stop and propose "Create".
1. **Index.** Read the README of the map and list its sibling files. Correct missing, extra, duplicate and dead entries.
2. **Source wave.** Start one read-only subagent for each feature file, in parallel. Each explains the feature from source, cites probable drift and returns one short live recipe. It never drives the app or edits files. Return format: feature summary / source entry points / probable drift or none / one recipe.
3. **Reconcile.** Each feature file must have a summary. Merge recipes into as few app states as practical. Check a sample of the cited drift, not the clean claims. Search recent changes for user surfaces that the map omits; require a concrete source path for each.
4. **Live pass.** Mandatory, also when the source looks clean. See below.
5. **Triage.**
   - Wrong or missing user description: document drift. Correct it.
   - Correct behavior that the harness cannot drive: harness gap. Correct it by the rule "Helpers" and drive it live again.
   - Broken app behavior: product gap. Record it for the owner, outside the branch.
6. **Deliver or stop.** **changed**: read each changed file again, then commit on one branch. Make a pull request only if the tier of the repository asks for one. **clean** or **blocked**: no branch. Report the outcome and the true coverage.

Keep short run notes (features covered, prerequisites not met, confirmed drift, outcome) in a scratch location. Do not commit them.

### Live pass

Only the coordinator drives. The Launch section of the verification skill decides the model: one instance driven serially, or a new isolated session for each drive. Drive each feature at least once.

Three invariants apply during the full pass:

1. **Health.** Run doctor before the first drive, on each new session, and after each failed drive. Where doctor cannot see the failure (a blocked UI on a healthy process), reset to a known state or start again.
2. **Evidence.** All evidence stays through each cleanup. Check it at its named location.
3. **No residue.** Clean what a failed drive left, if the session is blocked, ended or shared. For a shared instance, clean the residue, not the instance.

- A doctor failure caused by drift of the skill is drift. Correct it and try once more before you report **blocked**. Start again only what the correction made invalid.
- Report a feature as `verified-unreachable` only with the concrete prerequisite (authentication, entitlement, OS, external state) and the route tried. If the map omits that prerequisite, that is drift.
- Do the last teardown after the last drive of the run, the repeated drives included.
