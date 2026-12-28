---
name: perfect-docs
description: "The target for the documentation of a project: quick starts, Learn, Guides and Reference, one home for each fact, and checks against the code. Use to write or audit a set of documents, or to find where a text belongs."
disable-model-invocation: true
---

# Perfect docs

Compare the documents with this target. Each gap is a finding. For the sentences, use the skill `technical-writing`.

An audit changes no file. For a change, correct the gaps that the owner asked for. Where a readme is enough, make no site: apply the one-home rule and the example rule to the readme.

## The parts

| Part | Holds | Links to |
| --- | --- | --- |
| Quick start | the shortest path from install to a working result, one for each way to use the project | Learn, Reference |
| Learn | what each concept is and why it exists, in the order to learn it | Reference |
| Guides | the steps of one task, with the title that a person searches for | Learn, Reference |
| Reference | what each public part does: function, command, flag, setting | Learn |

Each fact has one home. Each other page gives at most one line and a link. Guides are optional: take their topics from real questions. The other parts are complete.

## Learn

1. List the concepts and what each one needs first. Keep the list in your notes.
2. Order the sections so that a concept has its home before its first use. Go broad first, deep later.
3. In each section give the problem, the concept that solves it, a short example that works, and what it makes possible.
4. Put optional detail in a closed block.

## Reference

Write one entry for each public part, by hand. The heading is the name of the part. Give the signature, the inputs, the result, the errors and one link to Learn.

## Checks

Use the project's tools. A failure stops the build:

1. **Examples.** The compiler, the type checker or a test reads each code block against the current source. Mark a block that is not code.
2. **Coverage.** Each public part has an entry, and each entry names a public part.
3. **Links.** Each link and anchor leads to a target. Learn and Guides link each public name to its entry.
4. **Moved pages.** An address that goes away has a redirect or an alias.

When the owner asked only for text, propose a new check. Do not add it.

## Review

On each changed page, find: a fact told twice, a concept used before its home, a second word for one thing, a sentence with two ideas.

## Reply

The gaps, worst first, each with its file and line. Then the changes, the checks that ran, and what no check covers.
