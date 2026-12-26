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
STATUSES = {'ported', 'covered', 'partly', 'new', 'waits', 'not-taken'}
LINES = MAP.read_text().split('\n')
ROWS = [dict(zip(COLUMNS, line.split('\t'))) for line in LINES if line and not line.startswith('#')][1:]
PORTED = (ROOT / 'ported.txt').read_text().split()
VENDOR = {'automations/benny/' + p.parent.name if 'automations' in p.parts else p.parent.name
          for p in (ROOT / 'vendor/pstack').rglob('SKILL.md')}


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
                if row['status'] in ('ported', 'covered', 'partly', 'new'):
                    self.assertTrue(row['home'], 'this status needs a home')
                if row['status'] in ('partly', 'waits', 'not-taken'):
                    self.assertTrue(row['note'], 'this status needs a note that gives the gap or the reason')
                self.assertNotRegex(row['note'], r'/home/|/opt/|~/')

    def test_the_map_agrees_with_the_port_and_the_vendor_copy(self):
        pstack = {row['upstream']: row for row in ROWS if row['source'] == 'pstack'}
        for name in PORTED:
            upstream = 'poteto-mode' if name == 'raspy' else name
            self.assertEqual((pstack[upstream]['status'], pstack[upstream]['home']), ('ported', f'skill:{name}'))
        self.assertEqual(sum(1 for row in pstack.values() if row['status'] == 'ported'), len(PORTED))
        # A skill of the vendor copy is ported or not taken. A row that waits names a skill of a newer vendor copy:
        # after a new port, this test fails until each such row has its new status.
        for name in sorted(VENDOR):
            self.assertIn(name, pstack, f'{name} of the vendor copy has no row')
            self.assertIn(pstack[name]['status'], ('ported', 'not-taken'), name)
        for name, row in pstack.items():
            if row['status'] == 'waits':
                self.assertNotIn(name, VENDOR)

    def test_the_platform_map_names_this_file(self):
        self.assertIn('docs/skill-map.tsv', (ROOT / 'docs/pstack-platform.md').read_text())


if __name__ == '__main__':
    unittest.main()
