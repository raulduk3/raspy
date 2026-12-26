"""docs/skill-map.tsv gives each skill of the two upstream skill sets its home in raspy."""
import os
from pathlib import Path
import re
import sys
import unittest

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
HOME = Path(os.environ.get('RASPY_HOME') or ROOT.parents[1])
MAP = ROOT / 'docs/skill-map.tsv'
COLUMNS = ['source', 'upstream', 'status', 'home', 'note']
STATUSES = {'adapted', 'covered', 'partly', 'new', 'later', 'not-taken'}
LINES = MAP.read_text().split('\n')
ROWS = [dict(zip(COLUMNS, line.split('\t'))) for line in LINES if line and not line.startswith('#')][1:]
SKILLS = sorted(path.name for path in (ROOT / 'skills').iterdir())


def target(token):
    kind, _, name = token.partition(':')
    if kind == 'skill':
        found = list(HOME.glob(f'plugins/*/skills/{name}/SKILL.md'))
        return found[0] if found else HOME / 'plugins/none/skills' / name
    if kind == 'playbook':
        return ROOT / 'skills/raspy/playbooks' / f'{name}.md'
    if kind in ('command', 'doc'):
        return HOME / 'plugins' / name
    return None


class SkillMap(unittest.TestCase):
    def test_each_row_has_the_five_cells_and_a_known_status(self):
        self.assertEqual([line for line in LINES if line and not line.startswith('#')][0].split('\t'), COLUMNS)
        self.assertRegex(MAP.read_text(), r'(?m)^# pstack: [0-9a-f]{40} ')
        self.assertRegex(MAP.read_text(), r'(?m)^# pocock: [0-9a-f]{40} ')
        for line in LINES:
            if line and not line.startswith('#'):
                self.assertEqual(len(line.split('\t')), 5, line)
        for row in ROWS:
            self.assertIn(row['status'], STATUSES, row['upstream'])
            self.assertIn(row['source'], ('pstack', 'pocock'))
        keys = [(row['source'], row['upstream']) for row in ROWS]
        self.assertEqual(len(keys), len(set(keys)))

    def test_each_home_is_a_file_of_the_tree(self):
        for row in ROWS:
            for token in row['home'].split():
                with self.subTest(upstream=row['upstream'], home=token):
                    path = target(token)
                    self.assertIsNotNone(path, f'{token}: the kind is skill, playbook, command or doc')
                    plugin = path.relative_to(HOME / 'plugins').parts[0] if path.is_relative_to(HOME / 'plugins') else ''
                    if plugin not in ('', 'none') and not (HOME / 'plugins' / plugin).is_dir():
                        self.skipTest(f'the plugin {plugin} is not beside this plugin')
                    self.assertTrue(path.exists(), f'{token} names no file')

    def test_a_status_has_the_home_or_the_note_that_it_needs(self):
        for row in ROWS:
            with self.subTest(upstream=row['upstream']):
                if row['status'] in ('adapted', 'covered', 'partly', 'new'):
                    self.assertTrue(row['home'], 'this status needs a home')
                if row['status'] in ('partly', 'later', 'not-taken'):
                    self.assertTrue(row['note'], 'this status needs a note that gives the gap or the reason')
                self.assertNotRegex(row['note'], r'/home/|/opt/|~/')

    def test_each_method_skill_is_the_home_of_an_adapted_row(self):
        adapted = [row for row in ROWS if row['status'] == 'adapted']
        for row in adapted:
            with self.subTest(upstream=row['upstream']):
                self.assertEqual(row['source'], 'pstack')
                self.assertRegex(row['home'], r'^skill:[a-z-]+$')
                self.assertIn(row['home'].partition(':')[2], SKILLS)
        self.assertEqual(sorted({row['home'].partition(':')[2] for row in adapted}), SKILLS)

    def test_the_method_page_names_this_file_and_each_status(self):
        page = (ROOT / 'docs/method.md').read_text()
        self.assertIn('docs/skill-map.tsv', page)
        for status in STATUSES:
            self.assertIn(f'`{status}`', page)


if __name__ == '__main__':
    unittest.main()
