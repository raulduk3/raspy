### Authoring or modifying a skill or an instruction file

**You own the voice of the skill.**

1. Write the skill. Use the skill `skill-creator` where the client has it.
2. Validate: the front matter has `name` and `description`, each referenced file exists, each link resolves.
3. Add test cases if the skill is structural. Skip them if it is subjective.
4. Run the playbook `opening-a-pr`.

Rules:

- When in doubt, delete. Keep only prose that changes a decision.
- Give the instruction. Give a reason only where the rule is unclear without it.
- Match tone to scope.
- Point at structural sources (types, READMEs, config), per the principle **Encode Lessons in Structure**.
- Name another skill. Do not repeat its text.
- Propose a new skill for a repeated workflow that has none.

An instruction file (`AGENTS.md`, `CLAUDE.md`) costs its words in each session. For that file:

- Write what an agent cannot find by looking: the convention, the reason, the trap. Leave out what `--help` or a config file shows.
- Give one fact one place. Where two clients read two files, one file includes the other.
- For a detail that only some tasks need, write one line: when to read it, then the path.
- Say what to do. Keep a "do not" only for a hard limit, with the correct action beside it.
- End each step with a condition that the agent can check.
- Remove a line that changes no behavior or is no longer true. For a rule that a check can enforce, use the skill `no-prose`.

**Reply:** summary of the skill or file, key design decisions, validation notes.
