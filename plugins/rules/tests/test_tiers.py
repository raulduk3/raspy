"""The tier of a repository has two sources: the line of the repository in repos.conf, else the line
`Source control tier: N` in AGENTS.md of the repository root, else the default. A refusal that depends on the tier
says the tier, where the tier came from and how the owner changes it. A registry line with a fault gives a message."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
TIERS = ROOT / 'lib/raspy_rules/tiers.py'
GUARD = ROOT / 'hooks/pre-tool-use-guard.sh'
HOOKS = ROOT / 'hooks/git'
TEMPLATE = ROOT.parent / 'raspy-skills/templates/AGENTS.md'
ATTRIBUTION = "git commit -m x -m 'Co-Authored-By: Claude <noreply@anthropic.com>'"


class TierFixture(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='tiers-'))
        self.addCleanup(shutil.rmtree, self.tmp)
        self.home = self.tmp / 'home'
        self.home.mkdir()
        self.conf = self.tmp / 'config/repos.conf'
        self.conf.parent.mkdir()
        self.env = {k: v for k, v in os.environ.items() if k in ('PATH', 'LANG', 'TMPDIR')}
        self.env.update(HOME=str(self.home), GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull,
                        GIT_TERMINAL_PROMPT='0', GIT_AUTHOR_NAME='Test', GIT_AUTHOR_EMAIL='test@example.invalid',
                        GIT_COMMITTER_NAME='Test', GIT_COMMITTER_EMAIL='test@example.invalid',
                        RASPY_REPOS=str(self.conf))
        self.repo = self.tmp / 'repo'
        self.git(self.tmp, 'init', '-q', '-b', 'main', str(self.repo))
        self.git(self.repo, 'commit', '-q', '--allow-empty', '-m', 'test: first')

    def git(self, cwd, *args):
        done = subprocess.run(['git', *args], cwd=cwd, env=self.env, text=True, capture_output=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.strip()

    def agents(self, tier, folder=None):
        """Write the tier line. In the repository of the test, commit it also: a line with no commit has no effect."""
        ((folder or self.repo) / 'AGENTS.md').write_text(
            f'# AGENTS.md\n\nSource control tier: {tier} (the line of this repository in `~/.config/raspy/repos.conf`).\n')
        if folder is None:
            self.commit_agents()

    def commit_agents(self):
        self.git(self.repo, 'add', 'AGENTS.md')
        self.git(self.repo, '-c', 'core.hooksPath=/dev/null', 'commit', '-q', '-m', 'test: tier')

    def tiers(self, *args):
        return subprocess.run([sys.executable, '-I', str(TIERS), *args], env=self.env, text=True, capture_output=True,
                              timeout=30)

    def record(self, target=None):
        done = self.tiers('--json', str(target or self.repo))
        self.assertEqual(done.returncode, 0, done.stderr)
        return json.loads(done.stdout)

    def guard(self, command):
        given = json.dumps({'tool_name': 'Bash', 'tool_input': {'command': command}, 'cwd': str(self.repo)})
        return subprocess.run([str(GUARD)], input=given, env=self.env, text=True, capture_output=True, timeout=60)


class TierSources(TierFixture):
    def test_with_no_line_a_checkout_is_tier_3_by_default(self):
        record = self.record()
        self.assertEqual((record['tier'], record['source']), ('3', 'default'))

    def test_a_folder_with_no_git_is_tier_0_and_its_agents_file_gives_no_tier(self):
        plain = self.tmp / 'plain'
        plain.mkdir()
        self.agents(1, plain)
        record = self.record(plain)
        self.assertEqual((record['tier'], record['source']), ('0', 'default'))

    def test_the_line_in_the_agents_file_gives_the_tier(self):
        self.agents(1)
        record = self.record()
        self.assertEqual((record['tier'], record['source']), ('1', 'AGENTS.md'))
        self.assertEqual(self.tiers('--field', 'tier', str(self.repo)).stdout.strip(), '1')

    def test_the_form_of_the_line_is_the_form_of_the_template_of_new_repo(self):
        line = next(line for line in TEMPLATE.read_text().splitlines() if line.startswith('Source control tier:'))
        (self.repo / 'AGENTS.md').write_text('# Project\n\n' + line.replace('@TIER@', '2') + '\n')
        self.commit_agents()
        self.assertEqual(self.record()['tier'], '2')

    def test_a_line_that_is_not_at_the_start_or_names_no_tier_of_a_checkout_gives_no_tier(self):
        for text in ('The text says: Source control tier: 1\n', 'Source control tier: 0\n', 'Source control tier: 7\n',
                     'Source control tier: 12\n', 'source control tier: 1\n'):
            (self.repo / 'AGENTS.md').write_text(text)
            self.commit_agents()
            self.assertEqual(self.record()['source'], 'default', text)

    def test_the_line_in_the_registry_wins_over_the_agents_file(self):
        self.agents(1)
        self.conf.write_text(f'test/repo {self.repo} local tier=2\n')
        record = self.record()
        self.assertEqual((record['tier'], record['source']), ('2', 'repos.conf'))

    def test_a_line_with_fields_that_no_rule_reads_is_good(self):
        for line, base, tracker in (('tier=2', '', ''), ('main tier=2', 'main', ''), ('owner main tier=2 tracker=github', 'main', 'github'),
                                    ('local tier=2 forge=bare tasks=x slots=3 large=yes spec=docs decisions=x incoming=y new-key=z', '', ''),
                                    ('owner dev tier=2 tracker=side off=tree', 'dev', 'side')):
            self.conf.write_text(f'test/repo {self.repo} {line}\n')
            record = self.record()
            self.assertEqual((record['tier'], record['base'], record['tracker'], record['off'], record['fault']),
                             ('2', base, tracker, '', ''), line)

    def test_the_old_tier_4_counts_as_tier_3_with_no_fault(self):
        self.conf.write_text(f'test/repo {self.repo} tier=4\n')
        record = self.record()
        self.assertEqual((record['tier'], record['source'], record['fault']), ('3', 'repos.conf', ''))

    def test_a_tier_that_does_not_exist_is_a_fault(self):
        self.conf.write_text(f'test/repo {self.repo} tier=9\n')
        record = self.record()
        self.assertEqual((record['tier'], record['source']), ('3', 'fault'))
        self.assertIn('invalid field: tier=9', record['fault'])

    def test_a_linked_worktree_reads_its_own_agents_file(self):
        self.agents(1)
        linked = self.tmp / 'linked'
        self.git(self.repo, 'worktree', 'add', '-q', '-b', 'feat/x', str(linked))
        self.assertEqual(self.record(linked)['tier'], '1')

    def test_a_line_with_a_fault_that_names_the_repository_gives_a_message_and_the_default(self):
        self.agents(1)
        for line in (f'test/repo {self.repo} tier=9', f'repo {self.repo} tier=2', f'test/repo {self.repo}/ with space'):
            self.conf.write_text(f'test/other {self.tmp}/other tier=8\n{line}\n')
            done = self.tiers('--json', str(self.repo))
            self.assertEqual(done.returncode, 0)
            record = json.loads(done.stdout)
            self.assertEqual((record['tier'], record['source']), ('3', 'fault'), line)
            self.assertIn(f'{self.conf}:2: ', record['fault'])
            self.assertIn(f'tiers: {self.conf}:2: ', done.stderr)
        self.conf.write_text('test/repo ~/none tier=9\n')
        self.assertEqual(self.record('test/repo')['source'], 'fault')

    def test_a_line_with_a_fault_for_a_different_repository_has_no_effect_but_a_message(self):
        self.agents(1)
        for line in ('this is no line', f'test/other {self.tmp}/other tier=9'):
            self.conf.write_text(line + '\n')
            done = self.tiers('--json', str(self.repo))
            record = json.loads(done.stdout)
            self.assertEqual((record['tier'], record['source']), ('1', 'AGENTS.md'), line)
            self.assertIn(f'tiers: {self.conf}:1: ', done.stderr)

    def test_a_line_with_no_commit_has_no_effect(self):
        (self.repo / 'AGENTS.md').write_text('Source control tier: 1\n')
        self.assertEqual(self.record()['source'], 'default')
        self.git(self.repo, 'add', 'AGENTS.md')
        self.assertEqual(self.record()['source'], 'default')
        self.commit_agents()
        (self.repo / 'AGENTS.md').write_text('Source control tier: 4\n')
        self.assertEqual(self.record()['tier'], '1')
        (self.repo / 'AGENTS.md').unlink()
        self.assertEqual(self.record()['tier'], '1')

    def test_the_advice_for_a_folder_with_no_git_is_a_line_of_the_registry(self):
        plain = self.tmp / 'plain'
        plain.mkdir()
        note = self.tiers('--field', 'note', str(plain)).stdout
        self.assertIn('This folder is tier 0 (the default for a folder with no Git', note)
        self.assertIn(f'`me/project {plain} tier=1` in {self.conf}', note)
        self.assertNotIn('AGENTS.md', note)
        self.conf.write_text(f'me/project {plain} tier=1\n')
        self.assertEqual(self.record(plain)['tier'], '1')

    def test_a_good_line_of_the_repository_holds_beside_a_line_with_a_fault(self):
        self.conf.write_text(f'this is no line\ntest/repo {self.repo} local tier=1\n')
        record = self.record()
        self.assertEqual((record['tier'], record['source']), ('1', 'repos.conf'))

    def test_the_note_says_the_tier_its_source_and_how_the_owner_changes_it(self):
        note = self.tiers('--field', 'note', str(self.repo)).stdout.strip()
        self.assertIn('tier 3 (the default: no line in', note)
        self.assertIn('Source control tier: 1', note)
        self.assertIn(f'{self.repo} tier=1', note)
        self.assertIn(str(self.conf), note)
        (self.repo / 'src').mkdir()
        self.assertIn(f'me/project {self.repo} tier=1', self.tiers('--field', 'note', str(self.repo / 'src')).stdout)
        self.agents(2)
        self.assertIn('tier 2 (the line `Source control tier` in AGENTS.md', self.tiers('--field', 'note', str(self.repo)).stdout)
        self.conf.write_text(f'test/repo {self.repo} local tier=2\n')
        self.assertIn(f'tier 2 (the line of test/repo in {self.conf})', self.tiers('--field', 'note', str(self.repo)).stdout)


class TierInRefusals(TierFixture):
    def test_the_agents_file_changes_what_the_guard_refuses(self):
        self.assertEqual(self.guard('git push').returncode, 2)
        self.assertEqual(self.guard(ATTRIBUTION).returncode, 2)
        self.agents(1)
        self.assertEqual(self.guard('git push').returncode, 0)
        self.assertEqual(self.guard('git push origin main').returncode, 0)
        self.assertEqual(self.guard(ATTRIBUTION).returncode, 0)
        self.assertEqual(self.guard('git push --force').returncode, 2)

    def test_each_refusal_of_the_guard_that_depends_on_the_tier_explains_the_tier(self):
        self.git(self.repo, 'checkout', '-q', '-b', 'feat/x')
        for command in ('git push', 'git push origin main', 'git push origin claude/x', ATTRIBUTION):
            done = self.guard(command)
            self.assertEqual(done.returncode, 2, command)
            self.assertIn('tier 3 (the default: no line in', done.stderr, command)
            self.assertIn('Source control tier: 1', done.stderr, command)
            self.assertEqual(len(done.stderr.strip().splitlines()), 1, 'one line: ' + done.stderr)
        self.git(self.repo, 'checkout', '-q', 'main')
        self.assertIn('tier 3 (the default', self.guard('git merge feat/x').stderr)

    def test_at_tier_1_the_refusal_does_not_advise_tier_1(self):
        self.agents(1)
        self.git(self.repo, 'branch', 'feat/x')
        for command, part in (('git push origin develop', 'git push to develop is refused'),
                              ('git merge feat/x', 'use git merge --ff-only')):
            done = self.guard(command)
            self.assertEqual(done.returncode, 2, command)
            self.assertIn(part, done.stderr)
            self.assertIn('tier 1 (the line `Source control tier` in AGENTS.md', done.stderr)
            self.assertNotIn('Source control tier: 1`', done.stderr)

    def test_with_a_fault_the_refusal_says_to_correct_the_line_first(self):
        self.conf.write_text(f'test/repo {self.repo} tier=9\n')
        done = self.guard('git push')
        self.assertIn('The owner corrects that line first', done.stderr)
        self.assertIn(f'me/project {self.repo} tier=1', done.stderr)
        self.assertNotIn('Source control tier: 1`', done.stderr)

    def test_a_refusal_that_no_tier_changes_has_no_tier_text(self):
        done = self.guard('git push --force')
        self.assertEqual(done.returncode, 2)
        self.assertNotIn('tier', done.stderr)

    def test_a_fault_of_the_registry_is_in_the_refusal(self):
        self.conf.write_text('this is no line\n')
        done = self.guard('git push')
        self.assertEqual(done.returncode, 2)
        self.assertIn(f'{self.conf}:1: expected owner/repo', done.stderr)

    def test_the_git_hooks_explain_the_tier(self):
        remote = self.tmp / 'remote.git'
        self.git(self.tmp, 'init', '-q', '--bare', '-b', 'main', str(remote))
        self.git(self.repo, 'remote', 'add', 'origin', str(remote))
        self.git(self.repo, 'config', 'core.hooksPath', str(HOOKS))
        push = subprocess.run(['git', 'push', 'origin', 'main'], cwd=self.repo, env=self.env, text=True,
                              capture_output=True, timeout=60)
        self.assertNotEqual(push.returncode, 0)
        self.assertIn('raspy pre-push: push to main is refused at tier 3', push.stderr)
        self.assertIn('tier 3 (the default: no line in', push.stderr)
        commit = subprocess.run(['git', 'commit', '--allow-empty', '-m', 'x', '-m', 'Co-Authored-By: Claude <noreply@anthropic.com>'],
                                cwd=self.repo, env=self.env, text=True, capture_output=True, timeout=60)
        self.assertNotEqual(commit.returncode, 0)
        self.assertIn('tier 3 (the default: no line in', commit.stderr)
        self.agents(1)
        self.git(self.repo, 'push', '-q', 'origin', 'main')


if __name__ == '__main__':
    unittest.main()
