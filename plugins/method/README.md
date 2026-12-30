# method

Nine skills for work with a coding agent. Each skill is one short text. The model starts a skill when the request fits its description; a person can also start it by name.

The skills are adapted from pstack by Lauren Tan and from the skills of Matt Pocock (both MIT). See [NOTICE](NOTICE).

| Skill | Use |
| --- | --- |
| `raspy` | The engineering mode: the steps of a goal from intake to the pull request, or one change with rigor. |
| `intake` | Ask the open decisions, then turn a goal or notes into one specification and its tickets, on the tracker of the repository. |
| `blast-radius` | Find what a change can break before the change. |
| `why` | Find why code is as it is, from history, pull requests and documents. |
| `teach` | Explain a topic to the owner until the owner can explain it back. |
| `swarm` | Split independent work across subagents and join the results. |
| `bro` | Get a second opinion from a different model. |
| `unslop` | Find and remove AI patterns in prose. |
| `typescript-best-practices` | Rules for TypeScript code. |

The skill `implement` of the plugin `implement` builds the tickets that `intake` writes.

## Tests

```
python3 -m unittest discover -s tests -p 'test_*.py'
```
