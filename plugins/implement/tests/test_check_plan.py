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
HEADING = '## <Task as a verb phrase> (<Issue id>)'


def skeleton():
    return re.search(r'^````markdown\n(.*?)^````$', PLAYBOOK.read_text(), re.S | re.M).group(1)


def filled():
    """The skeleton with two issues, where the second waits for the first, and each placeholder filled."""
    text = skeleton()
    start, end = text.index(HEADING), text.index('## Close the goal')
    issue = text[start:end]
    first = issue.replace(HEADING, '## Read the file (P1)').replace('**Blocked by.** <Issue ids, or None.>', '**Blocked by.** None.')
    second = issue.replace(HEADING, '## Print the count (P2)').replace('**Blocked by.** <Issue ids, or None.>', '**Blocked by.** P1.')
    assert first != issue and 'None.' in first and 'P1.' in second
    return re.sub(r'<[A-Z][^<>]*>', 'A filled text.', text[:start] + first + second + text[end:])


@unittest.skipUnless(shutil.which('node'), 'no node command')
class CheckPlan(unittest.TestCase):
    def check(self, text):
        with tempfile.TemporaryDirectory() as tmp:
            plan = Path(tmp) / 'plan.md'
            plan.write_text(text)
            return subprocess.run(['node', str(SCRIPT), str(plan)], capture_output=True, text=True)

    def assertProblem(self, text, problem):
        result = self.check(text)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn(problem, result.stderr)

    def test_a_plan_that_fills_the_skeleton_passes(self):
        result = self.check(filled())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('2 issues, 0 problems', result.stdout)

    def test_the_empty_skeleton_fails_on_its_placeholders(self):
        self.assertProblem(skeleton(), 'placeholder is not filled')

    def test_an_issue_waits_only_for_an_earlier_issue(self):
        self.assertProblem(filled().replace('**Blocked by.** None.', '**Blocked by.** P2.'), 'P2 is not an earlier issue')

    def test_an_issue_needs_an_acceptance_criterion(self):
        text = re.sub(r'(\*\*Acceptance criteria\.\*\*[^\n]*\n)(\n?- \[ \][^\n]*\n)+', r'\1', filled())
        self.assertProblem(text, 'Acceptance criteria. has no box')

    def test_an_issue_keeps_each_block_in_sequence(self):
        self.assertProblem(filled().replace('**Owner review.**', '**Review.**'), 'blocks are')

    def test_a_checked_box_counts_and_code_in_backticks_is_no_placeholder(self):
        text = filled().replace('- [ ] A filled text.', '- [x] Render `<Button>`.')
        self.assertEqual(self.check(text).returncode, 0)

    def test_the_plan_holds_no_control_of_a_fleet_of_agents(self):
        for path in (PLAYBOOK, SCRIPT):
            with self.subTest(path=path.name):
                self.assertNotRegex(path.read_text(), r'(?i)/goal|\blanes?\b|coordinator|operator|execution playbook|\bticks?\b')


if __name__ == '__main__':
    unittest.main()
