"""The hygiene check of the template: what it refuses in a repository that new-repo made, and what it permits."""
import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('template_hygiene', ROOT / 'templates/scripts/checks/hygiene.py')
hygiene = importlib.util.module_from_spec(spec)
sys.modules['template_hygiene'] = hygiene
spec.loader.exec_module(hygiene)

TRAILER = 'feat(repo): add the thing\n\nThe body.\n\nCo-Authored-By: Claude <noreply@anthropic.com>\n'
GENERATED = 'feat(repo): add the thing\n\nGenerated with [Claude Code](https://claude.com/claude-code)\n'


def diff(path, line):
    return f'diff --git a/{path} b/{path}\n--- a/{path}\n+++ b/{path}\n@@ -0,0 +1 @@\n+{line}\n'


class Messages(unittest.TestCase):
    def codes(self, message, **options):
        return [finding.code for finding in hygiene.check_message('abcdef0', message, **options)]

    def test_tier_3_refuses_tool_attribution(self):
        self.assertEqual(self.codes(TRAILER), ['trailer-attribution'])
        self.assertEqual(self.codes(TRAILER, tier=3), ['trailer-attribution'])
        self.assertEqual(self.codes(GENERATED, tier=3), ['trailer-attribution'])

    def test_the_other_tiers_permit_tool_attribution(self):
        for tier in (1, 2, 4):
            with self.subTest(tier=tier):
                self.assertEqual(self.codes(TRAILER, tier=tier), [])
                self.assertEqual(self.codes(GENERATED, tier=tier), [])

    def test_a_permitted_word_passes_in_a_message_and_attribution_does_not(self):
        message = 'feat(api): call the claude endpoint'
        self.assertEqual(self.codes(message), ['forbidden-token'])
        self.assertEqual(self.codes(message, allowed={'claude'}), [])
        self.assertEqual(self.codes(TRAILER, allowed={'claude'}), ['trailer-attribution'])


class Lines(unittest.TestCase):
    def codes(self, text, **options):
        return [finding.code for finding in hygiene.check_diff(text, **options)[0]]

    def test_an_issue_file_can_use_the_words_of_the_work(self):
        self.assertEqual(self.codes(diff('docs/tasks/1-first.md', 'Give the issue to one subagent of Claude.')), [])

    def test_source_still_refuses_the_words(self):
        self.assertEqual(self.codes(diff('src/client.py', 'client = Claude()')), ['forbidden-token'])
        self.assertEqual(self.codes(diff('docs/guide.md', 'Start a subagent.')), ['forbidden-token'])

    def test_a_permitted_word_passes_in_source(self):
        self.assertEqual(self.codes(diff('src/client.py', 'client = Claude()'), allowed={'claude'}), [])
        self.assertEqual(self.codes(diff('src/client.py', 'client = Codex()'), allowed={'claude'}), ['forbidden-token'])


class Repository(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.env = {'PATH': '/usr/bin:/bin', 'HOME': tmp.name, 'GIT_CONFIG_GLOBAL': '/dev/null', 'GIT_CONFIG_NOSYSTEM': '1',
                    'GIT_AUTHOR_NAME': 't', 'GIT_AUTHOR_EMAIL': 't@example.com',
                    'GIT_COMMITTER_NAME': 't', 'GIT_COMMITTER_EMAIL': 't@example.com'}
        self.git('init', '-q', '-b', 'develop')
        self.commit('README.md', 'A project.', 'chore(repo): start')

    def git(self, *args):
        return subprocess.run(['git', *args], cwd=self.repo, env=self.env, capture_output=True, text=True, check=True).stdout

    def commit(self, path, text, subject):
        (self.repo / path).parent.mkdir(parents=True, exist_ok=True)
        (self.repo / path).write_text(text + '\n')
        self.git('add', '-A')
        self.git('commit', '-q', '-m', subject)

    def test_the_tier_comes_from_the_line_in_agents_md_and_is_3_with_no_line(self):
        self.assertEqual(hygiene.tier_of(self.repo), 3)
        (self.repo / 'AGENTS.md').write_text('# Rules\n\nSource control tier: 2 (a line). Read the tier.\n')
        self.assertEqual(hygiene.tier_of(self.repo), 2)
        (self.repo / 'AGENTS.md').write_text('Source control tier: 0 (no tier of a checkout).\n')
        self.assertEqual(hygiene.tier_of(self.repo), 3)

    def test_the_subject_of_a_paused_commit_passes(self):
        playbook = (ROOT.parent / 'method/skills/raspy/playbooks/pause-safely.md').read_text()
        self.assertNotIn('`wip:`', playbook)
        self.assertIn('`chore(wip): ', playbook)
        self.assertEqual(hygiene.check_message('abcdef0', 'chore(wip): Pause the count of words'), [])

    def test_the_allow_file_gives_the_permitted_words(self):
        self.assertEqual(hygiene.allowed_tokens(self.repo), frozenset())
        (self.repo / '.hygiene-allow').write_text('# The product calls this API.\nclaude\n\nnot-a-word\n')
        self.assertEqual(hygiene.allowed_tokens(self.repo), frozenset({'claude'}))

    def test_a_goal_branch_with_no_remote_is_checked_from_the_local_base(self):
        """Two commits on a goal branch: the range starts at the base, not at the last commit."""
        self.git('checkout', '-q', '-b', 'feat/thing')
        self.commit('src/a.py', 'a = 1', 'Add the first part')
        self.commit('src/b.py', 'b = 2', 'feat(repo): add the second part')
        result = hygiene.check_hygiene(self.repo)
        self.assertEqual(result['commitsChecked'], 2)
        self.assertEqual([finding['code'] for finding in result['findings']], ['subject-format'])

    def test_on_the_base_with_no_remote_the_last_commit_is_checked(self):
        self.commit('src/a.py', 'a = 1', 'feat(repo): add the first part')
        self.assertEqual(hygiene.check_hygiene(self.repo)['commitsChecked'], 1)

    def test_the_allow_file_and_the_tier_apply_to_a_run(self):
        (self.repo / 'AGENTS.md').write_text('Source control tier: 1 (a line).\n')
        (self.repo / '.hygiene-allow').write_text('claude\n')
        self.git('add', '-A')
        self.git('commit', '-q', '-m', 'docs(repo): add the rules')
        self.git('checkout', '-q', '-b', 'feat/client')
        self.commit('src/client.py', 'client = Claude()', TRAILER)
        self.assertEqual(hygiene.check_hygiene(self.repo)['findings'], [])


if __name__ == '__main__':
    unittest.main()
