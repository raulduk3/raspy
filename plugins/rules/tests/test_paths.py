"""One install for every user: where the platform, its runtimes and secrets are found."""
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'lib'))
from raspy_rules import paths, secret, tiers  # noqa: E402


class Paths(unittest.TestCase):
    def test_with_no_variable_and_no_machine_file_there_is_no_machine_layer(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {}, clear=True), \
                mock.patch.object(paths, 'system', return_value=Path(tmp)):
            self.assertIsNone(paths.share())
            self.assertIsNone(paths.install())
            self.assertIsNone(paths.checkout())
            self.assertIsNone(paths.pi_runtimes())
            self.assertIsNone(paths.openrig_runtime())

    def test_environment_moves_each(self):
        env = {'RASPY_MACHINE_SHARE': '/x', 'RASPY_MACHINE_CHECKOUT': '/y'}
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(paths, 'system', return_value=Path(tmp)):
            with mock.patch.dict(os.environ, env, clear=True):
                self.assertEqual(paths.install(), Path('/x/current'))
                self.assertEqual(paths.pi_runtimes(), Path('/x/pi-runtime'))
                self.assertEqual(paths.checkout(), Path('/y'))
            with mock.patch.dict(os.environ, {'RASPY_MACHINE_HOME': '/z'}, clear=True):
                self.assertEqual(paths.install(), Path('/z'))

    def test_the_machine_file_gives_the_places_and_a_variable_wins_over_it(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(paths, 'system', return_value=Path(tmp)):
            (Path(tmp) / 'machine').write_text('# the places of this machine\n'
                                               'RASPY_MACHINE_SHARE=/m\nRASPY_MACHINE_CHECKOUT = /c\nnot a line\n')
            with mock.patch.dict(os.environ, {}, clear=True):
                self.assertEqual(paths.share(), Path('/m'))
                self.assertEqual(paths.install(), Path('/m/current'))
                self.assertEqual(paths.checkout(), Path('/c'))
            with mock.patch.dict(os.environ, {'RASPY_MACHINE_SHARE': '/v'}, clear=True):
                self.assertEqual(paths.share(), Path('/v'))
                self.assertEqual(paths.checkout(), Path('/c'))

    def test_the_server_host_is_a_setting_with_server_as_default(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual(paths.server_host(), 'server')
        with mock.patch.dict(os.environ, {'RASPY_SERVER_HOST': 'build-host'}, clear=True):
            self.assertEqual(paths.server_host(), 'build-host')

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
            self.assertEqual(paths.rigs(), Path.home() / 'dev/rigs')
            self.assertIsNone(paths.share())
        with mock.patch.dict(os.environ, {'RASPY_RIGS': '/new'}, clear=True):
            self.assertEqual(paths.rigs(), Path('/new'))

    def test_the_registry_is_read_from_the_settings_folder_or_its_variable(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {'HOME': tmp}, clear=True):
            (Path(tmp) / '.config/dev-platform').mkdir(parents=True)
            self.assertEqual(tiers.conf_path(), Path(tmp) / '.config/raspy/repos.conf')
            os.environ['DEV_PLATFORM_REPOS'] = '/older.conf'
            self.assertEqual(tiers.conf_path(), Path(tmp) / '.config/raspy/repos.conf')
            os.environ['RASPY_REPOS'] = '/new.conf'
            self.assertEqual(tiers.conf_path(), Path('/new.conf'))

    def test_a_secret_is_read_only_by_its_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / 'dev-platform-jev').write_text('older-key\n')
            with mock.patch.dict(os.environ, {'CREDENTIALS_DIRECTORY': tmp, secret.OFF: '1'}, clear=True):
                self.assertIsNone(secret.read('raspy-jev'))
                (Path(tmp) / 'raspy-jev').write_text('new-key\n')
                self.assertEqual(secret.read('raspy-jev'), 'new-key')
                self.assertIsNone(secret.read('harvest-api'))

    def test_shell_form_expands_like_a_hook_shell(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual(paths.expand('${RASPY_MACHINE_HOME:-/d}/hooks'), Path('/d/hooks'))
        with mock.patch.dict(os.environ, {'RASPY_MACHINE_HOME': '/r'}, clear=True):
            self.assertEqual(paths.expand('${RASPY_MACHINE_HOME:-/d}/hooks'), Path('/r/hooks'))

    def test_node_platform_names_a_real_distribution(self):
        self.assertRegex(paths.node_platform(), r'^(linux|darwin)-(arm64|x64)$')

    def test_the_daemon_path_puts_the_seat_programs_first_only_when_they_exist(self):

        with tempfile.TemporaryDirectory() as d:
            with mock.patch.dict(os.environ, {'RASPY_SEAT_BIN': d, 'PATH': '/usr/bin'}, clear=True):
                self.assertEqual(paths.daemon_path('/node/bin'), f'{d}:/node/bin:/usr/bin')
        with mock.patch.dict(os.environ, {'RASPY_SEAT_BIN': '/nonexistent', 'PATH': '/usr/bin'}, clear=True):
            self.assertEqual(paths.daemon_path('/node/bin'), '/node/bin:/usr/bin')


class Secret(unittest.TestCase):
    def test_reads_only_the_handed_in_credential(self):
        # The test sets the switch itself: a run without bin/check or the tests package (unittest
        # discover -s tests) otherwise asks root's helper on the owner's machine for the real key.
        # A started command is a failure, so the switch is proved to hold, and no key is read.
        with tempfile.TemporaryDirectory() as folder, mock.patch('subprocess.run') as run:
            (Path(folder) / 'raspy-jev').write_text('synthetic\n')
            with mock.patch.dict(os.environ, {'CREDENTIALS_DIRECTORY': folder, secret.OFF: '1'}):
                self.assertEqual(secret.read('raspy-jev'), 'synthetic')
                # never assertIsNone on a secret: a failure would print the key
                self.assertTrue(secret.read('harvest-api') is None, 'a key outside the handed-in folder was read')
                with self.assertRaises(ValueError):
                    secret.read('../etc/shadow')
            self.assertFalse(run.called, "root's helper was asked for a key")
        with mock.patch.dict(os.environ, {secret.OFF: '1'}, clear=True):
            self.assertFalse(secret.available('raspy-jev'))


if __name__ == '__main__':
    unittest.main()
