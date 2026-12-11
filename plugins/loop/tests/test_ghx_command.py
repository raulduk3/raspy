"""ghx is a command of the plugin: bin/ghx runs skills/loop/scripts/ghx, also through a link."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class GhxCommand(unittest.TestCase):
    def test_the_command_runs_the_script_of_the_skill_through_a_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            link = Path(tmp) / 'ghx'
            link.symlink_to(ROOT / 'bin/ghx')
            conf = Path(tmp) / 'repos.conf'
            conf.write_text('acme/local /srv/local local main\n')
            env = dict(os.environ, HOME=tmp, DEV_PLATFORM_REPOS=str(conf), DEV_PLATFORM_BRIEF=str(Path(tmp) / 'none'))
            owner_act = subprocess.run([str(link), 'acme/local', 'pr', 'merge', '1'], env=env, capture_output=True, text=True)
            self.assertEqual(owner_act.returncode, 3)
            self.assertIn("ghx: requested operation is an owner's act; refused", owner_act.stderr)
            override = subprocess.run([str(link), 'acme/local', 'issue', 'list', '--repo', 'x/y'], env=env,
                                      capture_output=True, text=True)
            self.assertIn('ghx: repository/host override refused', override.stderr)
            self.assertTrue(os.access(ROOT / 'bin/ghx', os.X_OK))


if __name__ == '__main__':
    unittest.main()
