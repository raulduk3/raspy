"""The commands with the prefix raspy- had the prefix dev- before. For one release each older name is a link."""
from pathlib import Path
import re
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


class NoNewNameWithDev(unittest.TestCase):
    """The names of the tools start with raspy. A word with dev- or DEV_ is an older name that a fallback reads for one
    release, or one of the fixture words below. A new word of that form is a fault."""
    OLDER_WORDS = {'dev-platform', 'dev-platform-naming', 'dev-platform-jev', 'dev-platform-binding', 'dev-platform-perplexity',
                   'dev-spec', 'dev-loop', 'dev-forge', 'dev-project', 'dev-private', 'dev-loop-tidy', 'dev-workspace', 'dev-server'}
    FIXTURE_WORDS = {'dev-root', 'dev-acme-app'}
    OLDER_VARIABLES = ('DEV_PLATFORM', 'DEV_SESSION_', 'DEV_FORGE_', 'DEV_LOOP_LAND', 'DEV_LOOP_TIDY_UNIT', 'DEV_WORKSPACE')
    CONSTANTS = {'DEV_ROOT', 'DEV_NULL'}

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

    def test_no_tracked_file_holds_a_new_word_with_the_older_prefix(self):
        word = re.compile(r'(?<![A-Za-z0-9_/.-])dev-[a-z][a-z0-9]*(?:-[a-z][a-z0-9]*)*')
        variable = re.compile(r'(?<![A-Za-z0-9_])DEV_[A-Z][A-Z_]*')
        new = set()
        for name, text in self.tracked_text():
            new |= {(name, w) for w in set(word.findall(text)) - self.OLDER_WORDS - self.FIXTURE_WORDS}
            new |= {(name, v) for v in set(variable.findall(text)) - self.CONSTANTS if not v.startswith(self.OLDER_VARIABLES)}
        self.assertEqual(sorted(new), [], 'a name of the tools starts with raspy- or RASPY_')

    def test_no_command_file_has_the_older_prefix(self):
        for name, _ in self.tracked_text():
            self.assertFalse(Path(name).name.startswith('dev-'), name)


if __name__ == '__main__':
    unittest.main()
