# Add the parts of the Pocock skills that raspy lacks

Status: ready
Labels: enhancement
Scope: plugins/method/, plugins/spec/, README.md, .claude-plugin/, docs/tasks/
Depends on: 51

The owner decided on 2026-12-27: raspy takes five parts and the skill `perfect-docs`. It does not take the rule for tagged logs.

Build:

- The playbook `bug-fix` makes the failing case smaller before the search for the cause.
- The skill `interrogate` reports the standards of the repository and the specification as two axes.
- The skill `intake` cuts tasks as vertical slices.
- The playbook `authoring-a-skill` has rules for an instruction file.
- The skill `teach` keeps a lesson record outside the repositories.
- The skill `perfect-docs` gives the target for a set of documents, with a route in `/raspy`.

Done when `bin/check` passes and `docs/skill-map.tsv` gives the new home of each part.
