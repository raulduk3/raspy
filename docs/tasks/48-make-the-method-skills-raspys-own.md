# Make the method skills raspy's own

Status: ready
Labels: spec, enhancement
Scope: plugins/method/, plugins/rules/docs/spec/SRS.md, plugins/rules/skills/develop/SKILL.md, plugins/loop/skills/loop/, plugins/sessions/skills/development-workspace/SKILL.md, README.md, .claude-plugin/marketplace.json
Depends on: none

The plugin `method` holds 46 skills that a tool builds from an unchanged copy of pstack (Lauren Tan, MIT).
Each skill names the tools of Cursor, and each one sends the agent to a page of 2,372 words that gives the
tools of this platform. An agent pays for that page in each session, and a skill cannot become shorter or
get a platform name while it is a copy. The owner decided on 2026-12-26: the skills become the skills of
raspy, adapted from pstack and from the skills of Matt Pocock (MIT), and the updates from a vendor copy stop.

Build:

- Write each skill for the tools, the commands and the source control tiers of this platform. Remove the
  notice block, the vendor copy, the overlays and the port tool.
- Make one skill `principles` from the 23 principle skills, one skill `verification-skill` from two, and
  give the model setup skill the name `models`. The names that the owner types (`raspy`, `how`, `why`,
  `bro`, `teach` and the others) stay.
- Remove the five playbooks that are stubs and the orchestration store command (TypeScript, `bun`). The
  playbook `orchestrate` uses the commands of the skill `loop`.
- Replace `docs/pstack-platform.md` with a short page `docs/method.md`.
- State both sources, with the copyright line and the license text of each, in `NOTICE`.

Specification (plugin `method`):

- Change SK-12, SK-13, SK-15, SK-16, SK-17, SK-26, SK-39, SK-47 and SK-48: they speak of the method skills,
  not of a port.
- Remove SK-14 (overlays), SK-40 (orchestration store) and SK-41 (left-out paths).
- Add SK-52: the text of the method skills stays in a word limit.
- The model resolver keeps its name `pstack-model` and its file names. A change of those names touches the
  plugins `loop` and `sessions` and each machine layer, and it is a different task.

Acceptance:

- No Markdown file of a method skill names a tool of a different platform; a test holds the list of terms.
- Each skill, playbook, principle and file that a method skill names exists.
- The check of the repository passes, and `raspy-spec check` shows no fault and no gap for the plugin.
- `docs/skill-map.tsv` gives each upstream skill a home that exists.

Limit: a home that has links to the old skill names keeps dead links until the machine equips it again.
