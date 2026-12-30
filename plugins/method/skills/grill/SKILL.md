---
name: grill
description: "Interview the owner about a plan or a design until no open decision remains. Use for 'grill me', 'interview me about this plan', or before a specification when decisions are open."
---

# grill

Find each open decision of a plan before the work starts. The owner makes the decisions. You find the
facts.

1. Write the goal in two sentences.
2. List the open decisions as a tree. A decision is below the decision that it depends on.
3. Ask one question at a time, from the top of the tree. Give your recommended answer with each
   question. Write the question so that "yes" accepts the recommended answer.
4. Do not ask for a fact that the code, a command or a source can give. Find it.
5. Compare each statement about the behavior of the code with the code. Tell the owner when they differ.
6. When a word has two possible meanings in the plan, ask which meaning is correct.
7. Stop when no open decision remains. Change no file.

Give one summary at the end: each decision with its answer, each fact with its source, and each item that
stays open. For a specification and tickets, continue with the skill `intake`.

The method comes from the skill `grilling` by Matt Pocock (MIT).
