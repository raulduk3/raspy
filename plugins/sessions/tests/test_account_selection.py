"""ai-account select: the owner names an account per provider; the resolver uses it or
refuses, and never substitutes another. ai-account run: a folder whose client settings
override authentication or the provider starts nothing. Fake store only."""
import getpass
import io
import json
import os
from pathlib import Path
import sys
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'lib'), str(Path(os.environ.get('RASPY_HOME') or ROOT.parents[1]) / 'plugins/rules/lib')]
sys.path.insert(0, str(ROOT / 'tests'))
from raspy_sessions import accounts  # noqa: E402
from test_registry import Fake  # noqa: E402


class SelectionTest(Fake):
    def setUp(self):
        super().setUp()
        self.selection = self.tmp / 'selection.json'
        self.sel_env = mock.patch.dict(os.environ, {'RASPY_ACCOUNT_SELECTION': str(self.selection)})
        self.sel_env.start()
        self.addCleanup(self.sel_env.stop)

    def cli(self, *argv):
        with mock.patch('sys.stdout', new=io.StringIO()) as out, mock.patch('sys.stderr', new=io.StringIO()) as err:
            code = accounts.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_selecting_an_unverified_account_is_refused(self):
        code, _, err = self.cli('select', 'anthropic-alpha')
        self.assertEqual(code, 2)
        self.assertIn('not signed in and verified', err)
        self.assertFalse(self.selection.exists())

    def test_a_selected_account_is_used_over_more_quota_elsewhere(self):
        self.signed('anthropic-bravo', 'claude')
        self.signed('anthropic-alpha', 'claude')
        self.used('anthropic-bravo', 10)
        self.used('anthropic-alpha', 80)
        self.assertEqual(self.cli('select', 'anthropic-alpha')[0], 0)
        self.assertEqual(json.loads(self.selection.read_text()), {'anthropic': 'anthropic-alpha'})
        code, out, _ = self.cli('selected')
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)['selected'], 'anthropic-alpha')
        self.assertIn('selected by the owner', json.loads(out)['reason'])

    def test_a_selected_account_that_runs_out_fails_and_is_never_substituted(self):
        self.signed('anthropic-bravo', 'claude')
        self.signed('anthropic-alpha', 'claude')
        self.cli('select', 'anthropic-alpha')
        self.used('anthropic-alpha', 100)
        code, _, err = self.cli('resolve', '--client', 'claude')
        self.assertEqual(code, 2)
        self.assertIn('never substituted', err)

    def test_an_account_named_for_one_launch_wins_over_the_selection(self):
        self.signed('anthropic-bravo', 'claude')
        self.signed('anthropic-alpha', 'claude')
        self.cli('select', 'anthropic-alpha')
        code, out, _ = self.cli('resolve', '--client', 'claude', '--account', 'anthropic-bravo')
        self.assertEqual((code, out.strip()), (0, 'anthropic-bravo'))

    def test_selection_is_per_provider_and_clears(self):
        self.signed('anthropic-alpha', 'claude')
        self.signed('openai-bravo', 'codex')
        self.cli('select', 'anthropic-alpha')
        self.cli('select', 'openai-bravo')
        self.assertEqual(json.loads(self.selection.read_text()),
                         {'anthropic': 'anthropic-alpha', 'openai': 'openai-bravo'})
        self.cli('select', '--clear', '--provider', 'openai')
        self.assertEqual(json.loads(self.selection.read_text()), {'anthropic': 'anthropic-alpha'})
        self.cli('select', '--clear')
        self.assertEqual(json.loads(self.selection.read_text()), {})

    def test_an_unreadable_selection_refuses_instead_of_launching_unnamed(self):
        self.signed('anthropic-bravo', 'claude')
        self.selection.write_text('not json')
        code, _, _ = self.cli('resolve', '--client', 'claude')
        self.assertEqual(code, 2)


class SessionAccountTest(SelectionTest):
    """The account of the Claude session that starts a launch (CLAUDE_CODE_USER_EMAIL): owner,
    2026-12-20, work that a desktop session starts uses the account of that session."""
    def session(self, email):
        patch = mock.patch.dict(os.environ, {'CLAUDE_CODE_USER_EMAIL': email})
        patch.start()
        self.addCleanup(patch.stop)

    def test_a_launch_follows_the_account_of_the_session_that_starts_it(self):
        self.signed('anthropic-bravo', 'claude', identity='bravo@example.invalid')
        self.signed('anthropic-alpha', 'claude', identity='alpha@example.invalid')
        self.used('anthropic-alpha', 90)
        self.session('Alpha@Example.invalid')
        code, out, _ = self.cli('selected')
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out), {'selected': 'anthropic-alpha',
                                           'reason': 'the account of the Claude session that starts it'})
        self.assertEqual(self.cli('session')[1].strip(), 'anthropic-alpha')

    def test_the_session_account_wins_over_the_selection_and_a_named_account_wins_over_both(self):
        self.signed('anthropic-bravo', 'claude', identity='bravo@example.invalid')
        self.signed('anthropic-alpha', 'claude', identity='alpha@example.invalid')
        self.cli('select', 'anthropic-bravo')
        self.session('alpha@example.invalid')
        self.assertEqual(self.cli('resolve', '--client', 'claude')[1].strip(), 'anthropic-alpha')
        self.assertEqual(self.cli('resolve', '--client', 'claude', '--account', 'anthropic-bravo')[1].strip(),
                         'anthropic-bravo')

    def test_the_expected_identity_of_the_registry_also_names_the_account(self):
        data = json.loads((self.tmp / 'state/registry.json').read_text())
        next(e for e in data['accounts'] if e['id'] == 'anthropic-acme')['expected_identity'] = 'acme@example.invalid'
        (self.tmp / 'state/registry.json').write_text(json.dumps(data))
        self.session('acme@example.invalid')
        self.assertEqual(accounts.session_account('anthropic'), 'anthropic-acme')

    def test_a_session_account_that_cannot_serve_fails_and_is_never_substituted(self):
        self.signed('anthropic-bravo', 'claude', identity='bravo@example.invalid')
        self.signed('anthropic-alpha', 'claude', identity='alpha@example.invalid')
        self.used('anthropic-alpha', 100)
        self.session('alpha@example.invalid')
        code, _, err = self.cli('resolve', '--client', 'claude')
        self.assertEqual(code, 2)
        self.assertIn('never substituted', err)

    def test_an_unknown_email_an_unverified_sign_in_or_another_provider_follows_nothing(self):
        self.signed('anthropic-bravo', 'claude', identity='bravo@example.invalid')
        self.signed('anthropic-alpha', 'claude', identity='alpha@example.invalid', verified=False)
        self.session('alpha@example.invalid')
        self.assertIsNone(accounts.session_account('anthropic'))
        self.assertIsNone(accounts.session_account('openai'))
        self.session('nobody@example.invalid')
        code, out, _ = self.cli('selected')
        self.assertEqual((code, json.loads(out)['selected']), (0, 'anthropic-bravo'))
        self.assertEqual(self.cli('session'), (0, '', ''))


class ConfigurationCheckTest(Fake):
    """accounts.configuration_check, through ai-account run: the launcher is a stand-in."""
    def start(self, folder, **extra):
        clean = {k: v for k, v in os.environ.items() if not accounts.conflicts({k: v}) and k != accounts.LAUNCH_USER}
        with mock.patch.dict(os.environ, dict(clean, **extra), clear=True), \
                mock.patch.object(accounts, 'default_model', return_value='model-x'), \
                mock.patch.object(accounts.shutil, 'which', return_value='/somewhere/agent'), \
                mock.patch.object(accounts.os, 'execvpe') as started, \
                mock.patch('sys.stderr', new=io.StringIO()) as err:
            code = accounts.main(['run', '--client', 'claude', '--cwd', str(folder), '--', 'hello'])
        return code, err.getvalue(), started

    def test_a_folder_with_plain_settings_starts_through_the_launcher_with_names_only(self):
        project = self.tmp / 'project'
        (project / '.claude').mkdir(parents=True)
        (project / '.claude/settings.json').write_text('{"permissions": {"allow": []}}')
        code, err, started = self.start(project)
        self.assertEqual((code, err), (0, ''))
        program, argv, env = started.call_args[0]
        self.assertEqual((program, argv), ('agent', ['agent', getpass.getuser(), str(project.resolve()), '--', 'hello']))
        self.assertEqual((env['OL_MODEL'], env['RASPY_SESSION_PROVIDER']), ('model-x', 'anthropic'))
        self.assertNotIn('DEV_SESSION_PROVIDER', env)
        self.assertNotIn('OL_ACCOUNT', env)                      # none named: the launcher resolves

    def test_a_run_from_a_claude_session_names_the_account_of_that_session_to_the_launcher(self):
        project = self.tmp / 'project'
        project.mkdir()
        self.signed('anthropic-alpha', 'claude', identity='alpha@example.invalid')
        code, err, started = self.start(project, CLAUDE_CODE_USER_EMAIL='alpha@example.invalid')
        self.assertEqual((code, err), (0, ''))
        env = started.call_args[0][2]
        self.assertEqual((env['OL_ACCOUNT'], env['RASPY_SESSION_ACCOUNT']), ('anthropic-alpha', 'anthropic-alpha'))

    def test_the_default_anthropic_address_of_a_desktop_session_is_no_override(self):
        project = self.tmp / 'project'
        project.mkdir()
        for value in ('https://api.anthropic.com', 'https://api.anthropic.com/'):
            code, err, started = self.start(project, ANTHROPIC_BASE_URL=value)
            self.assertEqual((code, err), (0, ''))
            self.assertNotIn('ANTHROPIC_BASE_URL', started.call_args[0][2])   # the child gets no copy of it
        for value in ('https://proxy.example.invalid', 'https://api.anthropic.com.example.invalid'):
            code, err, started = self.start(project, ANTHROPIC_BASE_URL=value)
            self.assertEqual(code, 2)
            self.assertIn('ANTHROPIC_BASE_URL', err)
            self.assertNotIn(value, err)
            started.assert_not_called()

    def test_the_launch_user_is_a_setting_with_the_user_of_the_command_as_default(self):
        project = self.tmp / 'project'
        project.mkdir()
        code, err, started = self.start(project, RASPY_LAUNCH_USER='builder')
        self.assertEqual((code, err), (0, ''))
        self.assertEqual(started.call_args[0][1][:2], ['agent', 'builder'])
        self.assertEqual(accounts.launch_user({}), getpass.getuser())

    def test_settings_that_override_the_provider_refuse_the_run_and_name_only_the_file(self):
        project = self.tmp / 'project'
        (project / '.claude').mkdir(parents=True)
        (project / 'deep/er').mkdir(parents=True)
        settings = project / '.claude/settings.json'
        settings.write_text('{"env": {"ANTHROPIC_BASE_URL": "https://proxy.invalid"}}')
        for folder in (project, project / 'deep/er'):            # the check reads each folder above too
            code, err, started = self.start(folder)
            self.assertEqual(code, 2)
            self.assertIn(f'{settings} overrides authentication or the provider', err)
            self.assertNotIn('proxy.invalid', err)               # the file is named, never its values
            started.assert_not_called()
        settings.unlink()
        (project / '.codex').mkdir()
        (project / '.codex/config.toml').write_text('model_provider = "other"\n')
        code, err, started = self.start(project)
        self.assertEqual(code, 2)
        self.assertIn('.codex/config.toml overrides authentication or the provider', err)
        started.assert_not_called()


if __name__ == '__main__':
    unittest.main()
