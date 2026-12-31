"""The plugin alone, as `/plugin install rules@raspy` gives it: a copy in a plugin cache (<cache>/raspy/rules/<version>),
with no clone, no settings of raspy and no file of a machine."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
OWNER_FILE = '/etc/raspy/owner'


class PluginAlone(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='plugin-'))
        self.addCleanup(shutil.rmtree, self.tmp)
        self.home = self.tmp / 'home'
        self.home.mkdir()
        self.plugin = self.tmp / 'cache/raspy/rules/0.1.0'
        shutil.copytree(ROOT, self.plugin, ignore=shutil.ignore_patterns('__pycache__', 'tests'))
        self.env = {k: v for k, v in os.environ.items() if k in ('PATH', 'LANG', 'TMPDIR')}
        self.env.update(HOME=str(self.home), GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull,
                        RASPY_MANAGED_SETTINGS=str(self.tmp / 'managed'), CLAUDE_PLUGIN_ROOT=str(self.plugin))
        self.repo = self.tmp / 'repo'
        subprocess.run(['git', 'init', '-q', '-b', 'main', str(self.repo)], env=self.env, check=True)

    def run_hook(self, event, given, **env):
        """Each hook of the plugin for one event, as Claude Code starts it."""
        done = []
        for group in json.loads((self.plugin / 'hooks/hooks.json').read_text())['hooks'].get(event, []):
            for hook in group['hooks']:
                done.append(subprocess.run(['sh', '-c', hook['command']], input=json.dumps(given), cwd=self.repo,
                                           env={**self.env, **env}, capture_output=True, text=True, timeout=60))
        return done


class InstallerInACache(PluginAlone):
    def test_the_installer_refuses_with_one_line_and_writes_nothing(self):
        for command in ('install', 'status'):
            done = subprocess.run([str(self.plugin / 'bin/ai-guardrails'), command, '--release', 'none'], env=self.env,
                                  capture_output=True, text=True, timeout=60)
            self.assertEqual(done.returncode, 1, command)
            self.assertEqual(len(done.stderr.strip().splitlines()), 1, done.stderr)
            self.assertIn('run it from a clone of raspy', done.stderr)
            self.assertEqual(list(self.home.iterdir()), [])

    def test_a_raspy_home_that_holds_no_guard_is_refused(self):
        done = subprocess.run([str(ROOT / 'bin/ai-guardrails'), 'install', '--release', 'none'],
                              env={**self.env, 'RASPY_HOME': str(self.tmp / 'none')}, capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 1)
        self.assertIn(f'{self.tmp / "none"}', done.stderr)
        self.assertEqual(list(self.home.iterdir()), [])


class SessionStart(PluginAlone):
    def text(self, folder=None, **env):
        done = self.run_hook('SessionStart', {'hook_event_name': 'SessionStart', 'source': 'startup',
                                              'cwd': str(folder or self.repo)}, **env)
        self.assertEqual([one.returncode for one in done], [0])
        return done[0].stdout

    def test_the_agent_gets_the_tier_its_source_and_the_rules_of_the_guard(self):
        output = json.loads(self.text())['hookSpecificOutput']
        self.assertEqual(output['hookEventName'], 'SessionStart')
        text = output['additionalContext']
        self.assertIn('This repository is tier 3 (the default: no line in', text)
        for part in ('force push', 'git push -u origin', 'Co-Authored-By', '--amend', 'git add', '.env', '/rules:develop'):
            self.assertIn(part, text)
        self.assertLess(len(text), 4000)

    def test_the_text_follows_the_tier(self):
        (self.repo / 'AGENTS.md').write_text('Source control tier: 1\n')
        text = self.text()
        self.assertIn('This repository is tier 1', text)
        self.assertIn('is permitted', text)
        self.assertNotIn('Co-Authored-By', text)

    def test_a_repository_with_the_git_rules_off_gets_no_git_rule(self):
        conf = self.home / '.config/raspy/repos.conf'
        conf.parent.mkdir(parents=True)
        conf.write_text(f'me/repo {self.repo} local tier=3 off=git\n')
        text = self.text()
        self.assertIn('The Git rules are off', text)
        self.assertNotIn('force push', text)

    def test_a_folder_with_no_git_gets_the_rules_with_no_tier(self):
        plain = self.tmp / 'plain'
        plain.mkdir()
        text = self.text(plain)
        self.assertIn('.env', text)
        self.assertNotIn('This repository is tier', text)

    def test_a_home_whose_settings_own_the_hooks_gets_no_text(self):
        self.assertEqual(self.text(RASPY_HOOKS='settings'), '')
        self.assertNotIn('SessionStart', json.loads((ROOT / 'hooks/claude-settings.hooks.json').read_text())['hooks'])


class SessionLength(PluginAlone):
    """The path of the owner file is fixed in the script, so the test runs a copy with a different path."""
    def setUp(self):
        super().setUp()
        self.owner = self.tmp / 'owner'
        script = self.plugin / 'hooks/session-length.sh'
        text = script.read_text()
        self.assertIn(OWNER_FILE, text)
        script.write_text(text.replace(OWNER_FILE, str(self.owner)))

    def prompt(self, prior, codex=False, **env):
        path = self.tmp / 'transcript.jsonl'
        lines = [{'type': 'session_meta'}] if codex else []
        for number in range(prior):
            if codex:
                lines.append({'type': 'response_item', 'payload': {'type': 'message', 'role': 'user', 'content': [{'text': 'q'}]}})
            else:
                lines += [{'type': 'user', 'message': {'content': f'q{number}'}}, {'type': 'assistant', 'message': {'content': 'a'}}]
        if codex:
            lines.append({'type': 'response_item', 'payload': {'type': 'message', 'role': 'user',
                                                               'content': [{'text': '# AGENTS.md instructions'}]}})
        else:    # none of these is a typed turn
            lines += [{'type': 'user', 'isMeta': True, 'message': {'content': 'meta'}},
                      {'type': 'user', 'message': {'content': [{'type': 'tool_result', 'content': 'x'}]}},
                      {'type': 'user', 'message': {'content': '<task-notification>x'}},
                      {'type': 'user', 'message': {'content': [{'type': 'text', 'text': '<bash-input>ls'}]}}]
        path.write_text(''.join(json.dumps(line) + '\n' for line in lines))
        done = self.run_hook('UserPromptSubmit', {'transcript_path': str(path)}, **env)
        return done[0].returncode, done[0].stdout, done[0].stderr

    def test_with_no_owner_file_no_prompt_is_blocked_and_no_warning_comes(self):
        for prior in (19, 30, 200):
            self.assertEqual(self.prompt(prior), (0, '', ''))

    def test_with_no_owner_file_a_variable_turns_its_part_on(self):
        self.assertEqual(self.prompt(5, SESSION_TURN_STOP='5')[0], 2)
        self.assertEqual(self.prompt(4, SESSION_TURN_STOP='5')[0], 0)
        code, out, _ = self.prompt(9, SESSION_TURN_WARN='10')
        self.assertEqual(code, 0)
        self.assertIn('turn 10', json.loads(out)['systemMessage'])
        self.assertEqual(self.prompt(200, SESSION_TURN_WARN='10')[0], 0)

    def test_with_an_owner_file_that_names_a_different_user_the_limit_holds(self):
        self.owner.write_text('somebody-else\n')
        self.assertEqual(self.prompt(18), (0, '', ''))
        code, out, _ = self.prompt(19)
        self.assertEqual((code, json.loads(out)['systemMessage']),
                         (0, 'Session long: turn 20 of 30. Start fresh for judgments.'))
        self.assertEqual(self.prompt(29)[0], 0)
        self.assertEqual(self.prompt(30),
                         (2, '', 'Stop. Session passed 30 turns. Start a new session with a 5-line summary.\n'))

    def test_a_codex_transcript_gets_the_answer_of_codex(self):
        self.owner.write_text('somebody-else\n')
        code, out, _ = self.prompt(30, codex=True)
        self.assertEqual((code, json.loads(out)['decision']), (0, 'block'))
        self.assertEqual(json.loads(self.prompt(29, codex=True)[1])['hookSpecificOutput']['hookEventName'], 'UserPromptSubmit')

    def test_with_an_owner_file_that_names_this_user_there_is_no_limit(self):
        self.owner.write_text(subprocess.run(['id', '-un'], capture_output=True, text=True).stdout)
        self.assertEqual(self.prompt(200), (0, '', ''))


class NoExtraPrograms(unittest.TestCase):
    def test_no_hook_needs_jq(self):
        for path in sorted((ROOT / 'hooks').rglob('*')):
            if path.is_file() and '__pycache__' not in path.parts:
                for number, line in enumerate(path.read_text().splitlines(), 1):
                    if not line.lstrip().startswith('#'):
                        self.assertNotRegex(line, r'\bjq\b', f'{path.name}:{number}')


if __name__ == '__main__':
    unittest.main()
