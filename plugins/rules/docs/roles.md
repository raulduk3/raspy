# Roles

A role is a named way of work for an agent, for example an engineering role. The plugin knows three general roles. A machine gives each role its own name, its own text and its own skills. This page says which files do that and which command reads them.

The names and the texts of the roles of one machine are personal. They stay in the repository of that machine, which this page calls the release. The plugin holds only the mechanism and a template.

## The three general roles

| Role | Home | Purpose |
| --- | --- | --- |
| `engineer` | The home of the owner | Engineering work in a project: specification, small changes, checks and review. |
| `ops` | The home of the owner | Work on a machine, a network or a service. |
| `assistant` | A home of its own | Personal work. This role does not get the engineering skills. |

## The files

| File | Place | What it does |
| --- | --- | --- |
| `roles.json` | `~/.config/raspy/roles.json` | Gives each general role its name on this machine. With no file, each role keeps its general name. |
| Role file | `agents/NAME/role.md` in the release | The text of one role: who the agent is, its scope, its limits and its voice. `NAME` is the name of the role on the machine. |
| Role skill | `agents/NAME/skills/SKILL/` in the release | A skill that belongs to one role. |
| Role table | `agents/skills.json` in the release | Gives each role its list of skills. |

An example of `roles.json`:

```json
{"engineer": "ada", "assistant": "max", "ops": "kit"}
```

A name is a lowercase word. It can hold digits and hyphens after the first letter.

## The role table

The role table has one row for each name. A row lists the skills that a home of that role gets, in addition to the session entry `develop`.

```json
{
  "max": [],
  "kit": [],
  "ada": ["agents/ada/skills/engineering", "raspy", "implement"]
}
```

An entry has one of two forms:

| Form | Example | Meaning |
| --- | --- | --- |
| A path in the release | `agents/ada/skills/engineering` | The skill folder at that path. |
| A skill name | `raspy` | The skill of that name in a plugin of raspy or in the release. A skill of the release wins over a plugin skill of the same name. |

An entry that names no skill stops the installer with a message, and the installer changes nothing.

## What the installer does

`ai-guardrails install` equips one home. It reads the release that `--release` names, or the active release.

```
ai-guardrails install
```

```
ai-guardrails install --role max
```

| Call | Skills of the home | Role files |
| --- | --- | --- |
| No `--role` (the home of the owner) | Each skill of each plugin of raspy and of the release. | One link `~/.claude/agents/NAME.md` for each role file, so that `claude --agent NAME` starts a session in that role. |
| `--role NAME` | The session entry and the row of `NAME` in the role table. | None. |

The option `--role` takes only the name of the role `assistant`. The roles `engineer` and `ops` work in the home of the owner, which gets each skill. Their rows in the table serve the clients that load skills from the table, for example a Pi session of a role.

```
ai-guardrails status
```

The status prints one line for each link or block that is missing or old. It prints nothing for a correct home.

## The template

`templates/agents/` of this plugin holds one example of each file: a role table and a role file for the role `engineer`. The role file has the parts of a role and no identity. Copy the folder into the release, give the role its name, and write the text of each part. The table of the template has the general names as keys. Where `roles.json` gives a role a name, give its row that name also: the installer finds a row by the name on the machine.
