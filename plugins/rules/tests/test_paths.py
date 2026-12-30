"""One install for every user: where the platform, its runtimes and secrets are found."""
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
    def test_with_no_variable_and_no_machine_file_there_is_no_machine_layer(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {}, clear=True), \
                mock.patch.object(paths, 'system', return_value=Path(tmp)):
            self.assertIsNone(paths.share())
            self.assertIsNone(paths.install())

    def test_environment_moves_each(self):
        env = {'RASPY_MACHINE_SHARE': '/x', 'RASPY_MACHINE_CHECKOUT': '/y'}
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(paths, 'system', return_value=Path(tmp)):
            with mock.patch.dict(os.environ, env, clear=True):
                self.assertEqual(paths.install(), Path('/x/current'))
            with mock.patch.dict(os.environ, {'RASPY_MACHINE_HOME': '/z'}, clear=True):
                self.assertEqual(paths.install(), Path('/z'))

    def test_the_machine_file_gives_the_places_and_a_variable_wins_over_it(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(paths, 'system', return_value=Path(tmp)):
            (Path(tmp) / 'machine').write_text('# the places of this machine\n'
                                               'RASPY_MACHINE_SHARE=/m\nRASPY_MACHINE_CHECKOUT = /c\nnot a line\n')
            with mock.patch.dict(os.environ, {}, clear=True):
                self.assertEqual(paths.share(), Path('/m'))
                self.assertEqual(paths.install(), Path('/m/current'))
            with mock.patch.dict(os.environ, {'RASPY_MACHINE_SHARE': '/v'}, clear=True):
                self.assertEqual(paths.share(), Path('/v'))

    def test_the_folders_of_the_tools_have_the_name_raspy_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            (home / '.config/dev-platform').mkdir(parents=True)
            (home / '.local/state/dev-platform').mkdir(parents=True)
            self.assertEqual(paths.settings(home), home / '.config/raspy')
            self.assertEqual(paths.state(home), home / '.local/state/raspy')
        self.assertEqual(paths.system(), Path('/etc/raspy'))

    def test_a_tool_variable_has_only_the_prefix_raspy(self):
        with mock.patch.dict(os.environ, {'DEV_PLATFORM_RIGS': '/older', 'DEV_PLATFORM_SHARE': '/x'}, clear=True), \
                mock.patch.object(paths, 'system', return_value=Path('/nonexistent')):
            self.assertIsNone(paths.variable('RIGS'))
            self.assertIsNone(paths.share())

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
            self.assertEqual(paths.expand('${RASPY_MACHINE_HOME:-/d}/hooks'), Path('/d/hooks'))
        with mock.patch.dict(os.environ, {'RASPY_MACHINE_HOME': '/r'}, clear=True):
            self.assertEqual(paths.expand('${RASPY_MACHINE_HOME:-/d}/hooks'), Path('/r/hooks'))


if __name__ == '__main__':
    unittest.main()
