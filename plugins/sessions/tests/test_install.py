"""`ai-title install` puts the title hooks into a home, and `ai-title status` shows them."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BIN = ROOT / 'bin/ai-title'


class Install(unittest.TestCase):
    def setUp(self):
        self.home = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.home)
        self.env = {k: v for k, v in os.environ.items() if k != 'RASPY_HOME'}

    def run_it(self, *args, **env):
        return subprocess.run([str(BIN), *args, '--home', str(self.home)], capture_output=True, text=True,
                              env=dict(self.env, **env), timeout=20)

    def homes(self, *names):
        for name in names:
            (self.home / name).mkdir(parents=True)

    def test_a_home_with_no_client_gets_no_file(self):
        done = self.run_it('install')
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(list(self.home.iterdir()), [])
        self.assertEqual(len(done.stdout.strip().splitlines()), 7)       # three hooks and four rules
        self.assertEqual(self.run_it('status').returncode, 0)

    def test_install_writes_the_three_files_and_status_agrees(self):
        self.homes('.codex', '.pi/agent', '.gemini')
        before = self.run_it('status')
        self.assertEqual(before.returncode, 1)
        self.assertEqual(before.stdout.count('run ai-title install'), 6)
        self.assertFalse((self.home / '.codex/hooks.json').exists())          # status changes nothing
        done = self.run_it('install')
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        codex = json.loads((self.home / '.codex/hooks.json').read_text())['hooks']
        self.assertEqual(sorted(codex), ['PostToolUse', 'SessionStart', 'Stop', 'UserPromptSubmit'])
        for groups in codex.values():
            self.assertEqual(groups, [{'hooks': [{'type': 'command', 'timeout': 10,
                                                  'command': f"python3 {ROOT / 'hooks/codex-session-title.py'}"}]}])
        agy = json.loads((self.home / '.gemini/config/hooks.json').read_text())
        handler = {'type': 'command', 'command': f"python3 {ROOT / 'hooks/antigravity-session-title.py'}", 'timeout': 10}
        self.assertEqual(agy, {'raspy-title': {'SessionStart': [handler], 'PreInvocation': [handler]}})
        extension = (self.home / '.pi/agent/extensions/session-title.ts').read_text()
        self.assertIn(f'const INSTALLED = {json.dumps(str(BIN))};', extension)
        self.assertEqual(self.run_it('status').returncode, 0)
        files = sorted(str(p.relative_to(self.home)) for p in self.home.rglob('*') if p.is_file())
        self.assertEqual(files, ['.codex/AGENTS.md', '.codex/hooks.json', '.gemini/AGENTS.md', '.gemini/config/hooks.json',
                                 '.pi/agent/APPEND_SYSTEM.md', '.pi/agent/extensions/session-title.ts'])

    def test_a_second_install_changes_nothing_and_each_other_hook_stays(self):
        self.homes('.codex', '.gemini/config')
        other = {'hooks': {'PreToolUse': [{'matcher': 'Bash', 'hooks': [{'type': 'command', 'command': 'guard'}]}],
                           'Stop': [{'hooks': [{'type': 'command', 'command': 'notify'}]}]}, 'version': 1}
        (self.home / '.codex/hooks.json').write_text(json.dumps(other))
        (self.home / '.gemini/config/hooks.json').write_text(json.dumps({'a-guard': {'PreToolUse': []}}))
        self.run_it('install')
        first = {name: (self.home / name).read_text() for name in ('.codex/hooks.json', '.gemini/config/hooks.json')}
        self.run_it('install')
        for name, text in first.items():
            self.assertEqual((self.home / name).read_text(), text)
        codex = json.loads(first['.codex/hooks.json'])
        self.assertEqual(codex['version'], 1)
        self.assertEqual(codex['hooks']['PreToolUse'], other['hooks']['PreToolUse'])
        self.assertEqual([h['hooks'][0]['command'] for h in codex['hooks']['Stop']][0], 'notify')
        self.assertEqual(len(codex['hooks']['Stop']), 2)
        self.assertIn('a-guard', json.loads(first['.gemini/config/hooks.json']))

    def test_a_title_hook_of_a_different_copy_stays_and_one_with_no_file_is_replaced(self):
        self.homes('.codex/hooks')
        copy = self.home / '.codex/hooks/codex-session-title.py'
        copy.write_text('')
        entry = {'hooks': [{'type': 'command', 'command': f"python3 '{copy}'", 'timeout': 10}]}
        events = ('SessionStart', 'UserPromptSubmit', 'PostToolUse', 'Stop')
        (self.home / '.codex/hooks.json').write_text(json.dumps({'hooks': {event: [entry] for event in events}}))
        self.assertIn('the title hook is there', self.run_it('status', '--client', 'codex').stdout)
        self.run_it('install')
        self.assertEqual(json.loads((self.home / '.codex/hooks.json').read_text())['hooks']['Stop'], [entry])
        self.assertEqual(self.run_it('status', '--client', 'codex').returncode, 0)
        copy.unlink()
        self.assertEqual(self.run_it('status', '--client', 'codex').returncode, 1)
        self.run_it('install')
        stop = json.loads((self.home / '.codex/hooks.json').read_text())['hooks']['Stop']
        self.assertEqual([h['hooks'][0]['command'] for h in stop], [f"python3 {ROOT / 'hooks/codex-session-title.py'}"])

    def test_a_file_that_is_not_valid_is_left_alone(self):
        self.homes('.codex', '.gemini/config')
        (self.home / '.codex/hooks.json').write_text('{not json')
        (self.home / '.gemini/config/hooks.json').write_text('[]')
        done = self.run_it('install')
        self.assertEqual(done.returncode, 1)
        self.assertEqual(done.stdout.count('left alone'), 2)
        self.assertEqual((self.home / '.codex/hooks.json').read_text(), '{not json')

    def test_one_client_can_be_selected_and_a_stable_tree_gives_the_paths(self):
        self.homes('.codex', '.gemini')
        stable = self.home / 'release'
        (stable / 'plugins').mkdir(parents=True)
        (stable / 'plugins/sessions').symlink_to(ROOT)
        done = self.run_it('install', '--client', 'antigravity', RASPY_HOME=str(stable))
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertFalse((self.home / '.codex/hooks.json').exists())
        self.assertFalse((self.home / '.codex/AGENTS.md').exists())
        text = (self.home / '.gemini/config/hooks.json').read_text()
        self.assertIn(str(stable / 'plugins/sessions/hooks/antigravity-session-title.py'), text)


    def test_the_title_rule_is_one_marked_block_and_each_other_line_stays(self):
        self.homes('.claude', '.codex')
        (self.home / '.claude/CLAUDE.md').write_text('# My rules\n\nUse tabs.\n')
        old = '<!-- raspy session title: begin (managed by naming-install.py) -->\nAn old rule.\n<!-- raspy session title: end -->'
        (self.home / '.codex/AGENTS.md').write_text(f'First line.\n\n{old}\n\nLast line.\n')
        self.assertEqual(self.run_it('status', '--client', 'claude').returncode, 1)
        for _ in range(2):
            self.assertEqual(self.run_it('install').returncode, 0)
        claude = (self.home / '.claude/CLAUDE.md').read_text()
        self.assertTrue(claude.startswith('# My rules\n\nUse tabs.\n\n<!-- raspy session title: begin (managed by ai-title install) -->\n'))
        self.assertTrue(claude.endswith('<!-- raspy session title: end -->\n'))
        self.assertEqual(claude.count('raspy session title: begin'), 1)
        self.assertIn('purpose(area): Description #ref', claude)
        self.assertIn(str(ROOT / 'docs/session-naming.md'), claude)
        codex = (self.home / '.codex/AGENTS.md').read_text()
        self.assertNotIn('An old rule.', codex)                           # the block of an older install is replaced
        self.assertTrue(codex.startswith('First line.\n\n<!-- raspy session title: begin (managed by ai-title install)'))
        self.assertTrue(codex.endswith('<!-- raspy session title: end -->\n\nLast line.\n'))
        self.assertEqual(self.run_it('status').returncode, 0)
        self.assertEqual(sorted(p.name for p in (self.home / '.claude').iterdir()), ['CLAUDE.md'])    # no hook file for Claude Code


if __name__ == '__main__':
    unittest.main()
