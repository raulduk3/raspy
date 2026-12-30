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
        skill(self.raspy / 'plugins/method/skills/raspy', flag=True)
        skill(self.raspy / 'plugins/method/skills/how', flag=True)
        skill(self.raspy / 'plugins/implement/skills/implement', flag=True)
        # The release of the machine: one skill of its own, one skill of a role, and the role table.
        skill(self.release / 'skills/local')
        skill(self.release / 'agents/engineer/skills/engineering')
        self.table({'assistant': [], 'ops': [], 'engineer': ['agents/engineer/skills/engineering', 'raspy', 'implement']})
        patch = mock.patch.dict(os.environ, {'RASPY_HOME': str(self.raspy)})
        patch.start()
        self.addCleanup(patch.stop)

    def table(self, data):
        (self.release / 'agents').mkdir(parents=True, exist_ok=True)
        (self.release / 'agents/skills.json').write_text(json.dumps(data))

    def names(self, role=None):
        return sorted(guardrails.wanted_skills(self.release, role))


class Skills(Tree):
    """The skills that a home links: each skill for the owner, the session entry and one table row for a role."""

    def test_the_owner_gets_each_skill_of_the_release_and_of_each_plugin(self):
        self.assertEqual(self.names(), ['develop', 'engineering', 'how', 'implement', 'local', 'raspy'])

    def test_a_skill_of_the_release_wins_over_a_plugin_skill_of_the_same_name(self):
        own = skill(self.release / 'skills/how')
        self.assertEqual(guardrails.wanted_skills(self.release)['how'], own)

    def test_a_role_gets_the_session_entry_and_its_row_by_path_or_by_name(self):
        self.assertEqual(self.names('assistant'), ['develop'])
        self.assertEqual(self.names('engineer'), ['develop', 'engineering', 'implement', 'raspy'])
        wanted = guardrails.wanted_skills(self.release, 'engineer')
        self.assertEqual(wanted['develop'], self.base)
        self.assertEqual(wanted['engineering'], self.release / 'agents/engineer/skills/engineering')
        self.assertEqual(wanted['raspy'], self.raspy / 'plugins/method/skills/raspy')

    def test_a_path_of_a_release_that_no_longer_holds_the_skill_resolves_by_its_name(self):
        # A table can name skills/raspy, a path that the release no longer holds; the skill is a plugin skill now.
        self.table({'engineer': ['skills/raspy', 'skills/implement']})
        self.assertEqual(self.names('engineer'), ['develop', 'implement', 'raspy'])
        # While the release still holds the folder, the path wins: the release and the table change together.
        own = skill(self.release / 'skills/raspy')
        self.assertEqual(guardrails.wanted_skills(self.release, 'engineer')['raspy'], own)

    def test_a_release_with_its_own_session_entry_gives_it_to_a_role(self):
        own = skill(self.release / 'skills/develop')
        self.assertEqual(guardrails.wanted_skills(self.release, 'assistant'), {'develop': own})

    def test_an_entry_that_names_no_skill_stops_the_command_and_changes_no_home(self):
        self.table({'assistant': ['nothing-here']})
        with self.assertRaises(guardrails.NoSkill):
            guardrails.wanted_skills(self.release, 'assistant')
        with mock.patch.dict(os.environ, {'HOME': str(self.home)}), mock.patch('sys.stderr'):
            code = guardrails.main(['install', '--home', str(self.home), '--release', str(self.release), '--role', 'assistant'])
        self.assertEqual(code, 1)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_the_links_of_a_home_point_into_the_release_and_into_the_install_of_raspy(self):
        notes = guardrails.link_skills(self.home, self.release)
        self.assertEqual(notes, [])
        for rel in guardrails.SKILL_DIRS:
            links = {path.name: os.readlink(path) for path in (self.home / rel).iterdir()}
            self.assertEqual(sorted(links), self.names(), rel)
            self.assertEqual(links['how'], str(self.raspy / 'plugins/method/skills/how'))
            self.assertEqual(links['local'], str(self.release / 'skills/local'))

    def test_a_link_into_an_older_platform_install_moves_and_a_role_home_loses_the_other_skills(self):
        base = self.home / '.claude/skills'
        base.mkdir(parents=True)
        (base / 'how').symlink_to('/opt/machine/current/skills/how')        # a link into the machine layer
        (base / 'gone').symlink_to('/opt/machine/current/skills/gone')      # a skill that left the machine layer
        (base / 'mine').symlink_to(self.tmp / 'elsewhere')                  # a link of the user
        with mock.patch.dict(os.environ, {'RASPY_MACHINE_SHARE': '/opt/machine'}):
            guardrails.link_skills(self.home, self.release)
        self.assertEqual(os.readlink(base / 'how'), str(self.raspy / 'plugins/method/skills/how'))
        self.assertFalse((base / 'gone').is_symlink())
        self.assertTrue((base / 'mine').is_symlink())
        guardrails.link_skills(self.home, self.release, 'engineer')
        # `how` is a link into the install of raspy that the role does not get, so it goes. `local` stays in this
        # test only: the release of the test is a temporary folder, which is no platform install.
        self.assertEqual(sorted(path.name for path in base.iterdir()),
                         ['develop', 'engineering', 'implement', 'local', 'mine', 'raspy'])

    def test_each_skill_keeps_its_invocation_flag_through_the_link(self):
        guardrails.link_skills(self.home, self.release)
        flags = {path.name: FLAG in (path / 'SKILL.md').read_text() for path in (self.home / '.agents/skills').iterdir()}
        self.assertEqual(flags, {'raspy': True, 'how': True, 'implement': True, 'develop': False,
                                 'engineering': False, 'local': False})


class Template(unittest.TestCase):
    """The example of a role table and of a role file (templates/agents)."""

    def test_the_role_file_has_the_parts_of_a_role_and_the_table_has_the_three_general_roles(self):
        text = (ROOT / 'templates/agents/engineer/role.md').read_text()
        self.assertTrue(text.startswith('---\nname: engineer\ndescription: '))
        for part in ('## Scope', '## Work with the owner', '## Memory', '## Boundaries', '## Voice'):
            self.assertIn(part, text, part)
        table = json.loads((ROOT / 'templates/agents/skills.json').read_text())
        self.assertEqual(sorted(table), ['assistant', 'engineer', 'ops'])

    def test_each_entry_of_the_example_table_names_a_skill_of_a_plugin_of_this_tree(self):
        plugins = ROOT.parent
        if not (plugins / 'method/skills').is_dir():
            self.skipTest('the plugins method and implement are not beside this plugin')
        table = json.loads((ROOT / 'templates/agents/skills.json').read_text())
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {'RASPY_HOME': str(plugins.parent)}):
            release = Path(tmp)
            (release / 'agents').mkdir()
            (release / 'agents/skills.json').write_text(json.dumps(table))
            self.assertEqual(sorted(guardrails.wanted_skills(release, 'engineer')), ['develop', 'implement', 'raspy'])
            self.assertEqual(sorted(guardrails.wanted_skills(release, 'assistant')), ['develop'])


class CodexFolder(Tree):
    """Codex reads ~/.agents/skills, so the installer makes no link in ~/.codex/skills (SRS-SK-01)."""

    def test_no_link_goes_into_the_codex_folder_and_an_old_link_of_ours_goes(self):
        old = self.home / '.codex/skills'
        old.mkdir(parents=True)
        (old / 'how').symlink_to(self.raspy / 'plugins/method/skills/how')        # a link of an older install
        (old / 'mine').symlink_to(self.tmp / 'elsewhere')                          # a link of the user
        (old / 'own').mkdir()                                                      # a folder of the user
        self.assertIn(f'{old / "how"}: an old link of the platform (Codex reads ~/.agents/skills)',
                      guardrails.status(self.home, self.release))
        guardrails.link_skills(self.home, self.release)
        self.assertEqual(sorted(path.name for path in old.iterdir()), ['mine', 'own'])
        self.assertEqual(sorted(path.name for path in (self.home / '.agents/skills').iterdir()), self.names())
        self.assertNotIn('.codex/skills', ' '.join(guardrails.status(self.home, self.release)))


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

    def test_a_hand_made_copy_goes_only_when_the_block_gives_its_part(self):
        rule = '<!-- output-rule: begin (by hand) -->\nOld rule.\n<!-- output-rule: end -->\n'
        loop = '<!-- break-the-loop: begin -->\nOld loop.\n<!-- break-the-loop: end -->\n'
        path = Path(tempfile.mkdtemp()) / 'AGENTS.md'
        self.addCleanup(shutil.rmtree, path.parent)
        path.write_text(f'Mine.\n\n{rule}\n{loop}')
        block = f'{guardrails.BEGIN}\n## Output format\n{guardrails.END}'
        guardrails.write_block(path, block)
        text = path.read_text()
        self.assertNotIn('Old rule.', text)
        self.assertIn('Old loop.', text)
        self.assertIn('Mine.', text)
        guardrails.write_block(path, block, '## Break the loop\n')
        self.assertEqual(path.read_text(), f'Mine.\n\n{block}\n')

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

    def test_a_block_with_the_marks_before_the_name_raspy_is_text_of_the_owner(self):
        (self.release / 'skills/develop').mkdir(parents=True)
        path = self.home / '.codex/AGENTS.md'
        path.parent.mkdir(parents=True, exist_ok=True)
        older = [mark.replace('raspy', 'dev-platform', 1) for mark in (guardrails.BEGIN, guardrails.END)]
        path.write_text(f'mine\n\n{older[0]}\nold text\n{older[1]}\n\nalso mine\n')
        guardrails.write_block(path, guardrails.block('codex', self.release))
        text = path.read_text()
        self.assertEqual(text.count(guardrails.BEGIN), 1)
        self.assertIn(older[0] + '\nold text\n' + older[1], text)

    def test_the_public_base_names_people_and_roles_by_the_general_terms(self):
        text = (ROOT / 'skills/develop/SKILL.md').read_text()
        for term in ('the owner', 'the engineering role', 'operations role', 'the personal role', 'the machine'):
            self.assertIn(term, text, term)
        self.assertTrue(text.startswith('---\nname: develop\n'))
        for part in ('## Output format', '## Source control', '**R1**', '**R10**', '| Tier | Kind | Refs | Landing |'):
            self.assertIn(part, text, part)
        form = (ROOT / 'skills/develop/owner-words.md').read_text()
        for part in ('## Ask first', '| Word | Status | Meaning |', '`PROPOSED`', '`DECIDED`'):
            self.assertIn(part, form, part)


if __name__ == '__main__':
    unittest.main()
