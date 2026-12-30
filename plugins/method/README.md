# method

31 skills for work with a coding agent. Each skill is a text, and the skill `raspy` has 17 playbooks. The model starts a skill when the request fits its description; a person can also start it by name.

The skills are adapted from pstack by Lauren Tan and from the skills of Matt Pocock (both MIT). See [NOTICE](NOTICE).

| Skill | Use |
| --- | --- |
| `raspy` | The engineering mode: the steps of a goal from intake to the pull request, or one change with rigor. |
| `intake` | Ask the open decisions, then turn a goal or notes into one goal and its issues, on the tracker of the repository. |
| `blast-radius` | Find what a change can break before the change. |
| `why` | Find why code is as it is, from history, pull requests and documents. |
| `teach` | Explain a topic to the owner until the owner can explain it back. |
| `swarm` | Split independent work across subagents and join the results. |
| `bro` | Get a second opinion from a different model. |
| `unslop` | Find and remove AI patterns in prose. |
| `typescript-best-practices` | Rules for TypeScript code. |
| `architect`, `how`, `interrogate`, `reframe`, `sharpen`, `figure-it-out`, `principles`, `arena` | Think and design: explore a system, design across a boundary, review with a panel, compare designs. |
| `tdd`, `verification-skill`, `formal-verification-skill`, `benchmark-checklist`, `show-me-your-work`, `correct` | Prove: a test first, a run on the real surface, an invariant, a performance number, a decision trail. |
| `technical-writing`, `perfect-docs`, `no-comments`, `no-prose`, `ketchup` | Write: documents, comments, a check in place of instruction text, a summary of what changed. |
| `recall`, `reflect`, `automate-me` | Learn: earlier sessions, the lessons of this session, repeated work. |

The skill `implement` of the plugin `implement` builds the issues that `intake` writes.

## Tests

```
python3 -m unittest discover -s tests -p 'test_*.py'
```
