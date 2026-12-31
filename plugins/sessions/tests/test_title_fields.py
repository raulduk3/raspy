"""The setting that selects the fields of a title: `ai-title`, the Claude Code hook and the Codex
title follow it. With no setting, the title has all eight fields."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'lib')]
from raspy_sessions import codex_control, naming  # noqa: E402

FULL = '[server/raspy] fix(ui): Align photo captions #12 · owner · claude-cli · anthropic/opus-5-5 · interactive · 2026-11-06'
CONTEXT = dict(client='claude-cli', who='owner', host='server', project='raspy', date='2026-11-06',
               provider='anthropic', model='claude-opus-5-5', kind='interactive')


def fields(value, home=None):
    """The environment of one setting. An empty home has no settings file."""
    env = {k: v for k, v in os.environ.items() if not k.startswith('RASPY_TITLE_')}
    env['HOME'] = str(home or tempfile.mkdtemp())
    if value is not None:
        env['RASPY_TITLE_FIELDS'] = value
    return mock.patch.dict(os.environ, env, clear=True)


class TitleFields(unittest.TestCase):
    def test_no_setting_gives_the_full_form(self):
        with fields(None):
            self.assertEqual(naming.title_fields(), naming.FIELDS)
            self.assertEqual(naming.format_title('fix(ui): Align photo captions #12', **CONTEXT), FULL)
            self.assertEqual(naming.problems(FULL), [])

    def test_short_is_the_project_and_the_middle_part(self):
        with fields('short'):
            title = naming.format_title('fix(ui): Align photo captions #12', **CONTEXT)
            self.assertEqual(title, '[raspy] fix(ui): Align photo captions #12')
            self.assertEqual(naming.problems(title), [])
            parsed = naming.parse(title)
            self.assertEqual((parsed['project'], parsed['purpose'], parsed['area'], parsed['ref']),
                             ('raspy', 'fix', 'ui', '#12'))
            self.assertEqual([parsed[name] for name in ('host', 'who', 'client', 'model', 'type', 'date')], [None] * 6)

    def test_a_list_of_names_selects_the_fields_in_the_fixed_sequence(self):
        with fields('date, model ,project'):
            title = naming.format_title('fix(ui): Align photo captions', **CONTEXT)
            self.assertEqual(title, '[raspy] fix(ui): Align photo captions · anthropic/opus-5-5 · 2026-11-06')
            self.assertEqual(naming.problems(title), [])
        with fields('host,who'):
            self.assertEqual(naming.format_title('fix(ui): Align photo captions', **CONTEXT),
                             '[server] fix(ui): Align photo captions · owner')
        with fields('none'):
            title = naming.format_title('fix(ui): Align photo captions', **CONTEXT)
            self.assertEqual(title, 'fix(ui): Align photo captions')
            self.assertEqual(naming.problems(title), [])

    def test_a_title_in_a_different_form_does_not_conform(self):
        with fields('short'):
            self.assertTrue(naming.problems(FULL))
            self.assertEqual(naming.contextual_part(FULL), ('fix(ui): Align photo captions #12', 'owner'))
        with fields('host,project'):
            self.assertTrue(naming.problems(FULL))      # the middle part must not take the other fields
        with fields(None):
            self.assertTrue(naming.problems('[raspy] fix(ui): Align photo captions #12'))

    def test_a_name_that_is_no_field_is_ignored_and_a_bad_setting_gives_the_full_form(self):
        with fields('project,colour'):
            self.assertEqual(naming.title_fields(), ('project',))
        with fields('colour'):
            self.assertEqual(naming.title_fields(), naming.FIELDS)

    def test_the_settings_file_of_the_user_applies_and_the_variable_wins(self):
        home = Path(tempfile.mkdtemp())
        (home / '.config/raspy').mkdir(parents=True)
        (home / '.config/raspy/title.json').write_text(json.dumps({'fields': ['project', 'date']}))
        with fields(None, home):
            self.assertEqual(naming.title_fields(), ('project', 'date'))
        with fields('full', home):
            self.assertEqual(naming.title_fields(), naming.FIELDS)
        (home / '.config/raspy/title.json').write_text('{"fields": "short"}')
        with fields(None, home):
            self.assertEqual(naming.title_fields(), ('project',))
        (home / '.config/raspy/title.json').write_text('not json')
        with fields(None, home):
            self.assertEqual(naming.title_fields(), naming.FIELDS)

    def test_a_field_that_holds_who_keeps_the_who_of_a_title(self):
        with fields('project,client'):
            title = naming.format_title('fix(ui): Align photo captions', **CONTEXT)
            self.assertEqual(naming.contextual_part(title), ('fix(ui): Align photo captions', None))
        with fields('project,who'):
            title = naming.format_title('fix(ui): Align photo captions', **dict(CONTEXT, who='worker@parent'))
            self.assertEqual(naming.contextual_part(title), ('fix(ui): Align photo captions', 'worker@parent'))

    def test_the_codex_title_follows_the_setting(self):
        with fields('short'):
            title = codex_control.title_for('t1', 'fix(ui): Align photo captions', row=None, cwd=str(ROOT))
            self.assertRegex(title, r'^\[[^\]/]+\] fix\(ui\): Align photo captions$')


class Command(unittest.TestCase):
    def run_title(self, setting, *argv):
        with fields(setting):
            return subprocess.run([sys.executable, str(ROOT / 'bin/ai-title'), *argv], capture_output=True, text=True,
                                  env=dict(os.environ), timeout=20)

    def test_format_check_and_parse_follow_the_setting(self):
        made = self.run_title('short', 'format', 'fix(ui): Align photo captions', '--client', 'claude-cli',
                              '--project', 'my-app')
        self.assertEqual(made.stdout.strip(), '[my-app] fix(ui): Align photo captions')
        self.assertEqual(self.run_title('short', 'check', '[my-app] fix(ui): Align photo captions').returncode, 0)
        refused = self.run_title('short', 'check', FULL)
        self.assertEqual(refused.returncode, 1)
        self.assertIn('[project] purpose(area): Description #ref', refused.stderr)
        parsed = json.loads(self.run_title('short', 'parse', '[my-app] fix(ui): Align photo captions').stdout)
        self.assertEqual((parsed['project'], parsed['host'], parsed['area']), ('my-app', None, 'ui'))
        self.assertEqual(self.run_title(None, 'check', FULL).returncode, 0)

    def test_fields_prints_the_active_fields(self):
        self.assertEqual(self.run_title('short', 'fields').stdout.strip(), 'project')
        self.assertEqual(self.run_title(None, 'fields').stdout.strip(), 'host,project,who,client,model,type,date')


class Hook(unittest.TestCase):
    def run_hook(self, setting, data, **env):
        with fields(setting):
            base = {k: v for k, v in os.environ.items()
                    if not k.startswith(('RASPY_SESSION_', 'CLAUDE_CODE_', 'ANTHROPIC_MODEL', 'CLAUDE_CONFIG_DIR'))}
            base.update(env)
            done = subprocess.run([sys.executable, str(ROOT / 'hooks/session-title.py')], input=json.dumps(data),
                                  capture_output=True, text=True, env=base, timeout=20)
        return json.loads(done.stdout) if done.stdout.strip() else None

    def test_the_hook_gives_a_short_title_and_leaves_it_alone_then(self):
        data = {'hook_event_name': 'UserPromptSubmit', 'prompt': 'Fix the login bug', 'cwd': str(ROOT),
                'transcript_path': '/nonexistent', 'session_id': 'short-1'}
        out = self.run_hook('short', data, CLAUDE_CODE_ENTRYPOINT='cli')['hookSpecificOutput']
        self.assertRegex(out['sessionTitle'], r'^\[[^\]/ ]+\] [a-z]+\([a-z0-9-]+\): Fix the login bug$')
        again = dict(data, session_id='short-2', session_title=out['sessionTitle'])
        self.assertIsNone(self.run_hook('short', again, CLAUDE_CODE_ENTRYPOINT='cli'))

    def test_the_hook_makes_a_full_title_short_after_the_setting_changes(self):
        data = {'hook_event_name': 'UserPromptSubmit', 'prompt': 'more', 'cwd': str(ROOT),
                'transcript_path': '/nonexistent', 'session_id': 'short-3', 'session_title': FULL}
        out = self.run_hook('short', data, CLAUDE_CODE_ENTRYPOINT='cli')['hookSpecificOutput']
        self.assertRegex(out['sessionTitle'], r'^\[[^\]/ ]+\] fix\(ui\): Align photo captions #12$')

    def test_the_desktop_frame_has_the_selected_fields_only(self):
        data = {'hook_event_name': 'UserPromptSubmit', 'prompt': 'Fix the login bug', 'cwd': str(ROOT),
                'transcript_path': '/nonexistent', 'session_id': 'short-4'}
        out = self.run_hook('short', data, CLAUDE_CODE_ENTRYPOINT='claude-desktop')['hookSpecificOutput']
        self.assertRegex(out['additionalContext'], r'`\[[^\]/ ]+\] <purpose\(area\): Description #ref>`')


if __name__ == '__main__':
    unittest.main()
