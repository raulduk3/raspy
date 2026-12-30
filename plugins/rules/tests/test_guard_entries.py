"""The guard of each shell command stays installed in a home, at the entries that have no managed settings file:
the hooks file of Codex and the extensions list of Pi. ai-guardrails adds an absent entry, corrects an entry that
names a different path, and keeps each other hook and each other setting."""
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

GUARD = str(ROOT / 'hooks/pre-tool-use-guard.sh')
MATCHER = json.loads((ROOT / 'hooks/codex-hooks.json').read_text())['hooks']['PreToolUse'][0]['matcher']
OLD = '${DEV_PLATFORM_HOME:-/opt/dev-platform/current}/hooks/pre-tool-use-guard.sh'

OTHER = {'hooks': [{'type': 'command', 'command': "bash '/home/user/state.sh' session", 'timeout': 10}]}


def group(command, matcher=MATCHER):
    return {'matcher': matcher, 'hooks': [{'type': 'command', 'command': command, 'timeout': 30}]}


class Home(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.home = self.tmp / 'home'
        self.home.mkdir()
        self.file = self.home / '.codex/hooks.json'
        self.release = self.tmp / 'release'   # a release with no skills: the parts of the plugin rules still install
        self.release.mkdir()
        # The checkout is the tree: a `${RASPY_HOME:-default}` part of a command gets its default.
        patch = mock.patch.dict(os.environ)
        patch.start()
        self.addCleanup(patch.stop)
        os.environ.pop('RASPY_HOME', None)

    def write(self, hooks, indent=2):
        self.file.parent.mkdir(parents=True, exist_ok=True)
        self.file.write_text(json.dumps({'hooks': hooks}, indent=indent) + '\n')

    def hooks(self):
        return json.loads(self.file.read_text())['hooks']

    def install(self):
        return guardrails.codex_guard_hook(self.home, self.release)

    def status(self):
        return guardrails.codex_guard_status(self.home)


class CodexGuardEntry(Home):
    def test_a_home_with_no_hooks_file_gets_the_entry(self):
        self.assertIn('no PreToolUse guard entry', self.status())
        notes = self.install()
        self.assertEqual(self.hooks(), {'PreToolUse': [group(GUARD)]})
        self.assertEqual(len(notes), 1)
        self.assertIn('hook review of Codex', notes[0])
        self.assertIsNone(self.status())
        self.assertEqual(self.install(), [])        # a second install changes nothing and gives no note

    def test_the_entry_has_the_matcher_and_the_limit_of_the_source_file(self):
        source = json.loads((ROOT / 'hooks/codex-hooks.json').read_text())['hooks']['PreToolUse'][0]
        entry = guardrails.codex_guard_group()
        self.assertEqual(entry['matcher'], source['matcher'])
        self.assertEqual(entry['hooks'][0]['timeout'], source['hooks'][0]['timeout'])
        self.assertEqual(guardrails.guard_path(source['hooks'][0]['command']),
                         '/opt/raspy/current/plugins/rules/hooks/pre-tool-use-guard.sh')

    def test_an_old_path_is_corrected_in_its_place_and_each_other_hook_stays(self):
        before = {'matcher': 'apply_patch', 'hooks': [{'type': 'command', 'command': 'python3 first.py'}]}
        after = {'matcher': 'Bash', 'hooks': [{'type': 'command', 'command': 'python3 last.py'}]}
        self.write({'SessionStart': [OTHER], 'PreToolUse': [before, group(OLD), after], 'PermissionRequest': [OTHER]})
        self.assertIn('names /opt/dev-platform/current/hooks/pre-tool-use-guard.sh, not ' + GUARD, self.status())
        self.assertEqual(len(self.install()), 1)
        self.assertEqual(self.hooks(), {'SessionStart': [OTHER], 'PreToolUse': [before, group(GUARD), after],
                                        'PermissionRequest': [OTHER]})
        self.assertIsNone(self.status())

    def test_a_correct_entry_stays_with_each_byte_of_the_file(self):
        tree = ROOT.parents[1]
        self.write({'PreToolUse': [group('${RASPY_HOME:-%s}/plugins/rules/hooks/pre-tool-use-guard.sh' % tree)],
                    'Stop': [OTHER]}, indent=1)
        text = self.file.read_text()
        self.assertIsNone(self.status())
        self.assertEqual(self.install(), [])
        self.assertEqual(self.file.read_text(), text)

    def test_an_old_guard_in_a_group_with_a_second_hook_leaves_that_hook(self):
        second = {'type': 'command', 'command': 'python3 audit.py'}
        shared = {'matcher': 'Bash', 'hooks': [{'type': 'command', 'command': OLD}, second]}
        self.write({'PreToolUse': [shared]})
        self.install()
        self.assertEqual(self.hooks()['PreToolUse'], [{'matcher': 'Bash', 'hooks': [second]}, group(GUARD)])
        self.assertIsNone(self.status())

    def test_a_different_matcher_is_corrected(self):
        self.write({'PreToolUse': [group(GUARD, matcher='Bash')]})
        self.assertIn("has the matcher 'Bash'", self.status())
        self.install()
        self.assertEqual(self.hooks()['PreToolUse'], [group(GUARD)])

    def test_a_second_copy_of_the_guard_goes(self):
        self.write({'PreToolUse': [group(GUARD), group(OLD), OTHER]})
        self.assertIn('2 hooks name the guard script', self.status())
        self.assertEqual(self.install(), [])        # the correct entry did not change: no new review in Codex
        self.assertEqual(self.hooks()['PreToolUse'], [group(GUARD), OTHER])

    def test_a_file_that_cannot_be_read_stays_as_it_is(self):
        for text, reason in (('{"hooks": ', 'not valid JSON'), ('[]\n', 'unexpected shape'),
                             ('{"hooks": {"PreToolUse": {}}}\n', 'unexpected shape')):
            self.file.parent.mkdir(parents=True, exist_ok=True)
            self.file.write_text(text)
            notes = self.install()
            self.assertEqual(len(notes), 1)
            self.assertIn(f'{reason}; left alone', notes[0])
            self.assertEqual(self.file.read_text(), text)
            self.assertIn(reason, self.status())

    def test_the_install_and_the_status_of_a_home_include_the_entry(self):
        (self.home / '.pi/agent').mkdir(parents=True)
        self.assertTrue(any('no PreToolUse guard entry' in line for line in guardrails.status(self.home, self.release)))
        guardrails.install(self.home, self.release)
        self.assertEqual(self.hooks()['PreToolUse'], [group(GUARD)])
        self.assertFalse(any('guard entry' in line or 'seat-guard' in line
                             for line in guardrails.status(self.home, self.release)))
        self.assertEqual(json.loads((self.home / '.pi/agent/settings.json').read_text())['extensions'],
                         [str(ROOT / 'pi/command-guard.mjs')])

    def test_the_command_line_status_prints_the_entry_and_exits_with_1(self):
        (self.release / 'skills').mkdir()
        env = dict(os.environ, HOME=str(self.home), GIT_CONFIG_NOSYSTEM='1')
        done = subprocess.run([sys.executable, str(ROOT / 'bin/ai-guardrails'), 'status', '--home', str(self.home),
                               '--release', str(self.release)], env=env, capture_output=True, text=True)
        self.assertEqual(done.returncode, 1)
        self.assertIn(f'{self.file}: no PreToolUse guard entry ({GUARD})', done.stdout.splitlines())


class ReleaseInstall(Home):
    """In a release install the entry names <root>/current, so the next release needs no change of the home."""
    def release_install(self, name):
        release = self.tmp / 'root/releases' / name
        shutil.copytree(ROOT, release / 'plugins/rules', ignore=shutil.ignore_patterns('tests', '__pycache__'))
        current = self.tmp / 'root/current'
        if current.is_symlink():
            current.unlink()
        current.symlink_to(release)
        return release, current

    def run_install(self, release):
        code = ('import sys; from pathlib import Path; from raspy_rules import guardrails as g; '
                'print(len(g.codex_guard_hook(Path(sys.argv[1]), None)))')
        env = dict(os.environ, PYTHONPATH=str(release / 'plugins/rules/lib'), PYTHONDONTWRITEBYTECODE='1')
        done = subprocess.run([sys.executable, '-c', code, str(self.home)], env=env, capture_output=True, text=True,
                              check=True)
        return int(done.stdout)

    def test_the_entry_names_the_stable_path_and_survives_the_next_release(self):
        first, current = self.release_install('first')
        stable = str(current / 'plugins/rules/hooks/pre-tool-use-guard.sh')
        self.write({'PreToolUse': [group(str(first / 'plugins/rules/hooks/pre-tool-use-guard.sh'))]})
        self.assertEqual(self.run_install(first), 1)       # the folder of one release becomes the stable path
        self.assertEqual(self.hooks()['PreToolUse'], [group(stable)])
        second, _ = self.release_install('second')
        text = self.file.read_text()
        self.assertEqual(self.run_install(second), 0)
        self.assertEqual(self.file.read_text(), text)


class PiGuardEntry(Home):
    def setUp(self):
        super().setUp()
        self.settings = self.home / '.pi/agent/settings.json'
        self.settings.parent.mkdir(parents=True)
        self.guard = str(ROOT / 'pi/command-guard.mjs')

    def test_the_guard_goes_at_the_end_and_each_other_setting_stays(self):
        self.settings.write_text(json.dumps({'defaultModel': 'm', 'extensions': ['/x/own.ts']}))
        self.assertEqual(guardrails.pi_guard(self.home, self.release), [])
        self.assertEqual(json.loads(self.settings.read_text()),
                         {'defaultModel': 'm', 'extensions': ['/x/own.ts', self.guard]})

    def test_a_guard_at_an_old_path_is_replaced(self):
        self.settings.write_text(json.dumps({'extensions': ['/opt/dev-platform/current/integrations/pi/seat-guard.mjs',
                                                            '/x/own.ts']}))
        guardrails.pi_guard(self.home, self.release)
        self.assertEqual(json.loads(self.settings.read_text())['extensions'], ['/x/own.ts', self.guard])

    def test_a_home_with_no_pi_agent_folder_gets_no_settings_file(self):
        shutil.rmtree(self.home / '.pi')
        self.assertEqual(guardrails.pi_guard(self.home, self.release), [])
        self.assertFalse((self.home / '.pi').exists())

    def test_settings_that_cannot_be_read_stay_as_they_are(self):
        self.settings.write_text('{"extensions": ')
        notes = guardrails.pi_guard(self.home, self.release)
        self.assertEqual(len(notes), 1)
        self.assertIn('not valid JSON; left alone', notes[0])
        self.assertEqual(self.settings.read_text(), '{"extensions": ')


if __name__ == '__main__':
    unittest.main()
