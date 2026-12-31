"""The account commands need a machine layer. Where an item of it is absent, a command ends with one clear
line that names the items, and with no traceback. Fake store only; no client and no launcher starts."""
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'lib'), str(Path(os.environ.get('RASPY_HOME') or ROOT.parents[1]) / 'plugins/rules/lib')]
sys.path.insert(0, str(ROOT / 'tests'))
from raspy_sessions import accounts, registry, usage  # noqa: E402
from test_registry import Fake  # noqa: E402


def one_clear_line(test, text):
    test.assertNotIn('Traceback', text)
    test.assertEqual(len(text.strip().splitlines()), 1, text)
    for words in ('machine layer', 'account registry', 'sign-in record', 'usage reading', '`agent`'):
        test.assertIn(words, text)


class WithoutThePluginRules(unittest.TestCase):
    """A copy of this plugin with no plugin rules beside it, and no registry."""
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        shutil.copytree(ROOT, self.tmp / 'tree/plugins/sessions', ignore=shutil.ignore_patterns('__pycache__', 'tests'))
        (self.tmp / 'state').mkdir()
        self.env = {'PATH': os.environ['PATH'], 'HOME': str(self.tmp), 'PYTHONDONTWRITEBYTECODE': '1',
                    'RASPY_ACCOUNTS_STATE': str(self.tmp / 'state'), 'RASPY_USAGE_DIR': str(self.tmp / 'usage')}

    def command(self, name, *argv, **env):
        return subprocess.run([sys.executable, str(self.tmp / 'tree/plugins/sessions/bin' / name), *argv],
                              capture_output=True, text=True, env=dict(self.env, **env), timeout=20)

    def test_each_account_command_ends_with_one_clear_line(self):
        for name, argv in (('ai-account', ('list',)), ('ai-account', ('status',)), ('ai-account', ('options',)),
                           ('ai-account', ('resolve', '--client', 'claude')), ('ai-account', ('select', 'x')),
                           ('ai-account', ('session',)), ('ai-usage', ())):
            done = self.command(name, *argv)
            if (name, argv) == ('ai-account', ('session',)):    # no email of a session: nothing to find, no error
                self.assertEqual((done.returncode, done.stdout, done.stderr), (0, '', ''))
                continue
            self.assertEqual((done.returncode, done.stdout), (2, ''), (name, argv, done.stderr))
            one_clear_line(self, done.stderr)
            self.assertIn('plugin rules', done.stderr)

    def test_the_commands_work_without_the_plugin_rules_where_a_registry_is(self):
        done = self.command('ai-account', 'list', RASPY_ACCOUNTS_TEMPLATE=str(ROOT / 'tests/support/accounts.json'))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn('anthropic-bravo', done.stdout)
        done = self.command('ai-account', 'select', '--clear', RASPY_ACCOUNTS_TEMPLATE=str(ROOT / 'tests/support/accounts.json'))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertTrue((self.tmp / '.config/raspy/account-selection.json').is_file())

    def test_the_title_command_needs_nothing(self):
        done = self.command('ai-title', 'format', 'fix(ui): Align photo captions', '--client', 'claude-cli', '--project', 'p',
                            RASPY_TITLE_FIELDS='short')
        self.assertEqual((done.returncode, done.stdout.strip()), (0, '[p] fix(ui): Align photo captions'))


class NoRegistry(unittest.TestCase):
    def test_no_registry_and_no_template_is_one_clear_line(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        with mock.patch.dict(os.environ, {'RASPY_ACCOUNTS_STATE': str(tmp)}), mock.patch.object(registry, 'TEMPLATE', None):
            for main, argv in ((accounts.main, ['list']), (accounts.main, ['resolve', '--client', 'codex']), (usage.main, [])):
                with mock.patch('sys.stdout', new=io.StringIO()) as out, mock.patch('sys.stderr', new=io.StringIO()) as err:
                    code = main(argv)
                self.assertEqual((code, out.getvalue()), (2, ''))
                one_clear_line(self, err.getvalue())
                self.assertIn(str(tmp / 'registry.json'), err.getvalue())


class NoSignInRecord(Fake):
    def cli(self, main, *argv):
        with mock.patch('sys.stdout', new=io.StringIO()) as out, mock.patch('sys.stderr', new=io.StringIO()) as err:
            code = main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_resolve_says_that_a_machine_layer_writes_the_records(self):
        code, _, err = self.cli(accounts.main, 'resolve', '--client', 'claude')
        self.assertEqual(code, 2)
        self.assertIn('no anthropic account left for claude', err)       # the reason stays first
        self.assertIn('no sign-in record', err)
        self.assertIn('machine layer', err)
        self.assertEqual(len(err.strip().splitlines()), 1)
        code, _, err = self.cli(accounts.main, 'resolve', '--client', 'claude', '--account', 'anthropic-alpha')
        self.assertIn('anthropic-alpha is not signed in', err)
        self.assertIn('no sign-in record', err)

    def test_one_record_is_enough_for_the_usual_message(self):
        self.signed('anthropic-bravo', 'claude', verified=False)
        code, _, err = self.cli(accounts.main, 'resolve', '--client', 'claude')
        self.assertEqual(code, 2)
        self.assertNotIn('no sign-in record', err)

    def test_the_usage_view_says_why_each_account_is_unknown(self):
        code, out, _ = self.cli(usage.main)
        self.assertEqual(code, 0)
        self.assertIn('No sign-in record and no usage reading', out)
        self.assertIn('machine layer', out)
        self.signed('anthropic-bravo', 'claude')
        self.assertNotIn('No sign-in record and no usage reading', self.cli(usage.main)[1])

    def test_the_messages_name_the_machine_command_as_an_example_only(self):
        self.assertIn('for example: ol-login ACCOUNT', registry.table(registry.status(self.data)))
        code, _, err = self.cli(accounts.main, 'select', 'anthropic-alpha')
        self.assertIn('for example `ol-login anthropic-alpha`', err)
        code, _, err = self.cli(accounts.main, 'run', '--client', 'pi', '--model', 'm')
        self.assertIn('for example `ai-role`', err)


class NoLauncher(Fake):
    def start(self, which):
        clean = {k: v for k, v in os.environ.items() if not accounts.conflicts({k: v})}
        with mock.patch.dict(os.environ, clean, clear=True), \
                mock.patch.object(accounts.shutil, 'which', return_value=which), \
                mock.patch.object(accounts.os, 'execvpe') as started, \
                mock.patch('sys.stderr', new=io.StringIO()) as err:
            code = accounts.main(['run', '--client', 'claude', '--model', 'model-x', '--cwd', str(self.tmp), '--', 'hello'])
        return code, err.getvalue(), started

    def test_run_without_the_launcher_is_one_clear_line(self):
        code, err, started = self.start(None)
        self.assertEqual(code, 2)
        started.assert_not_called()
        one_clear_line(self, err)
        self.assertIn('no command `agent`', err)

    def test_run_gives_the_launcher_both_names_of_each_variable(self):
        code, err, started = self.start('/somewhere/agent')
        self.assertEqual((code, err), (0, ''))
        env = started.call_args[0][2]
        self.assertEqual((env['OL_MODEL'], env['RASPY_LAUNCH_MODEL']), ('model-x', 'model-x'))


class GeneralNames(unittest.TestCase):
    def test_the_general_name_of_a_folder_wins_and_the_older_name_stays(self):
        clean = {k: v for k, v in os.environ.items() if not k.startswith(('OL_', 'RASPY_ACCOUNTS_', 'RASPY_USAGE_'))}
        with mock.patch.dict(os.environ, dict(clean, OL_ACCOUNTS_STATE='/x/old', OL_USAGE_DIR='/x/old-usage',
                                              OL_ACCOUNTS_STORE='/x/old-store'), clear=True):
            found = registry.paths()
            self.assertEqual((found['state'], found['usage'], found['store'], found['registry']),
                             (Path('/x/old'), Path('/x/old-usage'), Path('/x/old-store'), Path('/x/old/registry.json')))
        with mock.patch.dict(os.environ, dict(clean, OL_ACCOUNTS_STATE='/x/old', RASPY_ACCOUNTS_STATE='/x/new',
                                              RASPY_USAGE_DIR='/x/usage', RASPY_ACCOUNTS_STORE='/x/store',
                                              RASPY_ACCOUNTS_REGISTRY='/x/r.json'), clear=True):
            found = registry.paths()
            self.assertEqual((found['state'], found['usage'], found['store'], found['registry']),
                             (Path('/x/new'), Path('/x/usage'), Path('/x/store'), Path('/x/r.json')))
            with mock.patch('os.geteuid', return_value=0):
                self.assertEqual(registry.paths()['state'], Path('/var/lib/raspy/accounts'))


if __name__ == '__main__':
    unittest.main()
