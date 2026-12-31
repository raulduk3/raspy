"""The generic folders of the machine in the registry of the accounts have the name of the tools."""
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'lib'), str(Path(os.environ.get('RASPY_HOME') or ROOT.parents[1]) / 'plugins/rules/lib')]
from raspy_sessions import registry  # noqa: E402

NO_OL = {k: v for k, v in os.environ.items() if not k.startswith(('OL_', 'RASPY_ACCOUNTS_', 'RASPY_USAGE_'))}


class GenericFolders(unittest.TestCase):
    def test_the_default_places_have_the_name_of_the_tools(self):
        with mock.patch.dict(os.environ, NO_OL, clear=True):
            found = registry.paths()
        for key, rest in (('state', 'var/lib/{}/accounts'), ('store', 'etc/{}/accounts'), ('usage', 'var/lib/{}/usage')):
            self.assertEqual(found[key], Path('/' + rest.format('raspy')), key)
        self.assertEqual(found['registry'], found['state'] / 'registry.json')

    def test_the_registry_has_no_place_for_a_chat_file(self):
        with mock.patch.dict(os.environ, dict(NO_OL, OL_CHAT='/x/chat'), clear=True):
            self.assertEqual(sorted(registry.paths()), ['registry', 'state', 'store', 'usage'])

    def test_a_setting_of_a_user_wins_and_root_reads_no_setting(self):
        with mock.patch.dict(os.environ, dict(NO_OL, OL_USAGE_DIR='/x/usage'), clear=True):
            self.assertEqual(registry.paths()['usage'], Path('/x/usage'))
            with mock.patch('os.geteuid', return_value=0):
                self.assertNotEqual(registry.paths()['usage'], Path('/x/usage'))


if __name__ == '__main__':
    unittest.main()
