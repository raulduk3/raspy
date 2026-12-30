---
name: method-help
description: "Answer a question of the owner about the method: which skill, playbook or principle takes a task, how to start it and how to word the prompt. It starts no work."
disable-model-invocation: true
---

# Method help

Answer the question of the owner about the method of raspy. Give a prompt that they can send, and name the file that the answer came from. Do not start the work: the owner asked how, and a run costs tokens.

A message that asks for work ("fix this bug with the method") is not a help question. Read the skill `raspy` and do the work.

## Find the need

Infer the need from the message and the conversation. If it is not clear, ask one question with these answers, and then answer only that part:

- Start a task with `/raspy`.
- Select a skill for a situation.
- Repair a run that went wrong.
- Change the method.

## Where the answers are

Read the file before you quote it. The file is right when it disagrees with this list.

- Which skill takes which work, how a person starts a skill, and which steps stay with the owner: `docs/method.md` of the plugin `method`.
- A skill name from a different skill set: its row in `docs/skill-map.tsv` of the plugin `method`.
- The playbooks, one line each: the section **Playbooks** of the skill `raspy`.
- The principles: the index of the skill `principles`.
- The model of each role: the skill `models`.
- A run that went wrong: the skill `reflect` for one session, the skill `correct` for a mistake that repeats.
- A change of the method: the playbook `authoring-a-skill`. The skill `no-prose` removes text that a check can replace.

## Word the prompt

A good prompt for `/raspy` has a goal, the material to start from, and a check that can pass or fail. It names what the owner decides and what the agent decides. It does not give the steps: the playbook has them. The skill `sharpen` makes a task deeper, the skill `reframe` gives the expert words, and the skill `intake` settles open decisions before a plan.

## Reply

The answer in a few lines, one prompt in a code block that the owner can send, and the path of the source file.
