# Software Design Description

How the software is built to meet each requirement, item by item, with the code and tests that carry it.

## Document control

| Field               | Value                                                                                                                                |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| Product             | Name of the software.                                                                                                                |
| Target version      | The release this document describes.                                                                                                 |
| Scope               | The design of what [SRS.md](SRS.md) requires, and nothing it does not.                                                               |
| Authority           | This document decides how the software is built. Where code and this document disagree, one is wrong; say which, with evidence.      |
| Companion documents | [SRS.md](SRS.md) states what the software must do.                                                                                   |
| Change control      | Only the owner's word changes a sentence. A change edits the exact lines. Git records the change. No decision record is written.     |

## Normative language

This document states no requirement. `MUST` and `MUST NOT` do not occur in it.

## Conventions

- The chapters and the sections follow the parts of the software: its interfaces, its data, its sequences and its operation. They do not copy the sections of the SRS.
- Each item is a `#### SDD-<chapter>.<section>.<n> Title` heading. One item states one technical contract.
- A trace comment follows it: `<!-- id: SDD-x.y.z | implements: SRS-XX-nn | code: path#Symbol | tests: path -->`. Each requirement that it implements also names the item.
- An item names its code and its tests. An item with no code or no test yet cites the task in `docs/tasks/` (or the issue) that carries the work: `gap: #N` in its trace comment.
- The text of an item is lists and tables. One sentence is on one line, and a line has 60 words or less.
- An item states no behavior that no SRS item requires. A new behavior goes to the SRS first.
- The document holds no status and no history.
- Items are numbered in reading order. A cited item is never renumbered; new items are appended.

Example, not part of the specification:

```text
#### SDD-1.1.1 Reject a request without a credential
<!-- id: SDD-1.1.1 | implements: SRS-XX-01 | code: src/http/auth.ts#requireCredential | tests: tests/http/auth.test.ts | gap: #12 -->

- The request handler calls `requireCredential` before routing.
- With no credential, `requireCredential` returns the rejection response.
- It logs the request id one time.

| Case | Status | Body |
| --- | --- | --- |
| No credential | 401 | The name of the missing credential |
```

## 1. First chapter

### 1.1 First section

No items yet. The first changes that the owner accepts add them here.
