"""A goal whose commits no task folded: close accepts it, and finish closes it after the owner merged it by hand.

A session can commit on the goal branch itself. The loop must then still close the goal, and finish must close a goal
that the owner merged or pushed by hand, also in a repository of pull requests (tracker=github).
"""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

PLUGIN = Path(__file__).resolve().parents[1]
LOOP = PLUGIN / 'skills/implement/scripts/implement.sh'
SCRIPT = shutil.which('script')


class GoalWithoutFold(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='goal-no-fold-'))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.home = self.tmp / 'home'
        (self.home / '.config/raspy').mkdir(parents=True)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(('RASPY_', 'LOOP_', 'GIT_'))}
        self.env.update(HOME=str(self.home), GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1',
                        GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@example.invalid',
                        GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@example.invalid',
                        RASPY_HOME=str(PLUGIN.parents[1]))

    def git(self, *args):
        return subprocess.run(['git', '-C', str(self.repo), *args], env=self.env, check=True,
                              capture_output=True, text=True).stdout.strip()

    def project(self, tracker):
        self.repo = self.tmp / 'proj'
        subprocess.run(['git', 'init', '-q', '-b', 'main', str(self.repo)], env=self.env, check=True)
        (self.repo / 'bin').mkdir()
        (self.repo / 'bin/check').write_text('#!/bin/sh\nexit 0\n')
        (self.repo / 'bin/check').chmod(0o755)
        (self.repo / 'docs/tasks').mkdir(parents=True)
        (self.repo / 'docs/tasks/README.md').write_text('# Tasks\n')
        self.git('add', '-A')
        self.git('commit', '-qm', 'first')
        # A bare repository stands for the forge: the goal branch is cut from origin/main.
        origin = self.tmp / 'origin.git'
        subprocess.run(['git', 'init', '-q', '--bare', '-b', 'main', str(origin)], env=self.env, check=True)
        self.git('remote', 'add', 'origin', str(origin))
        self.git('push', '-q', 'origin', 'main')
        (self.home / '.config/raspy/repos.conf').write_text(
            f'acme/proj {self.repo} owner main tier=2 forge=github tracker={tracker} tasks=md\n')

    def loop(self, *args, terminal=False):
        words = ['bash', str(LOOP), *args]
        if terminal:
            words = [SCRIPT, '-qec', ' '.join(words), '/dev/null']
        return subprocess.run(words, env=self.env, capture_output=True, text=True, stdin=subprocess.DEVNULL, cwd=self.repo)

    def start_with_a_commit(self):
        started = self.loop('start', 'acme/proj', 'feat/one-change')
        self.assertEqual(started.returncode, 0, started.stderr)
        worktree = self.repo / '.claude/worktrees/rig-feat-one-change'
        (worktree / 'change.txt').write_text('x\n')
        subprocess.run(['git', '-C', str(worktree), 'add', 'change.txt'], env=self.env, check=True)
        subprocess.run(['git', '-C', str(worktree), 'commit', '-qm', 'feat: Add one change'], env=self.env, check=True)

    def test_close_accepts_a_goal_with_commits_and_no_folded_task(self):
        self.project('files')
        self.start_with_a_commit()
        closed = self.loop('close', 'acme/proj')
        self.assertEqual(closed.returncode, 0, closed.stderr)
        self.assertIn('0 issue(s)', closed.stdout)
        self.assertIn('title: feat: one change', closed.stdout)
        ledger = self.home / '.local/state/raspy/loop/acme__proj/feat__one-change/pr.md'
        self.assertIn('- feat: Add one change', ledger.read_text())

    def test_close_refuses_a_goal_with_no_commit(self):
        self.project('files')
        self.assertEqual(self.loop('start', 'acme/proj', 'feat/one-change').returncode, 0)
        closed = self.loop('close', 'acme/proj')
        self.assertEqual(closed.returncode, 3)
        self.assertIn('no commit ahead of main', closed.stderr)

    @unittest.skipIf(SCRIPT is None, 'the command script is absent: no terminal for the owner verb')
    def test_finish_closes_a_goal_of_a_repository_of_pull_requests_that_the_base_holds(self):
        # The goal starts with task files (start of a repository of pull requests asks GitHub for its plan), and
        # the repository then keeps its tasks as GitHub issues: finish runs in that mode.
        self.project('files')
        self.start_with_a_commit()
        conf = self.home / '.config/raspy/repos.conf'
        conf.write_text(conf.read_text().replace('tracker=files', 'tracker=github'))
        refused = self.loop('finish', 'acme/proj', terminal=True)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn('is not merged into main', refused.stdout + refused.stderr)
        self.git('merge', '-q', '--ff-only', 'feat/one-change')
        finished = self.loop('finish', 'acme/proj', terminal=True)
        self.assertEqual(finished.returncode, 0, finished.stdout + finished.stderr)
        self.assertIn('rig branch feat/one-change closed: already in main', finished.stdout)
        self.assertFalse((self.repo / '.claude/worktrees/rig-feat-one-change').exists())
        self.assertEqual(self.git('branch', '--list', 'feat/one-change'), '')


if __name__ == '__main__':
    unittest.main()
