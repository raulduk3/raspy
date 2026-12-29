"""The owner acts of the loop command in the guard: the client asks the owner, or the guard refuses.

A real repository with a goal branch, a temporary repos.conf, and a stand-in for the loop command that
gives the state of the goal.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import unittest.mock

ROOT = Path(__file__).resolve().parents[1]
GUARD = ROOT / 'hooks/pre-tool-use-guard.sh'
FILES = ROOT / 'hooks/guard_files.py'
sys.path.insert(0, str(ROOT / 'lib/raspy_rules'))
import approval  # noqa: E402


class OwnerActs(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='owner-'))
        self.addCleanup(shutil.rmtree, self.tmp)
        self.home = self.tmp / 'home'
        self.home.mkdir()
        self.bin = self.tmp / 'bin'
        self.bin.mkdir()
        self.repo = self.tmp / 'repo'
        self.env = {k: v for k, v in os.environ.items() if k in ('LANG', 'TMPDIR', 'RASPY_HOME')}
        self.env.update(HOME=str(self.home), PATH=f"{self.bin}{os.pathsep}{os.environ['PATH']}",
                        GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull,
                        GIT_AUTHOR_NAME='Test', GIT_AUTHOR_EMAIL='test@example.invalid',
                        GIT_COMMITTER_NAME='Test', GIT_COMMITTER_EMAIL='test@example.invalid',
                        RASPY_REPOS=str(self.tmp / 'repos.conf'), CLAUDE_PROJECT_DIR=str(self.repo))
        self.git(self.tmp, 'init', '-q', '-b', 'main', str(self.repo))
        (self.repo / 'file').write_text('x\n')
        self.git(self.repo, 'add', '.')
        self.git(self.repo, 'commit', '-qm', 'test: first')
        self.git(self.repo, 'branch', 'feat/goal')
        self.tip = subprocess.run(['git', '-C', str(self.repo), 'rev-parse', 'feat/goal'], env=self.env,
                                  capture_output=True, text=True).stdout.strip()
        self.tier(2)
        self.goal('feat/goal')

    def git(self, cwd, *args):
        done = subprocess.run(['git', *args], cwd=cwd, env=self.env, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)

    def tier(self, tier):
        (self.tmp / 'repos.conf').write_text(f'test/repo\t{self.repo}\towner\tmain\ttier={tier}\n')

    def goal(self, branch):
        """The stand-in for the loop command: its verb `state` prints the state of the goal."""
        state = json.dumps({'repo': 'test/repo', 'rig': branch, 'base': 'main', 'ahead': '3'})
        script = self.bin / 'raspy-implement'
        script.write_text(f"#!/bin/sh\n[ \"$1\" = state ] && printf '%s\\n' '{state}'\n")
        script.chmod(0o755)

    def guard(self, command, mode='default', tool='Bash', **env):
        payload = {'hook_event_name': 'PreToolUse', 'tool_name': tool, 'cwd': str(self.repo),
                   'tool_input': {'command': command}}
        if mode:
            payload['permission_mode'] = mode
        run_env = {k: v for k, v in {**self.env, **env}.items() if v is not None}
        return subprocess.run(['bash', str(GUARD)], input=json.dumps(payload), env=run_env, capture_output=True,
                              text=True, timeout=60)

    def records(self):
        folder = self.home / '.local/state/raspy/approvals'
        return [json.loads(p.read_text()) for p in sorted(folder.glob('*.json'))] if folder.is_dir() else []

    def test_the_guard_asks_the_owner_and_writes_one_record(self):
        for mode in ('default', 'acceptEdits', 'auto'):
            with self.subTest(mode=mode):
                shutil.rmtree(self.home / '.local', ignore_errors=True)
                done = self.guard('raspy-implement land test/repo', mode=mode)
                self.assertEqual(done.returncode, 0, done.stderr)
                answer = json.loads(done.stdout)['hookSpecificOutput']
                self.assertEqual(answer['permissionDecision'], 'ask')
                self.assertIn('Land feat/goal on main of test/repo: 3 commit(s), tip ' + self.tip[:7],
                              answer['permissionDecisionReason'])
                record, = self.records()
                self.assertEqual((record['verb'], record['repository'], record['tip']), ('land', 'test/repo', self.tip))

    def test_the_terminal_tool_and_the_other_owner_verbs_get_the_question_too(self):
        for command, verb in (('raspy-implement finish test/repo 12', 'finish'),
                              ('raspy-implement close test/repo --merge', 'close'),
                              ('raspy-implement close test/repo --push --ready', 'close')):
            with self.subTest(command=command):
                shutil.rmtree(self.home / '.local', ignore_errors=True)
                done = self.guard(command, tool='mcp__terminal__run_in_terminal')
                self.assertEqual(json.loads(done.stdout)['hookSpecificOutput']['permissionDecision'], 'ask')
                self.assertEqual(self.records()[0]['verb'], verb)

    def test_a_session_that_cannot_ask_is_refused_and_gets_no_record(self):
        cases = ({'mode': 'bypassPermissions'}, {'mode': 'dontAsk'}, {'mode': 'plan'}, {'mode': None},
                 {'tool': 'shell'}, {'CLAUDE_PROJECT_DIR': None})
        for case in cases:
            with self.subTest(case=case):
                done = self.guard('raspy-implement land test/repo', **case)
                self.assertEqual(done.returncode, 2, done.stdout)
                self.assertIn('needs the yes of the owner', done.stderr)
                self.assertEqual(self.records(), [])

    def test_an_owner_act_that_is_not_one_plain_command_is_refused(self):
        for command in ('raspy-implement land test/repo | cat',
                        'cd /tmp && raspy-implement land test/repo',
                        'X=1 raspy-implement land test/repo',
                        'env raspy-implement land test/repo',
                        'bash -c "raspy-implement land test/repo"',
                        "script -qec 'raspy-implement land test/repo' /dev/null",
                        'python3 -c \'import pty; pty.spawn(["raspy-implement", "land", "test/repo"])\'',
                        'bash plugins/implement/skills/implement/scripts/implement.sh finish test/repo',
                        'RASPY_LOOP_APPROVED=1 raspy-implement land test/repo',
                        # The rule is strict: an output redirect and a print of the words are refused too.
                        'raspy-implement land test/repo 2>&1',
                        'echo raspy-implement land test/repo'):
            with self.subTest(command=command):
                done = self.guard(command)
                self.assertEqual(done.returncode, 2, done.stdout)
                self.assertEqual(self.records(), [])

    def test_a_command_that_is_no_owner_act_passes_with_no_question(self):
        for command in ('raspy-implement status test/repo', 'raspy-implement close test/repo',
                        'raspy-implement close test/repo --push', 'raspy-implement fold test/repo 3',
                        'git grep "raspy-implement land" -- docs',
                        'git commit -m "docs: Explain raspy-implement land test/repo"'):
            with self.subTest(command=command):
                done = self.guard(command)
                self.assertEqual((done.returncode, done.stdout), (0, ''), done.stderr)
                self.assertEqual(self.records(), [])

    def test_the_land_of_a_solo_trunk_and_an_act_with_no_goal_get_no_question(self):
        self.tier(1)
        self.assertEqual(self.guard('raspy-implement land test/repo').stdout, '')
        self.tier(2)
        self.goal(None)
        (self.bin / 'raspy-implement').write_text("#!/bin/sh\n[ \"$1\" = state ] && echo '{\"rig\": null}'\n")
        done = self.guard('raspy-implement land test/repo')
        self.assertEqual((done.returncode, done.stdout), (0, ''))
        self.assertEqual(self.records(), [])

    def test_an_act_whose_goal_state_cannot_be_read_is_refused(self):
        (self.bin / 'raspy-implement').write_text('#!/bin/sh\nexit 3\n')
        done = self.guard('raspy-implement land test/repo')
        self.assertEqual(done.returncode, 2)
        self.assertIn('cannot read the state of the goal', done.stderr)

    def test_no_agent_names_the_folder_of_the_records(self):
        folder = self.home / '.local/state/raspy/approvals'
        done = self.guard(f'echo x > {folder}/a.json')
        self.assertEqual(done.returncode, 2)
        self.assertIn('approval records', done.stderr)
        payload = json.dumps({'tool_name': 'Write', 'cwd': str(self.repo), 'tool_input': {'file_path': f'{folder}/a.json'}})
        edit = subprocess.run([sys.executable, '-I', str(FILES)], input=payload, env=self.env, capture_output=True, text=True)
        self.assertEqual(edit.returncode, 2)
        self.assertIn('approval records', edit.stderr)


class Records(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='approval-'))
        self.addCleanup(shutil.rmtree, self.tmp)
        home = unittest.mock.patch.object(Path, 'home', return_value=self.tmp)
        home.start()
        self.addCleanup(home.stop)

    def test_a_record_is_good_for_one_use(self):
        approval.write('land', 'test/repo', 'abc')
        self.assertTrue(approval.take('land', 'test/repo', 'abc'))
        self.assertFalse(approval.take('land', 'test/repo', 'abc'))

    def test_a_record_matches_only_its_verb_its_repository_and_its_tip(self):
        approval.write('land', 'test/repo', 'abc')
        for other in (('finish', 'test/repo', 'abc'), ('land', 'test/other', 'abc'), ('land', 'test/repo', 'abd')):
            self.assertFalse(approval.take(*other))
        self.assertTrue(approval.take('land', 'test/repo', 'abc'))

    def test_a_record_expires_and_is_deleted(self):
        path = approval.write('land', 'test/repo', 'abc', now=1000)
        self.assertFalse(approval.take('land', 'test/repo', 'abc', now=1000 + approval.LIFETIME))
        self.assertFalse(path.exists())

    def test_the_record_and_its_folder_are_for_the_user_only(self):
        path = approval.write('land', 'test/repo', 'abc')
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        self.assertEqual(path.parent.stat().st_mode & 0o777, 0o700)

    def test_the_command_takes_a_record_by_its_exit_code(self):
        approval.write('land', 'test/repo', 'abc')
        command = [sys.executable, '-I', str(ROOT / 'lib/raspy_rules/approval.py'), 'take', 'land', 'test/repo', 'abc']
        env = {**os.environ, 'HOME': str(self.tmp)}
        self.assertEqual(subprocess.run(command, env=env).returncode, 0)
        self.assertEqual(subprocess.run(command, env=env).returncode, 1)


if __name__ == '__main__':
    unittest.main()
