"""The role names of a machine: one reader (raspy_rules.roles) for ai-guardrails and the plugin sessions."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'lib'))
from raspy_rules import roles  # noqa: E402


class Roles(unittest.TestCase):
    def setUp(self):
        self.home = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.home)

    def write(self, data):
        path = roles.roles_file(self.home)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data if isinstance(data, str) else json.dumps(data))

    def test_with_no_file_the_generic_names_stay(self):
        self.assertEqual(roles.role_names(self.home), {'assistant': 'assistant', 'engineer': 'engineer', 'ops': 'ops'})
        self.write('not json')
        self.assertEqual(roles.role_names(self.home)['ops'], 'ops')

    def test_the_file_gives_the_names_and_a_bad_entry_is_left_out(self):
        self.write({'engineer': 'builder', 'ops': 'Bad Name', 'assistant': 'helper', 'x': 'y'})
        self.assertEqual(roles.role_names(self.home), {'assistant': 'helper', 'engineer': 'builder', 'ops': 'ops'})
        self.assertEqual(roles.role_of('builder', self.home), 'engineer')
        self.assertEqual(roles.role_of('helper', self.home), 'assistant')
        self.assertIsNone(roles.role_of('engineer', self.home))

    def test_a_shell_command_reads_a_role_name(self):
        self.write({'engineer': 'builder'})
        env = dict(os.environ, HOME=str(self.home))
        script = ROOT / 'lib/raspy_rules/roles.py'
        done = subprocess.run([sys.executable, '-I', str(script), 'engineer'], env=env, capture_output=True, text=True)
        self.assertEqual((done.returncode, done.stdout), (0, 'builder\n'))
        self.assertEqual(subprocess.run([sys.executable, '-I', str(script), 'other'], env=env, capture_output=True).returncode, 2)

    def test_the_role_choice_of_ai_guardrails_is_the_name_of_the_machine(self):
        self.write({'assistant': 'helper'})
        env = dict(os.environ, HOME=str(self.home), RASPY_MACHINE_HOME=str(self.home / 'none'))
        run = subprocess.run([str(ROOT / 'bin/ai-guardrails'), 'status', '--role', 'helper'], env=env,
                             capture_output=True, text=True)
        self.assertNotIn('invalid choice', run.stderr)
        self.assertIn('no release of a machine layer', run.stderr)
        run = subprocess.run([str(ROOT / 'bin/ai-guardrails'), 'status', '--role', 'assistant'], env=env,
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 2)
        self.assertIn('invalid choice', run.stderr)


if __name__ == '__main__':
    unittest.main()
