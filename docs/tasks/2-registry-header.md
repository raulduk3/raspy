# Give the registry a header that names its writer

## Parent

None.

## What to build

When `new-repo --register` makes the file `repos.conf`, it writes a first comment line that names the command
that writes the file and says that a person can edit it. A registry of an older release can hold a header that
names a command that is gone; the reader of the tiers ignores a comment line, and the document of the source
control tiers says which command writes the file today.

The reason: a session read the tier from a registry whose header named a command that does not exist, with no
way to know if the file was current.

## Specification

None.

## Acceptance criteria

- [ ] A new registry starts with a comment that names `new-repo --register`: a test of `new-repo` with a
      temporary registry path.
- [ ] A second run adds one line and keeps the header one time: the same test.
- [ ] The reader of the tiers gives the same result for a registry with and without a header: a test of the
      plugin `rules`.

## Blocked by

None: can start now.

## Status

open. An agent can finish it alone.
