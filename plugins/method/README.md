# method

The engineering method of the platform: 33 skills that raspy owns. The skill `/raspy` is the front door. It routes an engineering task to a playbook, and the playbooks use the other skills and the skill `principles`.

The skills are adapted from pstack by Lauren Tan and from the skills of Matt Pocock. Each skill is written for the tools, the commands and the source control tiers of this platform, so an agent acts on a skill with no page that translates it. The page [docs/method.md](docs/method.md) says how the parts connect.

The tools need Python 3. They use no package outside the standard library. One script of the skill `raspy` and the script of the skill `statechart` need `node`.

## What the plugin holds

| Part | What it does |
| --- | --- |
| `skills/` | The 33 skills. A person starts a skill with `/<name>` (in Codex `$<name>`, in Pi `/skill:<name>`). Two skills have no flag that stops a start by the model: `unslop` and `typescript-best-practices`. A skill with the flag also has `agents/openai.yaml`, the same setting for Codex, which does not read the flag. |
| `skills/raspy/playbooks/` | One file for each kind of task: a feature, a bug, a refactoring, an investigation and 14 others. |
| `skills/principles/` | One skill with the 24 principles, one section each. |
| `bin/pstack-model` | The model resolver. A skill names a tier of model (`judgment-max`, `implementation-xhigh`) and not a product. The resolver turns a role or a tier into one model and one effort for a runtime. |
| `docs/method.md` | How an agent reaches a skill, a playbook and a principle, which skill takes which work, and which steps stay with the owner. |
| `docs/skill-map.tsv` | One row for each skill of the two sources, with its home in raspy. |

## The skills

| Skill | Use |
| --- | --- |
| `raspy` | The front door: one engineering change that needs rigor. |
| `principles` | The principles that the other skills cite. |
| `how`, `why` | Explain how code works; find why it is as it is. |
| `architect`, `arena`, `swarm` | Compare designs before code; compare solutions; give one job to many workers. |
| `interrogate`, `blast-radius`, `no-comments` | Review a change with more than one model family; find what a change can break; remove comments that the code makes unnecessary. |
| `tdd`, `verification-skill` | Write the test first; make and keep a skill that proves an application works. |
| `figure-it-out`, `automate-me`, `show-me-your-work` | Find a fact by a test, not a question; turn repeated work into a tool; keep a log of decisions. |
| `recall`, `reflect`, `teach`, `bro` | Search earlier sessions; learn from a finished task; explain a body of work; give a short plain answer. |
| `unslop`, `technical-writing`, `typescript-best-practices` | Rules for prose, for documents and for TypeScript. |
| `models` | Set the model file of the machine. |
| `sharpen`, `reframe`, `in-your-own-words` | Make a task deeper; give the expert words for it; restate the goal. |
| `benchmark-checklist` | Examine a measured performance number before a report. |
| `correct`, `no-prose` | Make a repeated mistake impossible; replace instruction text with checks. |
| `formal-verification-skill`, `statechart` | Make and keep a skill that formally verifies code; check a TLA+ model or a Lean 4 proof and draw it. |
| `ketchup`, `method-help` | Tell the owner what changed and what waits for them; answer a question about the method. |

## The model file

`pstack-model` reads three places, and the later place wins line by line:

| Place | Purpose |
| --- | --- |
| The defaults (`pstack-model defaults`) | Each tier and each role has a line. |
| `/etc/raspy/pstack-models.md` | The file of the machine, for each user. `RASPY_PSTACK_SYSTEM` names a different file. |
| `~/.config/raspy/pstack-models.md` | The file of one user. `RASPY_PSTACK_MODELS` names a different file. |

The defaults hold a start line for each of the three general roles: `assistant start`, `ops start` and `engineer start`. A machine that gives a role its own name adds a `<name> start` line to its file.

```
pstack-model resolve 'judgment and prose' --runtime claude
pstack-model show
```

The plugins `loop` and `sessions` start `pstack-model` by its name on the command path. The command and its files keep that name from the time when the skills were a copy of pstack.

## A change to a skill

Edit the file of the skill. Then run the tests: they refuse a term of a different platform, a name that leads to no file, a product name of a model, and a text above the word limits.

A new skill of one of the two sources comes in by hand: write it for this platform, and give its row in `docs/skill-map.tsv` the new status.

## Skills and homes

Claude Code loads the skills of an installed plugin. On a machine that equips each home with `ai-guardrails` of the plugin `rules`, the installer links each skill of each plugin into the skill folders of the home, for Claude Code, Codex and Pi.

## License

The plugin is MIT, as the repository. The two sources are MIT: pstack, Copyright (c) 2026 Lauren Tan, and the skills of Matt Pocock, Copyright (c) 2026 Matt Pocock. The file [NOTICE](NOTICE) holds the sources, the commits and the license text.

## Tests

```
python3 -m unittest discover -s tests -p 'test_*.py'
```
