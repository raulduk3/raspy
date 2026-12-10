"""A release install (<root>/releases/<name> and a link <root>/current): the paths that ai-guardrails writes into a
home name <root>/current, not the folder of one release. A checkout keeps its own path."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'lib'))
from raspy_rules import paths  # noqa: E402

SHOW = ('from raspy_rules import guardrails as g; print(g.PLUGIN); print(g.raspy_home()); '
        'print(g.RELEASES); print(g._ours(str(g.RELEASES) + "/old/plugins/rules/hooks/git"))')


class StableHome(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)

    def install(self, name='abc'):
        """A scratch release install that holds a copy of the plugin rules."""
        release = self.tmp / 'root/releases' / name
        shutil.copytree(ROOT, release / 'plugins/rules', ignore=shutil.ignore_patterns('tests', '__pycache__'))
        current = self.tmp / 'root/current'
        if current.is_symlink():
            current.unlink()
        current.symlink_to(release)
        return release, current

    def show(self, lib):
        env = {k: v for k, v in os.environ.items() if k != 'RASPY_HOME'}
        env['PYTHONPATH'] = str(lib)
        done = subprocess.run([sys.executable, '-c', SHOW], env=env, capture_output=True, text=True, check=True)
        return done.stdout.splitlines()

    def test_a_release_install_gives_the_stable_path(self):
        release, current = self.install()
        self.assertEqual(paths.stable_tree(release), current)
        plugin, home, releases, ours = self.show(release / 'plugins/rules/lib')   # the module is found in the release
        self.assertEqual((plugin, home), (str(current / 'plugins/rules'), str(current)))
        self.assertEqual((releases, ours), (str(self.tmp / 'root/releases'), 'True'))

    def test_a_release_that_current_does_not_name_keeps_its_path(self):
        old, _ = self.install('old')
        self.install('new')
        self.assertEqual(paths.stable_tree(old), old)
        self.assertEqual(self.show(old / 'plugins/rules/lib')[0], str(old / 'plugins/rules'))

    def test_a_checkout_keeps_its_own_path(self):
        tree = ROOT.parents[1]
        self.assertEqual(paths.stable_tree(tree), tree)
        plugin, home, releases, _ = self.show(ROOT / 'lib')
        self.assertEqual((plugin, home, releases), (str(ROOT), str(tree), 'None'))

    def test_the_git_hooks_path_of_a_home_names_the_stable_path(self):
        release, current = self.install()
        home = self.tmp / 'home'
        home.mkdir()
        code = ('import sys; from pathlib import Path; from raspy_rules import guardrails as g; '
                'print(g.hooks_setting(Path(sys.argv[1]), None)); print(g.hooks_path(Path(sys.argv[1])))')
        env = {k: v for k, v in os.environ.items() if k not in ('RASPY_HOME', 'GIT_CONFIG_GLOBAL')}
        env.update(PYTHONPATH=str(release / 'plugins/rules/lib'), HOME=str(home), GIT_CONFIG_NOSYSTEM='1')
        done = subprocess.run([sys.executable, '-c', code, str(home)], env=env, capture_output=True, text=True, check=True)
        self.assertEqual(done.stdout.splitlines()[-1], str(current / 'plugins/rules/hooks/git'))


if __name__ == '__main__':
    unittest.main()
