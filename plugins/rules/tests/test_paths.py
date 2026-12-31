"""The folders of the tools on a machine (raspy_rules.paths)."""
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'lib'))
from raspy_rules import paths, tiers  # noqa: E402


class Paths(unittest.TestCase):
    def test_the_folders_of_the_tools_have_the_name_raspy_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            (home / '.config/dev-platform').mkdir(parents=True)
            (home / '.local/state/dev-platform').mkdir(parents=True)
            self.assertEqual(paths.settings(home), home / '.config/raspy')
            self.assertEqual(paths.state(home), home / '.local/state/raspy')
        self.assertEqual(paths.system(), Path('/etc/raspy'))

    def test_the_registry_is_read_from_the_settings_folder_or_its_variable(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {'HOME': tmp}, clear=True):
            (Path(tmp) / '.config/dev-platform').mkdir(parents=True)
            self.assertEqual(tiers.conf_path(), Path(tmp) / '.config/raspy/repos.conf')
            os.environ['DEV_PLATFORM_REPOS'] = '/older.conf'
            self.assertEqual(tiers.conf_path(), Path(tmp) / '.config/raspy/repos.conf')
            os.environ['RASPY_REPOS'] = '/new.conf'
            self.assertEqual(tiers.conf_path(), Path('/new.conf'))

    def test_shell_form_expands_like_a_hook_shell(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual(paths.expand('${RASPY_HOME:-/d}/hooks'), Path('/d/hooks'))
        with mock.patch.dict(os.environ, {'RASPY_HOME': '/r'}, clear=True):
            self.assertEqual(paths.expand('${RASPY_HOME:-/d}/hooks'), Path('/r/hooks'))


if __name__ == '__main__':
    unittest.main()
