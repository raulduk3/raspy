---
name: blast-radius
description: "Find what a change can break outside its diff and prove by a run of real code the one fact that makes it safe. Use for 'blast radius of X', 'what could this break' or an untrusted diff."
disable-model-invocation: true
---

# Blast radius

Find what a change breaks in other places before it lands. The skill `how` says what the code does, the skill `why` says why. A list of callers is not the result: a search gives that. The result is the breakage that a search does not show.

## Proof levels

A writeup that sounds correct proves nothing. Move each fact that the safety of the change depends on as far down this list as is cheap. Say where it stopped.

1. Stated only. No value alone.
2. Cited: a real `file:line`, or the source of the library.
3. Traced: you followed the failure step by step, and it cannot occur.
4. Run: a script or test calls the real code and fails loudly if you are wrong. Usually one small script that imports the library the app ships and calls the exact function in doubt.
5. Reproduced in the app while it runs.

## Steps

1. Read the change: the diff, the symbols added, changed and deleted, and the changed behavior that the diff does not show. Get the commits and the pull request as the code anchor step of the skill `why` says.
2. Find the one fact that makes the change safe. Example: "this call drops only cache entries that are already dead". If it holds, it clears most risks. Use your time here, not on a long list of possible risks.
3. Look where a search stops.
   - Read the source of each library that you call, its pinned version and each local patch.
   - Find when code runs: microtasks, unmount, teardown, differences between frameworks.
   - Follow what a symbol search does not find: the JSON of an API, a database column, a wire format, a second language that reads the same bytes, a feature flag, code three calls downstream.
4. Give each risk an honest probability and cost. Keep confirmed risks. List cleared risks separately. Cite a real `file:line`. A search with no result is a result. Never invent a caller or an API.
5. Prove the one fact. Write a script or test that runs the real code, run it and paste the output.
6. For a large or wide change, use the skill `arena`: several models answer the same question, then you merge the answers.

## Reply

- **What it does.** The change, with the part that is not obvious.
- **The one fact that makes it safe.** The fact, its proof level and the proof, or "unproven".
- **Risks.** For each: how it breaks, `file:line`, probability, cost, how to check. Paste the proof for the important risks.
- **Cleared.** What you examined and why it is safe.
- **Before the change lands.** The cheapest test or reproduction that catches the real bug, with your script.

Apply the skill `unslop` to the text. Remove private data before the text goes to a public place.
