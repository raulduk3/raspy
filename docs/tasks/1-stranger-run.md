# Run the path of a new person in the check

## Parent

None.

## What to build

One test in the check of this repository that does the first steps of a new person with an empty home: no
settings file, no registry and no remote. The test makes a new repository with `new-repo`, gives it a
specification from the templates, runs `raspy-spec check`, and sends a push of the base and a force push to the
command guard. The test fails when a step needs a file or a command that this repository does not hold.

The reason: a search for the names of one machine found nothing, but the path of a new person had three stops
that no test showed.

## Specification

None.

## Acceptance criteria

- [ ] The test runs with a temporary home and passes: `bin/check`.
- [ ] The test fails when a skill text or a command names a settings file that no command of this repository
      writes: change one path in a copy and run the test.
- [ ] Each refusal of the guard in the test names the tier and its source: the output of the test.

## Blocked by

None: can start now.

## Status

open. An agent can finish it alone.
