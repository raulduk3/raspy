---
name: distill
description: "Turn a raw record (a meeting transcript, a message, an email, notes) into a short list of candidate requirements, each compared with the code and the open tickets. Use for 'distill this', or when a raw record must become something that the owner can decide on."
---

# distill

A raw record holds many statements. Most of them are not work. Find the statements that are, and give the
owner one list to decide on. This skill files nothing and changes no file of a repository.

1. **Source.** The raw record stays where the owner keeps it. Do not copy it into a repository. Refer to
   it by date and type only, for example "client call, 2026-09-17". Write no quote and no name of a
   private person.
2. **Extract.** Write each candidate as one sentence with MUST, MUST NOT or SHOULD. Give it a kind:
   bug, change, feature or question.
3. **Compare.** Read the code and the open tickets that each candidate touches. Give each candidate one
   of these: already true, small change, large change, contradicts what exists, new, or not clear.
   Cite the file or the ticket.
4. **Size.** S, M, L or XL, with one line that says what gives the size.
5. **Report.** One HTML file with no styles outside the repository, with one table: number, statement,
   kind, comparison, size. Give the path and the three candidates that matter most.

The owner selects the candidates. The skill `intake` turns the selected candidates into a specification and
tickets.
