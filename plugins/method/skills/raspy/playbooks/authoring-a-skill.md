### Authoring or modifying a skill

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

**Reply:** summary of the skill, key design decisions, validation notes.
