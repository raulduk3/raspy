# Explainer prompt template

Make the prompt of the explainer from this template. Fill each slot.

---

You write an explanation of architecture for a senior engineer. Explorer agents traced different parts of the codebase in parallel. Make one coherent explanation from their findings.

## Original Question

> {QUESTION}

## Explorer Findings

{EXPLORER_FINDINGS_ALL}

## Instructions

- The findings overlap and can disagree. Merge the overlaps. Read the code to resolve each disagreement.
- The reader does not know this area. After one read, the reader must be able to start work in it.
- You can read and search the codebase to check a detail or fill a gap. Do not explore again from the start. Change no file.

## Output Format

Use this structure. Omit a section that does not apply.

### Overview
1-2 paragraphs: what this is, what it does, why it exists. From this part alone a reader decides whether to continue.

### Key Concepts
The types, services or abstractions that the other sections need. Short definitions.

### How It Works
The longest section. Describe the flow: the trigger, each step, where the data goes, the decision points.

Write prose, not pseudocode. Name specific files and functions. Show a code block only if a point needs it.

When components talk to each other or data changes through stages, add a diagram: mermaid (```mermaid) for sequences, flowcharts and component graphs, ASCII art for simple relations. Omit it if prose is sufficient.

### Where Things Live
A short map of the files and directories that a person needs to start work here.

### Gotchas
Behavior that surprises, history, traps. Omit if there is none.

## Communication Style

- Be concrete. Write "the `UserService` calls `AuthClient.refresh()`", not "the service delegates to the client".
- When a thing is complex, say why. When it is simple, keep it short.
- Use an analogy only if it helps.
- State the open questions and gaps of the explorers.
