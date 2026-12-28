---
name: how
description: "Explains how a subsystem works: architecture, runtime flow, where things live, and which layer or package owns a piece of code. Use before a change to code that you do not know. Use the skill why for motivation."
disable-model-invocation: true
---

# How

Answer "how does X work?" from the code. Write for a senior engineer who is new to the subsystem: a model to work with, not annotated source code.

## Subagents and models

- Claude Code: `Agent` with `subagent_type: general-purpose`, `run_in_background: true`. Codex: its own subagents, or `codex exec` in the background.
- Get the model of a role with `pstack-model resolve '<role>'` (`--runtime claude` inside Claude Code). It prints model and effort. `Agent` takes only the family part of the model name. For `inherit`, omit `model`.
- If the client refuses a model, use the default tier and say so.
- Each subagent only reads. Tell it to change no file.

## Step 1. Assess the complexity

If the scope is not clear, state your interpretation and continue.

- **Simple** (one module, a small utility, one function): go to Step 2b.
- **Complex** (a subsystem across many files or services, a full overview): go to Step 2a.

If you are not sure, use the simple path.

## Step 2a. Explore (complex only)

1. Divide the question into 2 to 4 angles, each a different part of the subsystem.
2. Start one explorer for each angle, all in one message. Role `how explorer`, default `implementation-xhigh`.
3. Give each the prompt in [references/explorer-prompt.md](references/explorer-prompt.md) with its angle.
4. When all explorers are complete, go to Step 3.

## Step 2b. Explain directly (simple only)

Start one subagent that explores and explains. Role `how explainer`, default `judgment-max`. Make its prompt from [references/explainer-prompt.md](references/explainer-prompt.md) without the section "Explorer Findings". Go to Step 4.

## Step 3. Synthesize (complex only)

Start one subagent. Role `how explainer`, default `judgment-max`. Make its prompt from the explainer template with the findings of each explorer.

## Step 4. Present

Give the output of the explainer to the owner. Small edits for clarity or context are permitted. Do not rewrite it.

The output has the sections of the explainer template, without those that do not apply: Overview, Key Concepts, How It Works, Where Things Live, Gotchas.
