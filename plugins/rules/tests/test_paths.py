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
    def test_defaults_are_shared_not_in_a_home(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual(paths.share(), Path('/opt/dev-platform'))
            self.assertEqual(paths.install(), Path('/opt/dev-platform/current'))
            self.assertEqual(paths.pi_runtimes(), Path('/opt/dev-platform/pi-runtime'))

    def test_environment_moves_each(self):
        env = {'RASPY_MACHINE_SHARE': '/x', 'RASPY_MACHINE_CHECKOUT': '/y'}
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(paths.install(), Path('/x/current'))
            self.assertEqual(paths.checkout(), Path('/y'))
        with mock.patch.dict(os.environ, {'RASPY_MACHINE_HOME': '/z'}, clear=True):
            self.assertEqual(paths.install(), Path('/z'))

    def test_the_server_host_is_a_setting_with_dev_server_as_default(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual(paths.server_host(), 'server')
        with mock.patch.dict(os.environ, {'RASPY_SERVER_HOST': 'build-host'}, clear=True):
            self.assertEqual(paths.server_host(), 'build-host')

    def test_a_tool_variable_with_the_older_name_is_read_when_the_new_one_is_not_set(self):
        with mock.patch.dict(os.environ, {'DEV_PLATFORM_RIGS': '/older'}, clear=True):
            self.assertEqual(paths.rigs(), Path('/older'))
            self.assertEqual(paths.variable('RIGS'), '/older')
            self.assertIsNone(paths.variable('SEAT_BIN'))
        with mock.patch.dict(os.environ, {'DEV_PLATFORM_RIGS': '/older', 'RASPY_RIGS': '/new'}, clear=True):
            self.assertEqual(paths.rigs(), Path('/new'))

    def test_a_folder_of_the_tools_with_the_older_name_stays_until_the_machine_has_the_new_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            self.assertEqual(paths.settings(home), home / '.config/raspy')
            self.assertEqual(paths.state(home), home / '.local/state/raspy')
            (home / '.config/dev-platform').mkdir(parents=True)
            (home / '.local/state/dev-platform').mkdir(parents=True)
            self.assertEqual(paths.settings(home), home / '.config/dev-platform')
            self.assertEqual(paths.state(home), home / '.local/state/dev-platform')
            (home / '.config/raspy').mkdir()
            (home / '.local/state/raspy').mkdir()
            self.assertEqual(paths.settings(home), home / '.config/raspy')
            self.assertEqual(paths.state(home), home / '.local/state/raspy')

    def test_the_registry_is_read_from_the_older_folder_or_the_older_variable(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {'HOME': tmp}, clear=True):
            self.assertEqual(tiers.conf_path(), Path(tmp) / '.config/raspy/repos.conf')
            (Path(tmp) / '.config/dev-platform').mkdir(parents=True)
            self.assertEqual(tiers.conf_path(), Path(tmp) / '.config/dev-platform/repos.conf')
            os.environ['DEV_PLATFORM_REPOS'] = '/older.conf'
            self.assertEqual(tiers.conf_path(), Path('/older.conf'))
            os.environ['RASPY_REPOS'] = '/new.conf'
            self.assertEqual(tiers.conf_path(), Path('/new.conf'))

    def test_the_older_names_of_the_machine_variables_and_of_the_server_host_are_read(self):
        older = {'DEV_PLATFORM_SHARE': '/x', 'DEV_PLATFORM_CHECKOUT': '/y', 'DEV_PLATFORM_SERVER_HOST': 'older-host'}
        with mock.patch.dict(os.environ, older, clear=True):
            self.assertEqual(paths.install(), Path('/x/current'))
            self.assertEqual(paths.checkout(), Path('/y'))
            self.assertEqual(paths.server_host(), 'older-host')
        with mock.patch.dict(os.environ, {'DEV_PLATFORM_HOME': '/z'}, clear=True):
            self.assertEqual(paths.install(), Path('/z'))
            self.assertEqual(paths.expand(paths.SHELL_HOME + '/hooks'), Path('/z/hooks'))
        with mock.patch.dict(os.environ, {'DEV_PLATFORM_HOME': '/z', 'RASPY_MACHINE_HOME': '/new'}, clear=True):
            self.assertEqual(paths.install(), Path('/new'))
            self.assertEqual(paths.expand(paths.SHELL_HOME + '/hooks'), Path('/new/hooks'))

    def test_a_secret_with_the_older_name_is_read_for_the_new_name_and_the_reverse(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / 'dev-platform-jev').write_text('older-key\n')
            with mock.patch.dict(os.environ, {'CREDENTIALS_DIRECTORY': tmp, secret.OFF: '1'}, clear=True):
                self.assertEqual(secret.read('raspy-jev'), 'older-key')
                (Path(tmp) / 'raspy-jev').write_text('new-key\n')
                self.assertEqual(secret.read('raspy-jev'), 'new-key')
                self.assertEqual(secret.read('dev-platform-jev'), 'older-key')
                (Path(tmp) / 'dev-platform-jev').unlink()
                self.assertEqual(secret.read('dev-platform-jev'), 'new-key')
                self.assertIsNone(secret.read('harvest-api'))

    def test_shell_form_expands_like_a_hook_shell(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual(paths.expand(paths.SHELL_HOME + '/hooks'), Path('/opt/dev-platform/current/hooks'))
        with mock.patch.dict(os.environ, {'RASPY_MACHINE_HOME': '/r'}, clear=True):
            self.assertEqual(paths.expand(paths.SHELL_HOME + '/hooks'), Path('/r/hooks'))

    def test_node_platform_names_a_real_distribution(self):
        self.assertRegex(paths.node_platform(), r'^(linux|darwin)-(arm64|x64)$')

    def test_a_generic_folder_of_the_machine_has_the_older_name_where_only_that_one_is_there(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            new, old = f'{tmp}/raspy', f'{tmp}/dev-server'
            # Neither is there: the new name.
            self.assertEqual(paths.generic(f'{new}/usage'), Path(f'{new}/usage'))
            # Only the older generic folder is there, as a link that the user cannot follow: the older name.
            os.symlink(f'{tmp}/no-such-real-folder', old)
            self.assertEqual(paths.generic(f'{new}/usage'), Path(f'{old}/usage'))
            # The folder below the new name is there (a link is sufficient): the new name.
            os.mkdir(new)
            self.assertEqual(paths.generic(f'{new}/usage'), Path(f'{old}/usage'))
            os.symlink(f'{tmp}/no-such-real-folder', f'{new}/usage')
            self.assertEqual(paths.generic(f'{new}/usage'), Path(f'{new}/usage'))
            # A place that is not below a generic folder does not change.
            self.assertEqual(paths.generic(f'{tmp}/other/usage'), Path(f'{tmp}/other/usage'))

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
