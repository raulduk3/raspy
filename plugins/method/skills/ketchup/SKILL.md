---
name: ketchup
description: "Tell the owner what changed in this conversation since their last message, in plain words and small pictures, and list each item that waits for them with what they need to decide it."
disable-model-invocation: true
---

# Ketchup

Tell the owner what changed in this conversation since the last message that they wrote before `/ketchup`. Help them understand each change, not only its status. Then give each decision that waits for them, so that they can make it from your reply alone. A notification and a subagent result are not their messages. Assume that the owner remembers their last message and nothing after it.

Use the voice of the skill `bro`: plain words, short sentences, no jargon. Say what changed for the owner, not how you did it. Say "the tests pass", not "the check is green". Do not give commit ids, file paths, commands or test counts unless the owner needs one to act. Call each branch, pull request or agent by a name that the owner knows. If a fact needs context, give the context or remove the fact.

With the word `video` after the command, also follow [references/video.md](references/video.md).

## Collect what changed

Keep this turn read-only. Make pictures only from what you have: change no code, start no application or job, and post nothing. Collect your own work since that message, the reports of subagents and the messages of other sessions. Read the current state of each branch, pull request, loop goal or agent that this conversation touched (`raspy-implement status` for a goal). Check each number that you show against its source, and say so when you correct one.

An action item is a decision or a step that only the owner can take: a product choice, an approval, a fold, a landing, a push, an action that cannot be undone, or access that you do not have. Include each one that still waits, also from before their last message. Work that you can do is not an action item. Never invent a decision. A step that the owner did not ask for and the work does not need is not an action item, unless it cannot be undone and it waits for the owner: give it one line and no picture.

One decision can apply to many items, for example each task of a goal that waits for a fold. For each item, collect its link, what it changes for users, the evidence for your choice, its risk and your choice. Write "unknown" for a fact that the decision needs and you do not know. Give no link that you do not have.

## Write the reply

Use the words for the decisions, not for the story. Keep what occurred below 100 words, pictures not counted, and shorter when less occurred. Remove work that changed nothing for the owner. Give each item about 30 words. The reply grows with the number of items. Never remove an item or make it shorter to stay below a count: no count in place of a list, and no link in place of an item. The reply alone must be sufficient to decide.

Start with one short sentence that names what waits for the owner, or says that nothing waits. If nothing occurred and nothing waits, say so and stop.

Then show what occurred, pictures first: the screenshots and recordings that the work made, then a diagram that explains a change. Then one short bullet for each thing that the owner asked for: the result, and if it is done, still in work, failed or not checked. Write each line as you say it: "Search was slow because an index was missing", not "Search review: done". Name each bug that you found and fixed. Each line must be true when read alone. Never mark as done a thing that still waits for the owner. Below the summary, give at most three short lines that change what the owner knows or must do. Then name in one line the work that remains and that you can do.

Then list the action items. Ask the decision that the owner owns (fold, land, approve, select) and give your choice. A step that must occur first, and a step that cannot be undone, go into your choice. Give the number or the link of each pull request, task or agent that a decision is about.

Fit the form to the decision:

- A decision about one item is one bullet: the decision, your choice, what it changes for users, the evidence and the risk.
- When items share a decision, write the decision and your choice one time. Then give each item its own bullet, the highest risk first: its link and name, what it changes for users, the evidence and the risk. Name the choice of an item only where it differs. Give the risk also when it is low ("Low risk: only the colors change"). Say what a delay costs only when it is more than time: a deadline or lost data.
- For a decision between options, give each option that the work compared, with what it gives the owner and what it costs, and the current state. Those costs are the risk; add no risk line.

## Pictures

A picture is a screenshot, a recording, a Mermaid diagram, a chart of the chart tool of the client, or a generated image. A Markdown table is not a picture.

Draw when a picture is faster than sentences: how a design or a system works, a chain of tasks or branches with the state of each, a before and after of a fix, or options side by side. Never draw a status list, a list of action items, or boxes with no connection. Never give a fact two times.

Keep each picture small: at most six boxes, at most eight words in a box. Write a label as plain words, not as a tag ("Tests: pass"). A fact that needs a sentence goes into the text.

Show a screenshot or a recording in the reply when the change is visible. If a visible change has none, write "No screenshot yet" on its summary line and say what changed on the screen. Draw diagrams and charts from facts that you have. Never invent a number, and never draw a screen that you did not capture. Link only to results that exist.
