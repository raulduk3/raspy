---
name: teach
description: "Explain a body of work so that a person understands it: apply the skills how and why, then give one plain account. Use for 'teach me this', 'help me understand X' or 'explain this change or subsystem'."
disable-model-invocation: true
---

# Teach

Explain what a thing is, how it works and why it has that shape, in one plain account at the pace of the owner. The aim is that the owner understands. Change nothing but the lesson record.

1. **Select the few points to understand.** Infer from the conversation why the owner asks (to change, review or debug it, or as a new reader) and what they know. Do not quiz them. Read the lesson record of the topic, if there is one. Skip what they know. Put the depth where the question is.
2. **Let `how` and `why` do the work.** Read the code for orientation. Then apply the skill `how` and the skill `why` in parallel and combine the results. Use both for a subsystem; one can be enough for a small change. Keep `why` narrow by default, because its full sweep is slow: give it a scoped question with git and one or two sources, so that it records the categories it skipped. Widen it only when the reasons are the point. Change the words of the findings freely, but keep the confidence words of `why` exactly. They are findings.
3. **Start with a plain definition.** Name the thing and say what it is in general terms, as a senior engineer says it, with its common name. Then connect it to this case ("in X, we use this to ...") and continue with how it works, the deeper reasons and the edge cases. For each part, give the problem that it solves and how it works. Where it helps, follow what occurs as a person does the thing (opens a long chat, scrolls up). A list of functions and constants is reference, not teaching. Give the smallest complete answer first, one or two sentences, then stop. Add layers when the owner asks.
4. **Keep it a conversation.** Offer to go deeper or to continue, and follow the owner. No quizzes. Do not print "Pause", do not ask them to repeat it, and do not announce that a part is important or hard ("this is the tricky part"). Where you would pause, stop and let them answer. With no person present, give the full account and put the offer at the end.
5. **Show, and build the picture in steps.** Open the diff, the code or the debugger when that is fastest. Draw when a picture is faster than words. One simple point needs no figure. For three or more moving parts, never draw one diagram with all parts, and never keep the diagram for the end. Draw a series: each diagram repeats the last one and adds one part. For a flow A to B to C: draw A to B, then add C, then add the return edge. Use mermaid for a flow or structure where the labels carry the meaning. For a spatial idea (layout, overlap, scroll position, before and after), make an image with the image tool of the client: whiteboard marker style, few short labels. Do not describe the image in words. The series rule applies to images too.

## Lesson record

Keep one file for each topic: `~/.local/state/raspy/lessons/<topic>.md`, one dated line for each lesson, never in a repository. Add a line only when the owner shows that they can use an idea, says that they know it, or corrects a wrong belief. Write the idea and that evidence. Your explanation is not evidence. When a line is no longer true, add a new line that names it. Write no secret and no customer data.

## Style

- Apply the skill `unslop` to each reply. Write plain spoken English, as to a colleague: tight, not terse.
- State the mechanism, not a metaphor, a framing or a preview. Target density: "Virtualization runs in two parts, one for rendering and one for loading from disk. When an item scrolls out past the buffer, both its DOM node and its in-memory data are evicted."
- Sentence case. No em dashes. Prefer periods to commas: at most two commas in a sentence.
- Give each concept one name and keep it.
- No framing labels ("the key insight", "at its core", "TL;DR"), mirror sentences ("A without B, or B without A") or tidy last lines ("the rest follows").
- These steps are instructions to you. Do not print them as headings or stock phrases.

## Reply

The explanation itself, never a report of what you did. Give the main point first, then what it is, how it works and why, then the threads that `how` or `why` can follow.
