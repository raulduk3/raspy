"""A home on a machine that is not the server (SRS-SK-10, SRS-SK-51): `ai-guardrails install --release none` equips it
from the install of raspy alone, with the values of the owner from a folder that --values names. Where no managed
settings hold the hooks of the plugin rules, the hooks go into the settings of the user with RASPY_HOOKS=settings."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'lib'))
from raspy_rules import guardrails  # noqa: E402

COMMAND = ROOT / 'bin/ai-guardrails'


class SecondMachine(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.home = self.tmp / 'home'
        self.home.mkdir()
        self.values = self.tmp / 'values'
        self.values.mkdir()
        (self.values / 'machine.md').write_text('# Names of this machine\n\nThe owner is Sam.\n')
        (self.values / 'owner-words.md').write_text('# Words\n\n| ship | DECIDED | Deploy to staging. |\n')
        self.managed = self.tmp / 'managed'
        self.managed.mkdir()
        patch = mock.patch.dict(os.environ, {'RASPY_MANAGED_SETTINGS': str(self.managed), 'HOME': str(self.home)})
        patch.start()
        self.addCleanup(patch.stop)

    def settings(self):
        return json.loads((self.home / '.claude/settings.json').read_text())

    def test_a_home_with_no_release_gets_the_skills_of_the_plugins_and_the_values(self):
        notes = [n for n in guardrails.install(self.home, None, values=self.values) if 'guard entry' not in n]
        self.assertEqual(notes, [])
        plugin_skills = sorted(p.parent.name for p in guardrails.raspy_home().glob('plugins/*/skills/*/SKILL.md'))
        for rel in guardrails.SKILL_DIRS:
            self.assertEqual(sorted(p.name for p in (self.home / rel).iterdir()), plugin_skills, rel)
        self.assertFalse((self.home / '.claude/agents').exists())
        claude = (self.home / '.claude/CLAUDE.md').read_text()
        self.assertIn(f'@{guardrails.raspy_home()}/plugins/rules/skills/develop/SKILL.md', claude)
        self.assertIn(f'@{self.values}/machine.md', claude)
        self.assertIn(f'@{self.values}/owner-words.md', claude)
        codex = (self.home / '.codex/AGENTS.md').read_text()
        self.assertIn('The owner is Sam.', codex)
        self.assertIn('| ship | DECIDED |', codex)
        self.assertEqual(guardrails.status(self.home, None, values=self.values), [])

    def test_with_no_values_the_entry_keeps_its_general_terms(self):
        guardrails.install(self.home, None)
        claude = (self.home / '.claude/CLAUDE.md').read_text()
        self.assertIn('/plugins/rules/skills/develop/SKILL.md', claude)
        self.assertNotIn('machine.md', claude)
        self.assertNotIn('owner-words.md', claude)
        self.assertEqual(guardrails.status(self.home, None), [])

    def test_the_hooks_go_into_the_settings_of_the_user_with_the_variable(self):
        path = self.home / '.claude/settings.json'
        path.parent.mkdir(parents=True)
        old = {'hooks': {'PreToolUse': [{'matcher': 'Bash', 'hooks': [{'type': 'command', 'command': '/old/plugins/rules/hooks/pre-tool-use-guard.sh'}]},
                                        {'matcher': 'Bash', 'hooks': [{'type': 'command', 'command': 'mine.sh'}]}]},
               'model': 'opus', 'env': {'MINE': '1'}}
        path.write_text(json.dumps(old))
        guardrails.install(self.home, None)
        data = self.settings()
        self.assertEqual((data['model'], data['env']), ('opus', {'MINE': '1', 'RASPY_HOOKS': 'settings'}))
        commands = [h['command'] for g in data['hooks']['PreToolUse'] for h in g['hooks']]
        self.assertIn('mine.sh', commands)
        self.assertNotIn('/old/plugins/rules/hooks/pre-tool-use-guard.sh', commands)
        self.assertIn(f'{guardrails.raspy_home()}/plugins/rules/hooks/pre-tool-use-guard.sh', commands)
        self.assertNotIn('RASPY_HOME', path.read_text())
        self.assertEqual(set(data['hooks']), {'SessionStart', 'PreToolUse', 'PostToolUse', 'Stop', 'UserPromptSubmit',
                                              'Notification', 'StopFailure'})
        before = path.read_text()
        guardrails.install(self.home, None)
        self.assertEqual(path.read_text(), before)          # a second install changes nothing
        self.assertEqual(guardrails.status(self.home, None), [])
        data['hooks'].pop('Stop')
        path.write_text(json.dumps(data))
        self.assertIn('the hooks of the plugin rules are missing or old', ' '.join(guardrails.status(self.home, None)))

    def test_where_managed_settings_hold_the_hooks_the_settings_of_the_user_stay(self):
        (self.managed / 'managed-settings.d').mkdir()
        (self.managed / 'managed-settings.d/50-dev-platform.json').write_text(json.dumps(
            {'hooks': {'PreToolUse': [{'hooks': [{'type': 'command', 'command': '/opt/raspy/current/plugins/rules/hooks/pre-tool-use-guard.sh'}]}]}}))
        guardrails.install(self.home, None)
        self.assertFalse((self.home / '.claude/settings.json').exists())
        self.assertNotIn('hooks of the plugin rules', ' '.join(guardrails.status(self.home, None)))

    def test_settings_that_are_not_json_stay_and_give_a_note(self):
        path = self.home / '.claude/settings.json'
        path.parent.mkdir(parents=True)
        path.write_text('{not json')
        notes = guardrails.install(self.home, None)
        self.assertIn(f'{path}: not valid JSON; left alone (the hooks of the plugin rules are not in it)', notes)
        self.assertEqual(path.read_text(), '{not json')

    def test_the_command_takes_none_and_refuses_a_role_with_no_release(self):
        env = {**os.environ, 'HOME': str(self.home)}
        base = [sys.executable, str(COMMAND)]
        done = subprocess.run(base + ['install', '--home', str(self.home), '--release', 'none', '--values', str(self.values)],
                              env=env, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertTrue((self.home / '.agents/skills/raspy').is_symlink())
        done = subprocess.run(base + ['status', '--home', str(self.home), '--release', 'none', '--values', str(self.values)],
                              env=env, capture_output=True, text=True)
        self.assertEqual((done.returncode, done.stdout), (0, ''))
        done = subprocess.run(base + ['install', '--home', str(self.home), '--release', 'none', '--values', str(self.tmp / 'no')],
                              env=env, capture_output=True, text=True)
        self.assertEqual(done.returncode, 1)
        self.assertIn('no values folder', done.stderr)
        role = guardrails.roles.role_names()['assistant']
        done = subprocess.run(base + ['install', '--home', str(self.home), '--release', 'none', '--role', role],
                              env=env, capture_output=True, text=True)
        self.assertEqual(done.returncode, 1)
        self.assertIn('a role needs a release', done.stderr)


if __name__ == '__main__':
    unittest.main()
