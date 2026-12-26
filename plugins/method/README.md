# method

The engineering method of the platform. The plugin holds 46 skills that are ports of pstack, the set of engineering skills by Lauren Tan (MIT). The skill `/raspy` is the front door: it routes an engineering task to a playbook, and the playbooks use the other skills and the 23 principle skills.

The text of the vendor stays as she wrote it. A port makes a small set of declared changes, so that a newer vendor copy needs one new port and one read of the difference. The page [docs/pstack-platform.md](docs/pstack-platform.md) says what her Cursor names mean on this platform.

The tools need Python 3. They use no package outside the standard library. Some scripts of the skill `raspy` need `bun` or `node`.

## What the plugin adds

| Part | What it does |
| --- | --- |
| `skills/` | The 46 ported skills. `ported.txt` lists them. A person starts a skill with `/<name>` (in Codex `$<name>`, in Pi `/skill:<name>`); two ports have no flag that stops a start by the model: `unslop` and `typescript-best-practices`. A skill with the flag also has `agents/openai.yaml`, the same setting for Codex, which does not read the flag. |
| `bin/pstack-port` | Builds `skills/` from the vendor copy and the overlays. `pstack-port --check` exits with 1 when `skills/` differs from a new port. |
| `bin/pstack-model` | The model resolver. A skill names a tier of model (`judgment-max`, `implementation-xhigh`) and not a product. The resolver turns a role or a tier into one model and one effort for a runtime. |
| `overlays/` | The files that replace a vendor file: the skill `setup-pstack`, the skills `unslop` and `typescript-best-practices` with no invocation flag, and for `/raspy` seven playbooks, the worktree audit and the package file of its scripts. |
| `vendor/pstack/` | The unmodified copy of pstack, with its license and the record `UPSTREAM` (source, commit, date). |
| `docs/pstack-platform.md` | The map from the Cursor names of the vendor text to the tools of this platform. |
| `docs/skill-map.tsv` | One row for each skill of pstack and of the skills of Matt Pocock, with its home in raspy. |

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

The plugins `loop` and `sessions` start `pstack-model` by its name on the command path.

## A newer vendor copy

1. Replace `vendor/pstack/` with the new copy of the upstream path.
2. Update `vendor/pstack/UPSTREAM`.
3. Run `bin/pstack-port`.
4. Read `git diff skills/`, and correct each overlay that the upstream change touched.

Do not edit `vendor/pstack/` or `skills/` by hand.

## Skills and homes

Claude Code loads the skills of an installed plugin. On a machine that equips each home with `ai-guardrails` of the plugin `rules`, the installer links each skill of each plugin into the skill folders of the home, for Claude Code, Codex and Pi.

## License

The plugin is MIT, as the repository. pstack is MIT, Copyright (c) 2026 Lauren Tan. The file [NOTICE](NOTICE) holds its license text, and `vendor/pstack/LICENSE` is her file.

## Tests

```
python3 -m unittest discover -s tests -p 'test_*.py'
```
