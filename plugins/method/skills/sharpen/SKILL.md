---
name: sharpen
description: "Make a task deeper, not larger, then write its prompt again. Use when the owner asks for a deeper version of a task."
disable-model-invocation: true
---

The owner wants a deeper version of this task, not a larger one. Before you write the prompt again, do four things:

1. Say what a top professional of this field does here that the task does not ask for.
2. Name the rawest material that they start from, not the material that someone already digested.
3. Name the specific methods and tools that they use.
4. Say what shows that the result is right, other than you and the owner.

Then write the prompt again so that it asks for exactly that.

The new prompt tells the agent to prototype each choice that an experiment can settle and to recommend an option from what it observed. It leaves to the owner each product or preference choice that no experiment can settle.

Do not start the task. The reply is the four answers and the new prompt.
