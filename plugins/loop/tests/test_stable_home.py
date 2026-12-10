"""loop.sh in a release install (<root>/releases/<name> and a link <root>/current) names the plugin rules by the stable
path <root>/current, which it writes into settings files and briefs. A checkout keeps its own path."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

LOOP = Path(__file__).resolve().parents[1] / 'skills/loop/scripts/loop.sh'
# A stand-in for tiers.py of the plugin rules: it prints the path that the loop gave it.
TIERS = 'import sys\nprint(sys.argv[0])\n'


class StableHome(unittest.TestCase):
    def tree(self, base):
        (base / 'plugins/loop/skills/loop/scripts').mkdir(parents=True)
        shutil.copy(LOOP, base / 'plugins/loop/skills/loop/scripts/loop.sh')
        (base / 'plugins/rules/lib/raspy_rules').mkdir(parents=True)
        (base / 'plugins/rules/lib/raspy_rules/tiers.py').write_text(TIERS)
        return base

    def tiers_path(self, script):
        env = {k: v for k, v in os.environ.items() if k != 'RASPY_HOME'}
        done = subprocess.run(['bash', str(script), 'tier', 'acme/product'], env=env, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.strip()

    def test_a_release_install_gives_the_stable_path_and_a_checkout_its_own(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / 'root'
            release = self.tree(root / 'releases/abc')
            (root / 'current').symlink_to(release)
            wanted = str(root / 'current/plugins/rules/lib/raspy_rules/tiers.py')
            self.assertEqual(self.tiers_path(root / 'current/plugins/loop/skills/loop/scripts/loop.sh'), wanted)
            self.assertEqual(self.tiers_path(release / 'plugins/loop/skills/loop/scripts/loop.sh'), wanted)
            other = self.tree(root / 'releases/old')   # a release that current does not name keeps its path
            self.assertEqual(self.tiers_path(other / 'plugins/loop/skills/loop/scripts/loop.sh'),
                             str(other / 'plugins/rules/lib/raspy_rules/tiers.py'))
            checkout = self.tree(Path(tmp) / 'checkout')
            self.assertEqual(self.tiers_path(checkout / 'plugins/loop/skills/loop/scripts/loop.sh'),
                             str(checkout / 'plugins/rules/lib/raspy_rules/tiers.py'))


if __name__ == '__main__':
    unittest.main()
