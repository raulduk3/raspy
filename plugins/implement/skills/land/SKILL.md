---
name: land
description: >-
  Land the open goal of a repository with the yes of the owner in the window of the client: show
  what lands, run `raspy-implement land` as one plain command, and report the result. Use for
  /land, "land it" or "land the goal". Not for a deploy.
---

# land

Land the open goal of one repository. The owner approves the land in the window of the client, so
the owner needs no terminal. The command guard makes the client ask (requirements GD-44 to GD-46 of
the plugin `rules`), and the loop command takes the approval (SC-67 of the plugin `implement`).

## Steps

1. Find the repository and its state:

   ```
   raspy-implement tier <path>
   raspy-implement state <owner/repo>
   ```

   If the field `rig` of the state is null, no goal is open. Stop and tell the owner.
2. Tell the owner in two sentences what lands: the goal branch, the base and the commits
   (`git log --oneline <base>..<goal branch>`). The land runs the full check one time, so run no
   check before it.
3. Run the land as one plain command, with nothing before it and nothing after it:

   ```
   raspy-implement land <owner/repo>
   ```

   Do not put `cd`, a pipe, a redirect, a variable or a second command in the same call. The guard
   refuses each of them.
4. Read the result:
   - The client asked and the owner said yes: report what the command printed.
   - The owner said no: stop. Do not run the land again until the owner asks.
   - The guard refused with "needs the yes of the owner": this session cannot ask. It runs with
     all permissions approved, with no person, or in a client that is not Claude Code. Tell the
     owner to land from a Claude Code session that can ask, or in a terminal.
   - The command refused with exit code 4 after a yes: the goal got a new commit after the
     question. Run the land again; the client asks again.
5. In a repository of pull requests the land pushes the goal and opens one draft pull request.
   After the owner merged it, `raspy-implement finish <owner/repo> <pull request>` closes the
   goal. It is an owner act too, so the client asks.

## Rules

- At tier 1 the land needs no question, and the guard asks none.
- Never get the approval a different way: no wrapper program, no pseudo terminal and no record
  that you write. When the client cannot ask, the land stays with the owner.
- This skill lands a goal. It does not deploy and it does not install a version on a machine.
