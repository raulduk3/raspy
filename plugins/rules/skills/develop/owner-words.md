# The words of the owner: one meaning for each word

This file shows the form of a word list. It is an example: the installer does not put it into an instruction file. The owner of a machine keeps the real list as the file `owner-words.md` in a values folder of the machine. `ai-guardrails install --values <folder>` gives that list to each client.

A word list applies to the prompts of the owner in all projects, on all machines and in all agents. A project can add words in its own instructions. A project cannot change a meaning in the list.

## Ask first

If a prompt names no object or no end state, and the conversation does not supply them, ask one short question before you act. Short answers to your last question are complete prompts.

- A short answer is, for example, "Continue", "Yes", "Do it" or "Done". It answers your last question or your last proposal. Do what you proposed.
- A vague verb with no object or no end state needs the question. The vague verbs are: make, do, get, ensure, make sure, improve, polish, fix (with no symptom), harden, stabilize, integrate, align, look at, assess, clean up, finalize, handle, work on, provide (with no destination).
- Ask one question only. Give your best guess as the first answer, so that the owner can say "yes".
- Do not ask when the repository, the task or the conversation already gives the object and the end state.

## Words

Status `PROPOSED`: the owner did not decide this meaning. Use it, but if a different meaning is possible in the conversation, ask one question first. Status `DECIDED`: use this meaning.

| Word | Status | Meaning |
| --- | --- | --- |
| release | PROPOSED | An example row. Make a version with a number and a tag, as the versioning document of the project says. Do not deploy it. |
