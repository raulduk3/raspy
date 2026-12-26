---
name: models
description: "Sets the model file of the machine: which model families serve each tier and which tier slug each role uses, at a reasoning budget. Use to configure or change the models of the method."
disable-model-invocation: true
---

# Models

Write the model file of the machine. It sets the model of each role for each user of the machine, in Claude Code, Codex and Pi.

- Machine file: `/etc/raspy/pstack-models.md`. Each user reads it. Where a machine layer installs it, edit the source file in the repository of that layer.
- Personal override, line by line: `~/.config/raspy/pstack-models.md`. Write it only when the owner asks for a change for one user.
- Each skill and the loop read the file through `pstack-model`.

## Terms

- **Tier slug:** `<tier>[.<n>]-<effort>`, for example `judgment-max`, `judgment.2-max`, `implementation-xhigh`, `mechanical`. Skills name tier slugs, not models.
- **`tier` line:** the model families of one tier, in sequence. `.n` selects family number n that the runtime can run. A panel gets its second family this way.
- **Effort:** the last hyphen token, on the ladder `max` > `xhigh` > `high` > `medium` > `low`. A slug can have none.
- **Concrete slug:** a role can pin a model: `fable-max`, `codex:gpt-5.6-sol-high`, `openrouter:deepseek/deepseek-v4-pro-0813-high`.
- **Aliases:** `inherit-parent` and `auto` mean that the role runs on the model of the parent conversation. They are always valid.
- **Family:** what a runtime accepts as a model.
  - Claude Code: the `model` of the `Agent` tool (`fable`, `opus`, `sonnet`, `haiku`) or a full id for `claude --model`.
  - Codex: `codex:<model>`, as `codex --model` accepts it.
  - OpenRouter: `openrouter:<maker>/<model>`. Pi runs it with the OpenRouter key.

Each tier lists its OpenRouter families first. The Claude and Codex families come after them, as the fallback for clients that run only those. Each runtime ignores the families that it cannot run, and `.n` counts only the families that it can run.

## Commands

| Command | Output |
| --- | --- |
| `pstack-model defaults` | The default file (step 5). |
| `pstack-model show` | Each line in force and the file that it comes from. |
| `pstack-model source '<role>'` | The file that sets the line of the role, or `default`. |
| `pstack-model resolve '<role>'` | Model and effort for a role or a slug. `--all` prints each entry of a list. `--runtime claude`, `codex`, `pi` or `openrouter` selects the runtime. |

## Steps

### 1. Find the available families

Never write a family that you did not confirm.

- Claude Code or Codex: run the family once (`claude -p --model <model> --effort low 'reply ok'`, `codex exec --model <model> 'reply ok'`), or read the documented entitlements of the account. `ai-account status` names the verified accounts.
- OpenRouter: find the model in the public list (`curl -s https://openrouter.ai/api/v1/models`, no key) and in the catalog of Pi (`OPENROUTER_API_KEY=placeholder pi --list-models <name>`; the placeholder only permits the list).
- The OpenRouter key is the account `openrouter` of the registry. The owner types it once with the login command of the machine (`ol-login openrouter` where the machine layer has it). Never ask for the key in the conversation. Never put it in a file. `ol-login status` shows that it is verified.
- If you find no family, ask the owner to paste the models that are available.

### 2. Read the current state

1. Run `pstack-model defaults` and `pstack-model show`.
2. Read the machine file (its source, where a machine layer installs it) and the personal override, if there is one. Their `# budget` line, `tier` lines and role lines are the current selections. A missing line takes the default.
3. Drop each role line whose role is not in the defaults. It is from a retired role.
4. A file with concrete role values and no `tier` lines is from before tiers. It operates. In step 3, offer to change it to tier slugs.

### 3. Set tiers, budget and roles

**(a) Fill the tiers.** Put the strongest family first in each tier:

| Tier | Families |
| --- | --- |
| `judgment` | The strongest families for reasoning. Put a family of a different vendor second, so that `.2` gives a panel a second opinion. The roles `advice` and `judgment and prose` read this tier, so `openrouter:anthropic/claude-fable-5.1` goes first. |
| `implementation` | Capable, cheaper families for bounded work that has a check. On OpenRouter: the strongest DeepSeek coding model first, a cheaper DeepSeek second. |
| `mechanical` | The cheapest family, for triage, format and summaries. On OpenRouter: a cheap DeepSeek flash model. |
| `overseer` | The two overseers of a team on Pi (`rig overseer` is `overseer-max`, `rig second overseer` is `overseer.2-max`). The strongest OpenRouter model first, the strongest of a different maker second. `rig-shape` refuses a `review` team whose two overseers resolve to one maker. |

Drop each default family that you did not confirm. An empty tier needs a decision. Show the tiers and ask the owner to accept them (Claude Code: `AskUserQuestion`; elsewhere numbered options).

**(b) Ask for a budget.** Offer these four options with these exact labels. Name the current budget if the file records one.

- `unlimited — keep max`
- `large — xhigh reasoning`
- `medium — high reasoning`
- `small — medium reasoning`

**(c) Apply the budget.**

1. Make the work table from the defaults. On a later run, keep each role that the owner changed by tier, family, list or alias.
2. `unlimited` changes no effort. `large`, `medium` and `small` set the effort token of each slug, panel entries included, to `xhigh`, `high` or `medium`. Example: `small` changes `judgment-max` to `judgment-medium`.
3. A slug with no effort token keeps none. The aliases do not change.
4. If the result of a concrete slug is not confirmed, use the confirmed slug of the same family with the highest effort at or below the target. If there is none, ask.

**(d) Show the roles.** Show each role with its slug and its result (`pstack-model resolve '<role>' --all`). List each line that step 2 dropped. Ask the owner to accept the table or to change specific roles. Offer the tier slugs, the confirmed families and the aliases.

- Panel roles (`arena runners`, `architect runners`, `interrogate reviewers`) have a list. One subagent runs for each entry, alias entries included.
- `arena cross-judge pool` is a list from which the skill `arena` selects one value, of a family different from the parent where possible.
- `swarm workers` is the default model of each worker, unless a race or a comparison gives each arm its own model.

### 4. Validate

- Each family on a `tier` line and each concrete slug is confirmed.
- After the write, `pstack-model resolve '<role>' --all` prints a model for each role.
- For Pi: each `rig ...` role and `advice` resolves with `--runtime openrouter`, and each role resolves with `--runtime pi`.

If a check fails, stop and ask again.

### 5. Write the file

Write the machine file (its source, where a machine layer installs it), or `~/.config/raspy/pstack-models.md` for a personal override. Write the `# budget` line with the label and its effort, the `tier` lines, and one line for each role with the labels of the defaults. Replace the full file, so that a second run gives the same result. The defaults:

```
# Model configuration of raspy. Tier lines map each tier to its model families, in order;
# role lines name a tier slug `<tier>[.<n>]-<effort>` or a concrete model. Delete a line to fall
# back to the default. `inherit-parent` or `auto`: the role runs on the parent chat model.
# OpenRouter first in every tier; the Claude and Codex subscriptions last (owner, 2026-10-12).
# budget: unlimited (max)
tier judgment: openrouter:anthropic/claude-fable-5.1, openrouter:openai/gpt-6-astra-pro, claude-opus-5-5, codex:gpt-6.1-sol, claude-fable-5-1
tier implementation: openrouter:deepseek/deepseek-v4-pro-0813, openrouter:deepseek/deepseek-v4.1-flash, codex:gpt-6.1-sol, claude-opus-5-5
tier mechanical: openrouter:deepseek/deepseek-v4.1-flash, openrouter:deepseek/deepseek-v4-flash, claude-haiku-4-5, codex:gpt-6-luna
tier overseer: openrouter:anthropic/claude-fable-5.1, openrouter:openai/gpt-6-astra-pro, codex:gpt-6.1-sol, claude-fable-5-1
feature, refactoring: implementation-xhigh
bug-fix: implementation-xhigh
perf-issue: implementation-xhigh
hillclimb: implementation-xhigh
judgment and prose: judgment-max
hardest tasks: judgment-max
how explorer: implementation-xhigh
how explainer: judgment-max
why investigators: implementation-xhigh
why synthesizer: judgment-max
reflect tooling: judgment.2-max
reflect judgment, divergent, synthesizer: judgment-max
arena runners: judgment-max, judgment.2-max, implementation-xhigh
arena cross-judge pool: judgment-max, judgment.2-max, implementation-xhigh
swarm workers: implementation-xhigh
architect runners: judgment-max, judgment.2-max, implementation-xhigh
interrogate reviewers: judgment-max, judgment.2-max, implementation-xhigh
advice: judgment-max
rig control: implementation-high
rig overseer: overseer-max
rig second overseer: overseer.2-max
rig worker: implementation-high
rig worker retry: openrouter:anthropic/claude-opus-5.5-high
assistant start: codex:gpt-6.1-sol
ops start: codex:gpt-6-luna
engineer start: codex:gpt-6-sol
```

Notes on the role lines:

- `rig control`, `rig overseer`, `rig second overseer` and `rig worker` are the Pi seats and workers of a team. `rig-shape write <project> review --all pi` and the Pi workers of the loop resolve them with `--runtime openrouter`, which runs only OpenRouter families.
- `<role> start` is the start model of a Pi role. The defaults have the general role names `assistant`, `ops` and `engineer`. A machine that gives a role its own name adds a `<name> start` line.
- With `--runtime pi`, a `codex:` family runs on the OpenAI subscription. A Claude family is never selected.
- The loop reads two lines for its workers, with `--runtime claude`: `feature, refactoring` for implementation tasks, and `judgment and prose` for tasks with the label `spec`, `decision`, `privacy` or `security`. `documentation` tasks take the tier `mechanical`.

### 6. Report

Tell the owner that the file is written.

- A change to the source file of a machine layer is a change to the machine. Commit it in the repository of that layer. It applies when the owner installs the layer again. Nothing else writes `/etc`.
- A personal override applies immediately.
- The change applies to new sessions and to workers that the loop starts later.

### 7. Offer a verification skill

Find if the project can drive the real app for proof: a `verify-*` skill or an existing harness. If not, offer one time to create it with the skill `verification-skill`. If the owner says no, continue.
