# Software Requirements Specification

This is a requirements specification. It holds no design and no decision.

## Document control

| Field               | Value                                                                                                                                |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| Product             | Name of the software.                                                                                                                |
| Target version      | The release this document describes.                                                                                                 |
| Scope               | What the software covers and what it does not.                                                                                       |
| Authority           | This document decides what the software does. Where code and this document disagree, one is wrong; say which, with evidence.         |
| Companion documents | [SDD.md](SDD.md) states how each requirement is met.                                                                                 |
| Change control      | Only the owner's word changes a sentence. A change edits the exact lines. Git records the change. No decision record is written.     |

## Normative language

- `MUST` states a requirement.
- `MUST NOT` states a prohibition.
- Only the capitals make a requirement, and they occur only in a requirement sentence. A proposal that is not decided does not appear here. It is a question for the owner, or a task for the person who answers it.

## Conventions

- The first chapter holds the system requirements: what the whole system is and does. Each is a `**XX-nn.**` line with the comment `<!-- id: SYS-XX-nn -->`.
- Each other section names one system requirement as its owner, in a comment below its heading: `<!-- section: SRS-2 | sys: SYS-XX-nn -->`.
- Each requirement is one sentence on a `**XX-nn.**` line: a two-letter area code and a two-digit number. The sentence has `MUST` or `MUST NOT` one time, and it has 25 words or less.
- A trace comment follows it: `<!-- id: SRS-XX-nn | sdd: SDD-x.y.z -->`. The SDD item that it names also names the requirement.
- Bullets follow the trace comment. Use only these parts: `Actor`, `Behavior`, `Observable`, `On failure`, `Verified by` and `Limits`. `Verified by` is necessary.
- A requirement names no file, no function and no table. Those names belong to the SDD.
- The document holds no status. An item with a known gap cites the task in `docs/tasks/` (or the issue) that carries the work: `gap: #N` in its trace comment.

Example, not part of the specification:

```text
**XX-01.** When a request carries no credential, the service MUST reject the request.
<!-- id: SRS-XX-01 | sdd: SDD-1.1.1 | gap: #12 -->

- Actor: a client that sends a request.
- Behavior: the service rejects the request before any work is done.
- Observable: the response status is 401 and the body names the missing credential.
- On failure: the rejection is logged once with the request id.
- Verified by: a test that sends a request with no credential and checks the response.
- Limits: the rejection is returned within 100 ms.
```

## 1. System requirements

No system requirements yet. The first changes that the owner accepts add them here.

## 2. First area

No requirements yet. The first changes that the owner accepts add them here.
