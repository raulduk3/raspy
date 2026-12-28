---
name: statechart
description: "Check a TLA+ model with TLC, or a Lean 4 proof, and draw it as Mermaid. Report the shortest path to each bug of a model, and the lemmas, gaps and axioms of a proof, in plain words."
disable-model-invocation: true
---

# Statechart

Draw how a TLA+ system moves between states, or how a Lean 4 proof works, in the words of the owner.

## Run

`scripts/statechart` runs `scripts/statechart.ts` with `node` 22.18 to 22.x, or 23.6 or later. The first argument selects the mode. `--out DIR` must be new or empty.

TLA+ mode needs Java 11 or later and `tla2tools.jar` 1.7.4: set `TLA2TOOLS` to the path of the jar and `JAVA` to the Java binary. With no `TLA2TOOLS`, the script tells `mise` to install TLC and Java from the network; do not run it that way. Lean mode needs Lean `v4.34.1` (`LEAN_SYSROOT`, or `lean` and `lake` on `PATH`). If a tool is absent, stop and give the owner the tool to install.

```sh
<skill dir>/scripts/statechart SPEC.tla [--config FILE] [--view FILE] [--out DIR]
<skill dir>/scripts/statechart FILE.lean THEOREM [--view FILE] [--tactics] [--out DIR]
```

Work in a scratch folder outside the repository, so that charts and the `.lake/` folder stay out of the tree. For a Lake package, copy the package there first. `--tactics` is for `.lean` only and `--config` for `.tla` only; the wrong one exits with 2. `THEOREM` is a full declaration name or a unique dotted suffix.

## TLA+

### Write the spec

- Write each rule that the owner agrees to as an `INVARIANT`. A rule can check a screen, a result, a stored value or a message. Add each variable that a rule needs. Never weaken a rule to make it hold.
- Write `Next` as a disjunction of named actions (`YouPressPlay \/ YouPressStop`). If not, TLC gives each step the name `Next`.
- A state with no step out breaks `NoDeadlock`, also when it is a correct end state. Add an end action that changes nothing (`Done == phase \in {"paid", "failed"} /\ UNCHANGED vars`) and give it a label in `step()`. If a rule already has the name `NoDeadlock`, the rule name is `CHECK_DEADLOCK`.
- Keep the constants small or add a `CONSTRAINT`: TLC continues after a broken state, and a model with no bound does not stop.

### Select the chart

Put the state labels, arrow labels, phases, colors and title of the owner into a `--view FILE` module. Its export `state(vars)` gives the form of the chart:

- A string draws a flat chart: `export const state = (v) => (v.paid ? "Paid" : "Paying");`
- An array draws parent states: `export const state = (v) => v.main.split(".");`
- An object draws one parallel region for each key: `export const state = (v) => ({ Playback: v.playback, Volume: v.volume });`

Label a state with what the owner sees ("Paying", "Lease held, write pending"), with no variable names. In `vars`, a TLA+ sequence is an object with keys from 1, and a set is an array.

The export `step(action, from, to)` gives the label of an arrow from the TLC action name and the `vars` before and after. Write what the owner sees ("you press play", "the connect fails"). Two actions with the same label share one arrow. Put a condition in brackets in the words of the owner (`you press play [while the file loads]`). In a chart with regions the script adds the conditions of the other regions. When a value with no label decides the target, name the outcome in the label.

Optional exports: `group(vars)` gives a phase name, `colors` gives each group one of `blue`, `orange`, `purple`, `yellow`, `teal`, `tan`, `pink`, and `title` is the heading. `state()`, `group()` and `step()` must depend only on their arguments.

The chart does not draw a step that stays in one state label. Split a label when the owner must see that step.

Aim for 20 arrows or less. First make the labels of `state()` coarser: merge values that behave the same, and remove details that the owner does not need. Keep each state of a bug path and each mark. Never change a `breaks` state into `mayBreak`, and never merge states that break different rules. If the chart is still too full, return `null` from `step()` for a step that it does not need. Then:

- Each chart state stays reachable by arrows from a start state.
- Each chart state that can step in the model keeps at least one arrow out.
- Hide all steps behind an arrow, or none, so that its condition does not become narrower.
- List the hidden steps in the reply.

### Read the report

- A state has `breaks` when each model state behind it breaks a rule, and `mayBreak` when only some do. The legend lists the broken rules for each mark. Say in the reply which state breaks which rule.
- With `VIEW` or `SYMMETRY`, an arrow can point to the representative of the state, and `report.md` says so.
- TLC checks the rules on states past a `CONSTRAINT` but does not explore them. The chart draws such a state only when a shortest bug path ends there.
- The script runs TLC with one worker. When a rule breaks, it removes that rule and runs TLC again until no rule breaks; these later runs stop at 100,000 distinct states. `report.md` lists the rules of a stopped run below "Rules not checked". Those rules can hold or break: remove the broken rules from the config or make the model smaller.
- `tlc.out` holds the output of TLC on the config as written, and `tlc-RULE.out` the output of the run that found a bug path that the chart does not draw.
- The chart limit is 500 states. Above it, the script draws only bug paths, and no `chart.mmd` when no rule breaks. `report.md` still gives the state count and each bug path.

## Lean 4

One run elaborates `FILE.lean` one time and writes these files into `--out`:

- `lemmas.mmd`: the dependency graph of the theorem, at most 60 nodes. An arrow means "uses". A dotted edge goes through a definition. A thick edge follows a shortest path with no proof.
- `proof.mmd`: the proof tree, at most 40 blocks, when the theorem has tactic steps. Each box shows the claim, the new local assumptions, the lemmas that it uses and the outcome: `Proven`, `Unproven gap (sorry)`, `Failing step`, `Open goal` or `Depends on unproven gap`. `--tactics` adds the raw tactic lines.
- `report.md`: the verdict, the shortest paths with no proof, the full axiom list, and the hypotheses, goals and tactics of each block.
- `facts.json`: the facts that `scripts/lean/Extract.lean` gives.

A `--view FILE` module gives the plain words: `title`, `lemma(info)` (a string, `{ label, group?, hide? }`, or `null` to hide a clean lemma), `group(info)`, `branch(info)` and `caseLabel(tag, info)`. A view cannot hide the target theorem, a node with `sorry` or a failing step, a custom axiom, a native computation, or a lemma that depends on one of these: the script exits with 2. A view cannot change the status of a node. The legend and `report.md` give the count of hidden lemmas.

Exit codes: `0` is a closed proof that uses at most `propext`, `Classical.choice` and `Quot.sound`. `1` is a finding: `sorry`, a failing step, an open goal, native code that is not checked, or a custom axiom. `2` is a wrong argument, a bad view, a Lean version that is not supported, or a theorem that is absent or not unique. A chart explains a proof. It does not replace a build of the package or a check of the axioms.

## Reply

Show `chart.mmd` (TLA+), or `lemmas.mmd` first and `proof.mmd` as a second level (Lean 4), as `mermaid` code blocks. Give the command that makes the files again in a new `--out` folder.

- TLA+: one line for each bug with the rule, the sentence of the owner for that rule and the numbered path of `report.md`. Say what the model does not include and which steps the view hides.
- Lean 4: each path with no proof and the verdict of `report.md`, and the lemmas that the view hides.

When a TLA+ model describes code, replay each bug path against the real code as a test or a live reproduction, one step for each action. If the bug does not occur, the model is wrong until you prove that it is right.
