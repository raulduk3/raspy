"""The generic folders of the machine in the registry of the accounts: the new name, and the older name dev-server
where the machine has only that one."""
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'lib'), str(Path(os.environ.get('RASPY_HOME') or ROOT.parents[1]) / 'plugins/rules/lib')]
from raspy_sessions import registry  # noqa: E402

NO_OL = {k: v for k, v in os.environ.items() if not k.startswith('OL_')}


class GenericFolders(unittest.TestCase):
    def test_the_default_places_have_the_name_of_the_tools_or_the_older_generic_name(self):
        with mock.patch.dict(os.environ, NO_OL, clear=True):
            found = registry.paths()
        for key, rest in (('state', 'var/lib/{}/accounts'), ('store', 'etc/{}/accounts'), ('usage', 'var/lib/{}/usage'),
                          ('chat', 'var/lib/{}/chat')):
            self.assertIn(found[key], (Path('/' + rest.format('raspy')), Path('/' + rest.format('dev-server'))), key)
        self.assertEqual(found['registry'], found['state'] / 'registry.json')

    def test_the_older_generic_folder_is_used_where_the_new_entry_is_absent(self):
        with tempfile.TemporaryDirectory() as tmp:
            new = f'{tmp}/raspy/accounts'
            self.assertEqual(registry._place(new), new)
            # A link that the user cannot follow is sufficient: the test does not open the real folder.
            os.symlink(f'{tmp}/no-such-real-folder', f'{tmp}/dev-server')
            self.assertEqual(registry._place(new), f'{tmp}/dev-server/accounts')
            os.mkdir(f'{tmp}/raspy')
            self.assertEqual(registry._place(new), f'{tmp}/dev-server/accounts')
            os.symlink(f'{tmp}/no-such-real-folder', new)
            self.assertEqual(registry._place(new), new)

    def test_a_setting_of_a_user_wins_and_root_reads_no_setting(self):
        with mock.patch.dict(os.environ, dict(NO_OL, OL_USAGE_DIR='/x/usage'), clear=True):
            self.assertEqual(registry.paths()['usage'], Path('/x/usage'))
            with mock.patch('os.geteuid', return_value=0):
                self.assertNotEqual(registry.paths()['usage'], Path('/x/usage'))


if __name__ == '__main__':
    unittest.main()
