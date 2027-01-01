### Eval

**You own the experiment design. Plan, blind, run, synthesize.**

Blinding rules, with no exception:

- No directory, file or prompt that a candidate sees has one of these words: `eval`, `test`, `judge`, `experiment`, `rubric`, `score`, `compare`, `benchmark`, `candidate`, `arena`.
- The candidate prompt reads as a usual request. It states the goal, not the experiment.
- Do not ask a candidate which skills, principles or files it applied. Ask for design notes in general.
- Use directory and slug names that a project could have.
- Do not tell a candidate that other candidates exist.
- The judge sees outputs by neutral label only, never by model name.
- For two variants, one judge scores the two sets in one pass on one scale, blind to the set of each output.

Steps:

1. **Frame.** State the variant and the behavior that is success. Write a rubric of 3 to 6 concrete criteria, for the judge only.
2. **Prepare.** Make one work directory for each candidate, with the variant installed and the context of a real task: a project skeleton, the skills that the candidate would read.
3. **Write one prompt** that an owner would type.
4. **Start N parallel candidates**, each in a new subagent, on different models where the client has more than one, per phase B of the skill `arena`: own directory, same prompt.
5. **Start one blind judge**: a new subagent that saw no candidate, on a different model where the client has one, per phase C of the skill `arena`.
6. **Verify from session records, not from claims.** Use the records of the client, for example Claude Code: `~/.claude/projects/<workspace path with / as ->/*.jsonl`. Codex: `~/.codex/sessions/<yyyy>/<mm>/<dd>/*.jsonl`, filtered by `cwd`. Read only the records of the active workspace. Grade from the files that each candidate opened and the shape of its code.
7. **Read each candidate output in full yourself.** Compare it with the verdict of the judge. A difference means a biased model or an ambiguous rubric.

**Reply:** the variant, the rubric, notes for each candidate, the verdict of the judge, your synthesis, and a recommendation to promote the variant or not.
