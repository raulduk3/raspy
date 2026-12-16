"""The names of the tools start with raspy. No command, file, variable or folder of the tools has an older name, and no
code reads one. Only a test may hold an older name, to prove that the tools ignore it."""
from pathlib import Path
import re
import subprocess
import sys
import unittest

PLUGINS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PLUGINS / 'rules/lib'))
from raspy_rules import guardrails  # noqa: E402


class CommandNames(unittest.TestCase):
    def test_no_command_has_the_older_prefix(self):
        self.assertEqual(sorted(p.name for p in PLUGINS.glob('*/bin/dev-*')), [])

    def test_a_hook_command_with_the_older_name_is_not_a_hook_of_the_plugins(self):
        self.assertTrue(guardrails._our_hook('python3 -I /opt/raspy/current/plugins/rules/bin/raspy-project brief --hook'))
        self.assertFalse(guardrails._our_hook('python3 -I /opt/raspy/current/plugins/rules/bin/dev-project brief --hook'))


class NoOlderName(unittest.TestCase):
    """A word with dev- or DEV_ is an older name of the tools, or one of the fixture words below."""
    FIXTURE_WORDS = {'dev-root', 'dev-acme-app'}
    CONSTANTS = {'DEV_ROOT', 'DEV_NULL'}
    WORD = re.compile(r'(?<![A-Za-z0-9_/.-])dev-[a-z][a-z0-9]*(?:-[a-z][a-z0-9]*)*')
    VARIABLE = re.compile(r'(?<![A-Za-z0-9_])DEV_[A-Z][A-Z_]*')

    def tracked_text(self):
        root = PLUGINS.parent
        listed = subprocess.run(['git', '-C', str(root), 'ls-files', '-z'], capture_output=True, text=True)
        if listed.returncode != 0:
            self.skipTest('not a Git checkout')
        for name in listed.stdout.split('\0'):
            path = root / name
            if name and path.is_file() and not path.is_symlink():
                try:
                    yield name, path.read_text(encoding='utf-8')
                except UnicodeDecodeError:
                    continue

    def test_no_tracked_file_outside_the_tests_holds_an_older_name(self):
        found = set()
        for name, text in self.tracked_text():
            if '/tests/' in f'/{name}':
                continue
            found |= {(name, w) for w in set(self.WORD.findall(text)) - self.FIXTURE_WORDS}
            found |= {(name, v) for v in set(self.VARIABLE.findall(text)) - self.CONSTANTS}
        self.assertEqual(sorted(found), [], 'a name of the tools starts with raspy- or RASPY_')

    def test_no_tracked_file_has_the_older_prefix(self):
        # Each tracked name, a link included: a link with an older name is an older name too.
        listed = subprocess.run(['git', '-C', str(PLUGINS.parent), 'ls-files', '-z'], capture_output=True, text=True)
        if listed.returncode != 0:
            self.skipTest('not a Git checkout')
        older = [name for name in listed.stdout.split('\0') if name and Path(name).name.startswith('dev-')]
        self.assertEqual(older, [])


if __name__ == '__main__':
    unittest.main()
