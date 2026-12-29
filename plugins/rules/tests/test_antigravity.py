"""Antigravity in an equipped home: the rules file and the skills (links), the guard of each shell command (one
named hook and its wrapper) and the deny list of the command agy. ai-guardrails keeps a file, a folder, a hook and
a setting of the owner."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'lib'))
from raspy_rules import guardrails  # noqa: E402

WRAPPER = ROOT / 'hooks/antigravity-guard.py'
DENY = json.loads((ROOT / 'hooks/antigravity-deny.json').read_text())['deny']
OTHER_HOOK = {'PostToolUse': [{'matcher': 'run_command', 'hooks': [{'command': './scripts/lint.sh'}]}]}


def call(command, cwd='/tmp'):
    return {'toolCall': {'id': 't1', 'name': 'run_command', 'args': {'CommandLine': command}},
            'hookEventName': 'PreToolUse', 'cwd': cwd}


class Home(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.home = self.tmp / 'home'
        self.home.mkdir()
        self.release = self.tmp / 'release'   # a release with no skills: the skills of the plugins still link
        self.release.mkdir()
        self.managed = self.tmp / 'managed'
        self.managed.mkdir()
        patch = mock.patch.dict(os.environ, {'RASPY_MANAGED_SETTINGS': str(self.managed), 'HOME': str(self.home),
                                             'GIT_CONFIG_NOSYSTEM': '1'})
        patch.start()
        self.addCleanup(patch.stop)
        os.environ.pop('RASPY_HOME', None)
        self.rules = self.home / '.gemini/AGENTS.md'
        self.skills = self.home / '.gemini/config/skills'
        self.hook_file = self.home / '.gemini/config/hooks.json'
        self.settings = self.home / '.gemini/antigravity-cli/settings.json'

    def problems(self):
        return [line for line in guardrails.status(self.home, self.release) if '/.gemini/' in line]

    def snapshot(self):
        return {str(path): (os.readlink(path) if path.is_symlink() else path.read_bytes())
                for path in sorted((self.home / '.gemini').rglob('*')) if path.is_symlink() or path.is_file()}


class RulesAndSkills(Home):
    def test_a_new_home_gets_the_two_links_and_a_second_run_changes_nothing(self):
        self.assertEqual(len(self.problems()), 4)
        guardrails.install(self.home, self.release)
        self.assertEqual(self.rules.resolve(), (self.home / '.codex/AGENTS.md').resolve())
        self.assertIn('raspy guardrails: begin', self.rules.read_text())
        self.assertEqual(self.skills.resolve(), (self.home / '.agents/skills').resolve())
        self.assertTrue(any((self.skills / name / 'SKILL.md').is_file() for name in os.listdir(self.skills)))
        self.assertEqual(self.problems(), [])
        before = self.snapshot()
        self.assertEqual(guardrails.antigravity(self.home, self.release), [])
        self.assertEqual(self.snapshot(), before)

    def test_the_links_do_not_name_the_home(self):
        guardrails.install(self.home, self.release)
        self.assertEqual(os.readlink(self.rules), '../.codex/AGENTS.md')
        self.assertEqual(os.readlink(self.skills), '../../.agents/skills')

    def test_a_rules_file_of_the_owner_stays_and_the_status_names_it(self):
        self.rules.parent.mkdir(parents=True)
        self.rules.write_text('my rules\n')
        notes = guardrails.antigravity_links(self.home, self.release)
        self.assertEqual(self.rules.read_text(), 'my rules\n')
        self.assertFalse(self.rules.is_symlink())
        self.assertTrue(any(str(self.rules) in note and 'left alone' in note for note in notes))
        self.assertTrue(any(line.startswith(f'{self.rules}: not the rules file') for line in self.problems()))

    def test_a_skills_folder_of_the_owner_gets_a_link_for_each_skill_and_keeps_its_own_skill(self):
        (self.skills / 'mine').mkdir(parents=True)
        (self.skills / 'mine/SKILL.md').write_text('---\nname: mine\n---\n')
        guardrails.install(self.home, self.release)
        wanted = guardrails.wanted_skills(self.release)
        self.assertTrue(wanted)
        self.assertFalse(self.skills.is_symlink())
        for name, folder in wanted.items():
            self.assertEqual(os.readlink(self.skills / name), str(folder))
        self.assertTrue((self.skills / 'mine/SKILL.md').is_file())
        self.assertEqual(self.problems(), [])

    def test_a_skills_link_of_the_owner_stays(self):
        other = self.tmp / 'other-skills'
        other.mkdir()
        self.skills.parent.mkdir(parents=True)
        self.skills.symlink_to(other)
        notes = guardrails.antigravity_links(self.home, self.release)
        self.assertEqual(os.readlink(self.skills), str(other))
        self.assertTrue(any(str(self.skills) in note for note in notes))
        self.assertEqual(os.listdir(other), [])

    def test_a_home_with_a_role_gets_no_file_of_antigravity(self):
        with mock.patch.object(guardrails, 'wanted_skills', return_value={}):
            guardrails.install(self.home, self.release, role='assistant')
            self.assertFalse((self.home / '.gemini').exists())
            self.assertFalse(any('/.gemini/' in line for line in guardrails.status(self.home, self.release, 'assistant')))


class Wrapper(unittest.TestCase):
    def run_wrapper(self, text, wrapper=WRAPPER):
        done = subprocess.run([sys.executable, str(wrapper)], input=text, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)      # Antigravity ignores a hook that exits with an error
        return json.loads(done.stdout)

    def test_a_refused_command_gets_the_deny_answer_with_the_line_of_the_guard(self):
        answer = self.run_wrapper(json.dumps(call('git push --force origin feature')))
        self.assertEqual(answer['decision'], 'deny')
        self.assertTrue(answer['reason'].startswith('raspy guard:'), answer)

    def test_a_permitted_command_gets_no_decision_and_never_the_value_allow(self):
        self.assertEqual(self.run_wrapper(json.dumps(call('ls -la'))), {})
        self.assertNotIn('"allow"', WRAPPER.read_text().split('"""', 2)[2])

    def test_the_folder_of_the_call_goes_to_the_guard(self):
        seen = self.tmp_guard('cat > "$(dirname "$0")/seen.json"; exit 0')
        data = call('ls')
        data['toolCall']['args']['Cwd'] = '/srv/project'
        self.assertEqual(self.run_wrapper(json.dumps(data), seen / 'antigravity-guard.py'), {})
        self.assertEqual(json.loads((seen / 'seen.json').read_text()),
                         {'tool_name': 'Bash', 'tool_input': {'command': 'ls'}, 'cwd': '/srv/project'})

    def tmp_guard(self, body=None):
        """A copy of the wrapper in a folder with a stand-in guard, or with no guard."""
        folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, folder)
        shutil.copy(WRAPPER, folder / 'antigravity-guard.py')
        if body is not None:
            guard = folder / 'pre-tool-use-guard.sh'
            guard.write_text(f'#!/bin/sh\n{body}\n')
            guard.chmod(0o755)
        return folder

    def test_an_absent_guard_refuses_the_command(self):
        answer = self.run_wrapper(json.dumps(call('ls')), self.tmp_guard() / 'antigravity-guard.py')
        self.assertEqual(answer['decision'], 'deny')
        self.assertIn('the guard cannot run', answer['reason'])

    def test_a_guard_that_fails_refuses_the_command(self):
        answer = self.run_wrapper(json.dumps(call('ls')), self.tmp_guard('exit 7') / 'antigravity-guard.py')
        self.assertEqual(answer['decision'], 'deny')
        self.assertIn('exit code 7', answer['reason'])

    def test_an_input_with_no_command_gets_no_decision(self):
        for text in ('', 'not json', '{}', json.dumps({'toolCall': {'name': 'view_file', 'args': {'Path': '/x'}}})):
            self.assertEqual(self.run_wrapper(text), {}, text)


class GuardHook(Home):
    def test_the_hook_is_one_named_hook_for_the_shell_tool_at_the_path_of_the_plugin(self):
        guardrails.antigravity_hook(self.home, self.release)
        data = json.loads(self.hook_file.read_text())
        self.assertEqual(list(data), ['raspy-guard'])
        group, = data['raspy-guard']['PreToolUse']
        self.assertEqual(group['matcher'], 'run_command')
        self.assertEqual(group['hooks'], [{'type': 'command', 'command': str(WRAPPER), 'timeout': 30}])
        self.assertTrue(os.access(WRAPPER, os.X_OK))

    def test_a_hook_of_the_owner_stays_and_an_old_hook_of_ours_is_corrected(self):
        self.hook_file.parent.mkdir(parents=True)
        old = {'PreToolUse': [{'matcher': 'run_command', 'hooks': [{'command': '/old/antigravity-guard.py'}]}]}
        self.hook_file.write_text(json.dumps({'lint-checker': OTHER_HOOK, 'raspy-guard': old}))
        self.assertEqual(guardrails.antigravity_hook(self.home, self.release), [])
        data = json.loads(self.hook_file.read_text())
        self.assertEqual(data['lint-checker'], OTHER_HOOK)
        self.assertEqual(data['raspy-guard'], guardrails.antigravity_guard_hook())

    def test_a_second_run_changes_no_byte(self):
        guardrails.antigravity_hook(self.home, self.release)
        os.utime(self.hook_file, (1, 1))
        guardrails.antigravity_hook(self.home, self.release)
        self.assertEqual(self.hook_file.stat().st_mtime, 1)

    def test_a_file_that_cannot_be_read_stays_as_it_is(self):
        self.hook_file.parent.mkdir(parents=True)
        for text in ('{not json', '[]'):
            self.hook_file.write_text(text)
            notes = guardrails.antigravity_hook(self.home, self.release)
            self.assertEqual(self.hook_file.read_text(), text)
            self.assertIn('left alone', notes[0])
            self.assertTrue(any('cannot be read' in line for line in self.problems()))


class DenyList(Home):
    def test_the_settings_of_agy_get_each_entry(self):
        guardrails.antigravity_deny(self.home, self.release)
        self.assertEqual(json.loads(self.settings.read_text()), {'permissions': {'deny': DENY}})
        for form in ('git push --force', 'git push origin main', 'git commit --no-verify', 'gh pr merge'):
            self.assertIn(f'command({form})', DENY)

    def test_each_setting_and_each_entry_of_the_owner_stays(self):
        self.settings.parent.mkdir(parents=True)
        own = {'toolPermission': 'strict', 'permissions': {'allow': ['command(git)'],
                                                           'deny': ['command(sudo)', DENY[0]]}}
        self.settings.write_text(json.dumps(own))
        guardrails.antigravity_deny(self.home, self.release)
        data = json.loads(self.settings.read_text())
        self.assertEqual(data['toolPermission'], 'strict')
        self.assertEqual(data['permissions']['allow'], ['command(git)'])
        self.assertEqual(data['permissions']['deny'], ['command(sudo)', DENY[0]] + DENY[1:])

    def test_a_second_run_changes_no_byte(self):
        guardrails.antigravity_deny(self.home, self.release)
        os.utime(self.settings, (1, 1))
        guardrails.antigravity_deny(self.home, self.release)
        self.assertEqual(self.settings.stat().st_mtime, 1)

    def test_settings_that_cannot_be_read_stay_as_they_are(self):
        self.settings.parent.mkdir(parents=True)
        for text in ('{not json', '{"permissions": {"deny": "all"}}'):
            self.settings.write_text(text)
            notes = guardrails.antigravity_deny(self.home, self.release)
            self.assertEqual(self.settings.read_text(), text)
            self.assertIn('left alone', notes[0])


class Documents(unittest.TestCase):
    def test_a_document_that_names_codex_and_pi_names_antigravity(self):
        """The clients are Claude Code, Codex, Pi and Antigravity: a document that lists the others says what
        Antigravity has or lacks. The documents left it out until 2026-12-29."""
        top = ROOT.parents[1]
        pages = [top / 'README.md', *top.glob('plugins/*/README.md'), *top.glob('plugins/*/docs/*.md')]
        pages = [page for page in pages if page.is_file()]
        self.assertTrue(pages)
        missing = []
        for page in pages:
            text = page.read_text()
            if re.search(r'\bCodex\b', text) and re.search(r'\bPi\b', text) and 'Antigravity' not in text:
                missing.append(str(page.relative_to(top)))
        self.assertEqual(missing, [])


if __name__ == '__main__':
    unittest.main()
