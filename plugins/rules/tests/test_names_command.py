"""The command raspy-names: the move of the folders of the tools from the older name to the name raspy."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'lib'))
from raspy_rules import paths  # noqa: E402


class NamesCommand(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.home, self.system, self.repo = self.tmp / 'home', self.tmp / 'etc', self.tmp / 'repo'
        for folder, file in ((self.home / '.config/dev-platform', 'repos.conf'), (self.home / '.local/state/dev-platform', 'state'),
                             (self.system / 'dev-platform', 'owner'), (self.repo / '.git/dev-platform', 'mark')):
            folder.mkdir(parents=True)
            (folder / file).write_text('text\n')
        (self.home / '.config/dev-platform/repos.conf').write_text(f'# the registry\nacme/repo {self.repo} local main\n')
        self.env = {k: v for k, v in os.environ.items() if k not in ('RASPY_REPOS', 'DEV_PLATFORM_REPOS')}

    def run_command(self, *args):
        return subprocess.run([sys.executable, '-I', str(ROOT / 'bin/raspy-names'), '--home', str(self.home),
                               '--system', str(self.system), *args], env=self.env, capture_output=True, text=True)

    def folders(self):
        return [self.system, self.repo / '.git', self.home / '.local/state', self.home / '.config']

    def test_with_no_option_the_command_changes_nothing(self):
        done = self.run_command()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.count('to move to'), 4)
        self.assertIn('4 folder(s) to move. Nothing changed.', done.stdout)
        for folder in self.folders():
            self.assertTrue((folder / 'dev-platform').is_dir() and not (folder / 'dev-platform').is_symlink())
            self.assertFalse((folder / 'raspy').exists())

    def test_apply_moves_each_folder_and_leaves_a_link_and_a_second_run_changes_nothing(self):
        done = self.run_command('--apply')
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.count('moved to'), 4)
        for folder in self.folders():
            self.assertTrue((folder / 'raspy').is_dir() and not (folder / 'raspy').is_symlink())
            self.assertTrue((folder / 'dev-platform').is_symlink())
        self.assertEqual((self.home / '.config/dev-platform/repos.conf').read_text(), (self.home / '.config/raspy/repos.conf').read_text())
        self.assertEqual(paths.settings(self.home), self.home / '.config/raspy')
        self.assertEqual(paths.state(self.home), self.home / '.local/state/raspy')
        before = sorted(str(p) for p in self.tmp.rglob('*'))
        again = self.run_command('--apply')
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertEqual(again.stdout.count(': done'), 4)
        self.assertNotIn('moved', again.stdout)
        self.assertEqual(sorted(str(p) for p in self.tmp.rglob('*')), before)

    def test_a_folder_with_the_two_names_is_not_changed(self):
        (self.home / '.config/raspy').mkdir()
        done = self.run_command('--apply')
        self.assertEqual(done.returncode, 1)
        self.assertIn('join the two folders by hand', done.stdout)
        self.assertTrue((self.home / '.config/dev-platform/repos.conf').is_file())
        self.assertFalse((self.home / '.config/dev-platform').is_symlink())
        self.assertEqual(list((self.home / '.config/raspy').iterdir()), [])
        self.assertTrue((self.home / '.local/state/raspy/state').is_file())   # the other folders moved

    def test_a_new_name_that_is_a_link_to_the_older_folder_is_moved_also(self):
        for folder in self.folders():
            (folder / 'raspy').symlink_to('dev-platform')
        self.assertEqual(paths.settings(self.home), self.home / '.config/raspy')   # each reader uses the new name now
        shown = self.run_command()
        self.assertEqual(shown.returncode, 0, shown.stderr)
        self.assertEqual(shown.stdout.count('which is now a link to it'), 4)
        self.assertIn('4 folder(s) to move. Nothing changed.', shown.stdout)
        for folder in self.folders():
            self.assertTrue((folder / 'raspy').is_symlink() and not (folder / 'dev-platform').is_symlink())
        done = self.run_command('--apply')
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.count('moved to'), 4)
        for folder in self.folders():
            self.assertTrue((folder / 'raspy').is_dir() and not (folder / 'raspy').is_symlink())
            self.assertTrue((folder / 'dev-platform').is_symlink())
        self.assertTrue((self.home / '.config/dev-platform/repos.conf').is_file())
        again = self.run_command('--apply')
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertEqual(again.stdout.count(': done'), 4)

    def test_a_machine_with_no_older_folder_has_no_step(self):

        empty = self.tmp / 'empty'
        empty.mkdir()
        done = subprocess.run([sys.executable, '-I', str(ROOT / 'bin/raspy-names'), '--home', str(empty), '--system', str(empty),
                               '--apply'], env=self.env, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.count('absent; no step'), 3)
        self.assertEqual(list(empty.iterdir()), [])


if __name__ == '__main__':
    unittest.main()
