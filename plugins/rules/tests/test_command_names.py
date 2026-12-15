"""The commands with the prefix raspy- had the prefix dev- before. For one release each older name is a link."""
from pathlib import Path
import subprocess
import sys
import unittest

PLUGINS = Path(__file__).resolve().parents[2]
COMMANDS = {'loop': ('forge', 'loop'), 'rules': ('private', 'project'), 'spec': ('spec',)}
sys.path.insert(0, str(PLUGINS / 'rules/lib'))
from raspy_rules import guardrails  # noqa: E402


class CommandNames(unittest.TestCase):
    def test_each_older_name_is_a_link_to_the_command(self):
        for plugin, names in COMMANDS.items():
            for name in names:
                with self.subTest(command=name):
                    new, old = PLUGINS / plugin / 'bin' / f'raspy-{name}', PLUGINS / plugin / 'bin' / f'dev-{name}'
                    self.assertTrue(new.is_file() and not new.is_symlink())
                    self.assertTrue(old.is_symlink())
                    self.assertEqual(old.resolve(), new.resolve())

    def test_a_command_runs_by_its_older_name(self):
        for plugin, name in (('rules', 'project'), ('spec', 'spec'), ('loop', 'forge')):
            with self.subTest(command=name):
                done = subprocess.run([str(PLUGINS / plugin / 'bin' / f'dev-{name}'), '--help'], capture_output=True, text=True)
                self.assertEqual(done.returncode, 0, done.stderr)

    def test_a_hook_command_with_the_older_name_is_a_hook_of_the_plugins(self):
        for name in ('raspy-project', 'dev-project'):
            self.assertTrue(guardrails._our_hook(f'python3 -I /opt/raspy/current/plugins/rules/bin/{name} brief --hook'))
        self.assertFalse(guardrails._our_hook('python3 /somewhere/else/bin/dev-project brief'))


if __name__ == '__main__':
    unittest.main()
