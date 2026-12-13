"""The skills and the session entry of a home (raspy_rules.guardrails): which skills a home links, how a role
entry resolves, and how the marked block joins the public session entry with the values of one machine.

Each test builds a machine release, an install of raspy and a home in a temporary folder. RASPY_HOME names the
install, as on a machine."""
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'lib'))
from raspy_rules import guardrails  # noqa: E402

FLAG = 'disable-model-invocation: true'


def skill(folder, flag=False):
    folder.mkdir(parents=True, exist_ok=True)
    lines = ['---', f'name: {folder.name}', f'description: The skill {folder.name}.'] + ([FLAG] if flag else []) + ['---', '']
    (folder / 'SKILL.md').write_text('\n'.join(lines))
    return folder


class Tree(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.release = self.tmp / 'release'
        self.raspy = self.tmp / 'raspy'
        self.home = self.tmp / 'home'
        self.home.mkdir()
        # The install of raspy: the public session entry, one port and one more skill, in three plugins.
        self.base = skill(self.raspy / 'plugins/rules/skills/develop')
        skill(self.raspy / 'plugins/method/skills/dev-plat', flag=True)
        skill(self.raspy / 'plugins/method/skills/how', flag=True)
        skill(self.raspy / 'plugins/loop/skills/setup-rig', flag=True)
        # The release of the machine: one skill of its own, one skill of a role, and the role table.
        skill(self.release / 'skills/local')
        skill(self.release / 'agents/engineer/skills/engineering')
        self.table({'assistant': [], 'ops': [], 'engineer': ['agents/engineer/skills/engineering', 'dev-plat', 'setup-rig']})
        patch = mock.patch.dict(os.environ, {'RASPY_HOME': str(self.raspy)})
        patch.start()
        self.addCleanup(patch.stop)

    def table(self, data):
        (self.release / 'agents').mkdir(parents=True, exist_ok=True)
        (self.release / 'agents/skills.json').write_text(json.dumps(data))

    def names(self, role=None):
        return sorted(guardrails.wanted_skills(self.release, role))


class SessionEntry(Tree):
    """The marked block: the base of the plugin, then the values of the machine, the two rules and the words."""

    def test_with_no_entry_in_the_release_the_block_names_the_public_base(self):
        text = guardrails.block('claude', self.release)
        self.assertEqual(text.splitlines()[1], f'@{self.base}/SKILL.md')
        self.assertIn(f'read and apply {self.base}/SKILL.md', guardrails.block('codex', self.release))

    def test_a_release_with_its_own_entry_keeps_it(self):
        own = skill(self.release / 'skills/develop')
        self.assertEqual(guardrails.block('claude', self.release).splitlines()[1], f'@{own}/SKILL.md')
        self.assertEqual(guardrails.session_entry(self.release), own)

    def test_with_no_values_file_and_no_words_the_block_has_the_entry_and_the_two_rules(self):
        lines = guardrails.block('claude', self.release).splitlines()
        self.assertEqual(lines, [guardrails.BEGIN, f'@{self.base}/SKILL.md', '', guardrails.COMMIT_RULE, '',
                                 guardrails.NAMING_RULE, guardrails.END])

    def test_the_values_of_the_machine_follow_the_entry_and_the_words_come_last(self):
        (self.release / 'skills/develop').mkdir(parents=True)
        values = self.release / guardrails.MACHINE_VALUES
        values.write_text('# Names of this machine\n\nThe owner is Sam.\n')
        words = self.release / guardrails.OWNER_WORDS
        words.write_text('# Words\n\n| ship | DECIDED | Deploy to staging. |\n')
        claude = guardrails.block('claude', self.release).splitlines()
        self.assertEqual(claude[1:4], [f'@{self.base}/SKILL.md', '', f'@{values}'])
        self.assertEqual(claude[-2], f'@{words}')
        for kind in ('codex', 'pi'):
            text = guardrails.block(kind, self.release)
            places = [text.index(part) for part in ('read and apply', 'The owner is Sam.', guardrails.COMMIT_RULE,
                                                    guardrails.NAMING_RULE, '| ship | DECIDED |')]
            self.assertEqual(places, sorted(places), kind)
            self.assertNotIn(f'@{values}', text)

    def test_the_status_reports_a_block_whose_values_changed(self):
        (self.release / 'skills/develop').mkdir(parents=True)
        values = self.release / guardrails.MACHINE_VALUES
        values.write_text('The owner is Sam.\n')
        path = self.home / '.codex/AGENTS.md'
        guardrails.write_block(path, guardrails.block('codex', self.release))
        self.assertIn(guardrails.block('codex', self.release), path.read_text())
        values.write_text('The owner is Kim.\n')
        self.assertNotIn(guardrails.block('codex', self.release), path.read_text())
        # Claude Code follows the include, so its block does not change with the text of the file.
        self.assertIn(f'@{values}', guardrails.block('claude', self.release))

    def test_the_public_base_names_people_and_roles_by_the_general_terms(self):
        text = (ROOT / 'skills/develop/SKILL.md').read_text()
        for term in ('the owner', 'the engineering role', 'operations role', 'the personal role', 'the machine'):
            self.assertIn(term, text, term)
        self.assertTrue(text.startswith('---\nname: develop\n'))
        for part in ('## Output format', '## Source control', '**R1**', '**R11**', '| Tier | Kind | Refs | Landing |'):
            self.assertIn(part, text, part)
        form = (ROOT / 'skills/develop/owner-words.md').read_text()
        for part in ('## Ask first', '| Word | Status | Meaning |', '`PROPOSED`', '`DECIDED`'):
            self.assertIn(part, form, part)


if __name__ == '__main__':
    unittest.main()
