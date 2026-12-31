# Add a script that finds a session record and makes a digest

## Parent

None.

## What to build

One script in the folder of the skill `reflect`. It takes a session id, finds the record of that session in the
records folder of the client, and writes a digest: only the lines of the owner and of the assistant, with each
tool result cut to a short length. The skill sends the digest to its reviewers in place of the full record.

The reason: one record was larger than 2 MB and repeated its request lines, and a fork had a second record with
the same first prompt. The session found its record by hand.

## Specification

None.

## Acceptance criteria

- [ ] The script prints the path of the record for a session id, and exits with an error for an id that has no
      record: a test with a temporary records folder.
- [ ] The digest of a sample record holds each owner line and no tool result longer than the limit: the same
      test.
- [ ] Section 1 of the skill `reflect` names the script, and keeps the digest by hand for a client with no
      records: a read of the skill text.

## Blocked by

None: can start now.

## Status

open. An agent can finish it alone.
