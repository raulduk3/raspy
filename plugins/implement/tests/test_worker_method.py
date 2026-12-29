"""The method lines of a worker brief (implement.sh `method`, SRS-LP-62): a worker runs with no person, so the brief names
the file of the playbook to read, chosen by the labels of the task. The loop takes the plugin method from the tree that
holds the loop."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

PLUGINS = Path(__file__).resolve().parents[2]
LOOP = PLUGINS / 'implement/skills/implement/scripts/implement.sh'


class WorkerMethod(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.env = {k: v for k, v in os.environ.items() if k != 'RASPY_HOME'}

    def tree(self, with_method=True):
        """A tree with a copy of the loop script and, optionally, a skill raspy of the plugin method."""
        base = self.tmp / ('with' if with_method else 'without')
        (base / 'plugins/implement/skills/implement/scripts').mkdir(parents=True)
        shutil.copy(LOOP, base / 'plugins/implement/skills/implement/scripts/implement.sh')
        if with_method:
            (base / 'plugins/method/skills/raspy/playbooks').mkdir(parents=True)
            (base / 'plugins/method/skills/raspy/SKILL.md').write_text('---\nname: raspy\n---\n')
        return base

    def method(self, base, labels):
        done = subprocess.run(['bash', str(base / 'plugins/implement/skills/implement/scripts/implement.sh'), 'method', labels],
                              env=self.env, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def test_the_labels_choose_the_playbook_file(self):
        base = self.tree()
        skills = base / 'plugins/method/skills'
        for labels, wanted in (('bug', 'raspy/playbooks/bug-fix.md'), ('enhancement,ui', 'raspy/playbooks/feature.md'),
                               ('refactor', 'raspy/playbooks/refactoring.md'), ('perf', 'raspy/playbooks/perf-issue.md'),
                               ('documentation', 'technical-writing/SKILL.md')):
            with self.subTest(labels=labels):
                text = self.method(base, labels)
                self.assertTrue(text.startswith(f'Method: Read `{skills / wanted}`'), text)
                self.assertIn(f'read `{skills}/<name>/SKILL.md`', text)
                self.assertIn('Do not start a skill by its name', text)

    def test_a_task_with_no_known_label_gets_the_three_playbooks_and_a_spec_task_gets_none(self):
        base = self.tree()
        text = self.method(base, 'area:ui')
        for name in ('feature.md', 'bug-fix.md', 'refactoring.md'):
            self.assertIn(name, text)
        text = self.method(base, 'spec,enhancement')
        self.assertNotIn('playbooks/', text)
        self.assertIn('changes the specification', text)

    def test_with_no_plugin_method_the_brief_gets_no_method_lines(self):
        self.assertEqual(self.method(self.tree(with_method=False), 'bug'), '')

    def test_each_file_that_the_lines_name_exists_in_the_plugin_method(self):
        if not (PLUGINS / 'method/skills/raspy/SKILL.md').is_file():
            self.skipTest('the plugin method is not beside this plugin')
        done = subprocess.run(['bash', str(LOOP), 'method', 'x'], env=self.env, capture_output=True, text=True)
        names = set()
        for labels in ('bug', 'enhancement', 'refactor', 'perf', 'documentation', 'x'):
            text = subprocess.run(['bash', str(LOOP), 'method', labels], env=self.env, capture_output=True, text=True).stdout
            names |= set(re.findall(r'`([^`<]+\.md)`', text))
        self.assertEqual(done.returncode, 0)
        for name in sorted(names):
            path = Path(name) if name.startswith('/') else PLUGINS / 'method/skills/raspy/playbooks' / name
            self.assertTrue(path.is_file(), name)

    def test_the_brief_holds_the_method_lines(self):
        script = LOOP.read_text()
        self.assertIn('method_lines="$(method_text "$labels")"', script)
        brief = script[script.index('cat > "$wt/.worker-brief.md" <<EOF'):]
        self.assertIn('$method_lines', brief[:brief.index('\nEOF\n')])

    def test_the_brief_of_an_issue_names_the_body_only(self):
        """Each GitHub user can add a comment to an issue of a public repository, so a comment is no request."""
        script = LOOP.read_text()
        start = script.index('read_task="Read the body of the issue')
        text = script[start:script.index('\n    fi\n', start)]
        self.assertIn('gh issue view $i --repo $repo\\`', text)
        self.assertIn('Do not\n   read the comments', text)
        self.assertNotIn('--comments', script)


if __name__ == '__main__':
    unittest.main()
