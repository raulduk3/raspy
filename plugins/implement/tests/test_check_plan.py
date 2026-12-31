"""check-plan.mjs and the skeleton of the playbook multi-phase-plan agree: a plan that fills the skeleton passes."""
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[2] / 'method/skills/raspy'
SCRIPT = SKILL / 'scripts/check-plan.mjs'
PLAYBOOK = SKILL / 'playbooks/multi-phase-plan.md'


def skeleton():
    return re.search(r'^````markdown\n(.*?)^````$', PLAYBOOK.read_text(), re.S | re.M).group(1)


def filled(text):
    lanes = '\n'.join(f'- [ ] Lane {n}. A scenario. Save `lane-{n}.png`. Pass when the screen shows the result.'
                      for n in range(3, 11))
    text = text.replace('<Lanes 3 to 10, each a box in the form of lane 2.>', lanes)
    return text.replace('`<swarm workers model>`', '`the implementation tier`')


@unittest.skipUnless(shutil.which('node'), 'no node command')
class CheckPlan(unittest.TestCase):
    def check(self, text):
        with tempfile.TemporaryDirectory() as tmp:
            plan = Path(tmp) / 'plan.md'
            plan.write_text(text)
            return subprocess.run(['node', str(SCRIPT), str(plan)], capture_output=True, text=True)

    def test_a_plan_that_fills_the_skeleton_passes(self):
        result = self.check(filled(skeleton()))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('1 PR sections, 0 problems', result.stdout)

    def test_the_base_of_the_reading_list_can_be_a_branch_other_than_main(self):
        text = filled(skeleton())
        self.assertIn('git show origin/<base>:', text)
        result = self.check(text.replace('git show origin/<base>:', 'git show origin/develop:'))
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_the_empty_skeleton_fails_only_on_its_placeholders(self):
        result = self.check(skeleton())
        self.assertEqual(result.returncode, 1)
        self.assertEqual(len(result.stderr.strip().splitlines()), 2, result.stderr)

    def test_a_plan_with_no_reading_of_the_base_fails(self):
        result = self.check(filled(skeleton()).replace('git show origin/<base>:', 'the documents'))
        self.assertEqual(result.returncode, 1)
        self.assertIn('git show origin/', result.stderr)


if __name__ == '__main__':
    unittest.main()
