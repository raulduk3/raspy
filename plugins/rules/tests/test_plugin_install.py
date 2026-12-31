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
                        CLAUDE_PLUGIN_ROOT=str(self.plugin))
        self.repo = self.tmp / 'repo'
        subprocess.run(['git', 'init', '-q', '-b', 'main', str(self.repo)], env=self.env, check=True)

    def commit_tier(self, tier):
        (self.repo / 'AGENTS.md').write_text(f'Source control tier: {tier}\n')
        for args in (('add', '.'), ('-c', 'user.name=T', '-c', 'user.email=t@example.invalid', 'commit', '-qm', 'test: tier')):
            subprocess.run(['git', '-C', str(self.repo), *args], env=self.env, check=True)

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
            done = subprocess.run([str(self.plugin / 'bin/ai-guardrails'), command], env=self.env,
                                  capture_output=True, text=True, timeout=60)
            self.assertEqual(done.returncode, 1, command)
            self.assertEqual(len(done.stderr.strip().splitlines()), 1, done.stderr)
            self.assertIn('run it from a clone of raspy', done.stderr)
            self.assertEqual(list(self.home.iterdir()), [])

    def test_a_raspy_home_that_holds_no_guard_is_refused(self):
        done = subprocess.run([str(ROOT / 'bin/ai-guardrails'), 'install'],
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
        self.commit_tier(1)
        text = self.text()
        self.assertIn('This repository is tier 1', text)
        self.assertIn('is permitted', text)
        self.assertNotIn('Co-Authored-By', text)

    def test_at_tier_4_the_text_says_never_push_upstream_and_asks_for_no_pull_request(self):
        self.commit_tier(4)
        text = self.text()
        self.assertIn('never push upstream', text)
        self.assertIn('tier 4 is a fork', text)
        self.assertNotIn('git push -u origin', text)
        self.assertNotIn('and open a pull request', text)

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


class NoExtraPrograms(unittest.TestCase):
    def test_no_hook_needs_jq(self):
        for path in sorted((ROOT / 'hooks').rglob('*')):
            if path.is_file() and '__pycache__' not in path.parts:
                for number, line in enumerate(path.read_text().splitlines(), 1):
                    if not line.lstrip().startswith('#'):
                        self.assertNotRegex(line, r'\bjq\b', f'{path.name}:{number}')


if __name__ == '__main__':
    unittest.main()
