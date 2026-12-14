"""One hook owner on each machine (SRS-SK-50): the hooks of a plugin stop where the settings own the hooks.

Claude Code runs a hook of a settings file and the same hook of a plugin two times. A machine whose settings hold the
hooks of raspy sets RASPY_HOOKS=settings in their `env` part; each hook of a plugin then exits with 0 and does nothing.
"""
import json
import os
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
GUARD = '[ "${RASPY_HOOKS:-}" = settings ] || '


def plugin_hooks():
    """(file, event, command) for each hook of each plugin beside this plugin."""
    out = []
    for path in sorted(ROOT.parent.glob('*/hooks/hooks.json')):
        for event, groups in json.loads(path.read_text())['hooks'].items():
            for group in groups:
                out += [(path, event, hook['command']) for hook in group['hooks']]
    return out


def run(command, **env):
    base = {k: v for k, v in os.environ.items() if k != 'RASPY_HOOKS'}
    return subprocess.run(['sh', '-c', command], env={**base, **env}, input='{}', capture_output=True, text=True,
                          timeout=30)


class HookOwner(unittest.TestCase):
    def test_each_hook_of_each_plugin_starts_with_the_check(self):
        hooks = plugin_hooks()
        self.assertGreaterEqual(len(hooks), 12)
        for path, event, command in hooks:
            with self.subTest(file=str(path.relative_to(ROOT.parent)), event=event):
                self.assertTrue(command.startswith(GUARD), command)

    def test_with_the_variable_each_hook_exits_with_0_and_does_nothing(self):
        for path, event, command in plugin_hooks():
            with self.subTest(file=str(path.relative_to(ROOT.parent)), event=event):
                done = run(command, RASPY_HOOKS='settings', CLAUDE_PLUGIN_ROOT='/nonexistent/plugin')
                self.assertEqual((done.returncode, done.stdout, done.stderr), (0, '', ''))

    def test_without_the_variable_the_check_lets_the_hook_run(self):
        self.assertEqual(run(GUARD + 'exit 7').returncode, 7)
        self.assertEqual(run(GUARD + 'exit 7', RASPY_HOOKS='plugin').returncode, 7)
        self.assertEqual(run(GUARD + 'exit 7', RASPY_HOOKS='settings').returncode, 0)

    def test_the_hooks_of_the_settings_set_the_variable_and_always_run(self):
        data = json.loads((ROOT / 'hooks/claude-settings.hooks.json').read_text())
        self.assertEqual(data['env'], {'RASPY_HOOKS': 'settings'})
        for groups in data['hooks'].values():
            for group in groups:
                for hook in group['hooks']:
                    self.assertNotIn('RASPY_HOOKS', hook['command'])


if __name__ == '__main__':
    unittest.main()
