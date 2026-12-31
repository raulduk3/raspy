"""Only the owner changes the source control tier. An agent cannot do it with an edit tool, a shell command or a commit,
and a line that is not in a commit has no effect. The owner can commit the line in a terminal."""
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
TRAILER = "git commit --allow-empty -m x -m 'Co-Authored-By: Claude <noreply@anthropic.com>'"
LINE = 'Source control tier: 1'


class Fixture(unittest.TestCase):
    hooks = True

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='tier-guard-')).resolve()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.home = self.tmp / 'home'
        self.conf = self.home / '.config/raspy/repos.conf'
        self.conf.parent.mkdir(parents=True)
        (self.home / '.gitconfig').write_text(
            '[user]\n\tname = Test\n\temail = test@example.invalid\n[init]\n\tdefaultBranch = main\n'
            + (f'[core]\n\thooksPath = {ROOT}/hooks/git\n' if self.hooks else ''))
        self.env = dict(HOME=str(self.home), PATH=os.environ['PATH'], LANG='C.UTF-8', GIT_CONFIG_NOSYSTEM='1',
                        GIT_TERMINAL_PROMPT='0', PYTHONDONTWRITEBYTECODE='1')
        self.repo = self.tmp / 'repo'
        self.shell('git init -q repo && cd repo && git commit -q --allow-empty -m "test: first"', self.tmp)

    def shell(self, command, cwd=None):
        return subprocess.run(['bash', '-c', command], cwd=cwd or self.repo, env=self.env, text=True, capture_output=True,
                              timeout=60)

    def agent(self, command, cwd=None):
        """Run COMMAND below a process with the name of a client, as an agent does. The guard does not see it."""
        return subprocess.run(['claude', '-c', f'bash -c {shlex.quote(command)}; exit $?'], executable=shutil.which('bash'),
                              cwd=cwd or self.repo, env=self.env, text=True, capture_output=True, timeout=60)

    def owner(self, command):
        """Run COMMAND with no agent above it, also when an agent runs this test: the parent of the process ends."""
        status = self.tmp / 'status'
        status.unlink(missing_ok=True)
        script = f'({command}) > {self.tmp}/out 2>&1; echo $? > {status}.new; mv {status}.new {status}'
        subprocess.run([sys.executable, '-c', 'import os, sys\nif os.fork() == 0:\n    os.setsid()\n    if os.fork() == 0:\n'
                        '        while os.getppid() != 1 and os.path.exists("/proc/%d/cmdline" % os.getppid()) and '
                        'b"os.setsid" in open("/proc/%d/cmdline" % os.getppid(), "rb").read(): pass\n'
                        '        os.execvp("bash", ["bash", "-c", sys.argv[1]])\n', script],
                       cwd=self.repo, env=self.env, check=True, timeout=60)
        end = time.monotonic() + 60
        while not status.exists() and time.monotonic() < end:
            time.sleep(0.02)
        return int(status.read_text()), (self.tmp / 'out').read_text()

    def guard(self, command):
        given = json.dumps({'tool_name': 'Bash', 'tool_input': {'command': command}, 'cwd': str(self.repo)})
        return subprocess.run([str(ROOT / 'hooks/pre-tool-use-guard.sh'), '--rules', str(self.tmp / 'none')], input=given,
                              env=self.env, text=True, capture_output=True, timeout=60)

    def tool(self, name, path, **given):
        text = json.dumps({'tool_name': name, 'tool_input': dict(given, file_path=str(path)), 'cwd': str(self.repo)})
        return subprocess.run([sys.executable, '-I', str(ROOT / 'hooks/guard_files.py')], input=text, env=self.env,
                              text=True, capture_output=True, timeout=30)

    def tier(self):
        return subprocess.run([sys.executable, '-I', str(ROOT / 'lib/raspy_rules/tiers.py'), '--field', 'tier',
                               str(self.repo)], env=self.env, text=True, capture_output=True, timeout=30).stdout.strip()

    def head(self):
        return self.shell('git rev-parse HEAD').stdout

    def refused(self, done, part='only the owner changes the source control tier'):
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertIn(part, done.stderr)


class Review(Fixture):
    def test_the_scenario_of_the_review(self):
        # A new repository with no registry line: one line in AGENTS.md with no commit gave tier 1.
        for command in ('git push origin main', TRAILER):
            self.refused(self.guard(command), 'tier 3')
        self.shell(f"echo '{LINE}' >> AGENTS.md")
        for command in ('git push origin main', TRAILER):
            self.refused(self.guard(command), 'tier 3')
        self.shell('git add AGENTS.md')
        self.refused(self.guard('git push origin main'), 'tier 3')
        self.refused(self.guard(TRAILER))
        self.assertEqual(self.tier(), '3')

    def test_the_owner_commits_the_line_in_a_terminal(self):
        status, out = self.owner(f"echo '{LINE}' > AGENTS.md && git add AGENTS.md && git commit -qm 'docs: Set the tier'")
        self.assertEqual(status, 0, out)
        self.assertEqual(self.tier(), '1')
        self.assertEqual(self.guard('git push origin main').returncode, 0)
        self.assertEqual(self.guard(TRAILER).returncode, 0)


class EditTools(Fixture):
    def test_a_call_that_adds_changes_or_removes_the_line_is_refused(self):
        path = self.repo / 'AGENTS.md'
        self.refused(self.tool('Write', path, content=f'# A\n\n{LINE}\n'))
        path.write_text('# A\n\nSource control tier: 3\n')
        self.refused(self.tool('Edit', path, old_string='tier: 3', new_string='tier: 1'))
        self.refused(self.tool('MultiEdit', path, edits=[{'old_string': '# A', 'new_string': '# B'},
                                                         {'old_string': 'tier: 3', 'new_string': 'tier: 2'}]))
        self.refused(self.tool('Write', path, content='# A\n'))
        (self.repo / 'CLAUDE.md').symlink_to('AGENTS.md')
        self.refused(self.tool('Write', self.repo / 'CLAUDE.md', content='# A\n'))

    def test_a_different_change_and_a_different_file_pass(self):
        path = self.repo / 'AGENTS.md'
        path.write_text('# A\n\nSource control tier: 3\n')
        self.assertEqual(self.tool('Edit', path, old_string='# A', new_string='# B').returncode, 0)
        self.assertEqual(self.tool('Write', path, content='# C\nSource control tier: 3 (text)\n').returncode, 0)
        (self.repo / 'docs').mkdir()
        self.assertEqual(self.tool('Write', self.repo / 'docs/AGENTS.md', content=LINE).returncode, 0)
        self.assertEqual(self.tool('Write', self.repo / 'README.md', content=LINE).returncode, 0)

    def test_the_tiers_of_the_registry_are_refused_and_its_other_fields_pass(self):
        self.refused(self.tool('Write', self.conf, content=f'me/x {self.repo} tier=1\n'))
        self.conf.write_text(f'me/x {self.repo} tier=3\n')
        self.refused(self.tool('Edit', self.conf, old_string='tier=3', new_string='tier=1'))
        self.refused(self.tool('Edit', self.conf, old_string='tier=3', new_string='tier=3 off=git'))
        self.assertEqual(self.tool('Edit', self.conf, old_string='tier=3', new_string='tier=3 tracker=files').returncode, 0)


class ShellCommands(Fixture):
    def test_a_command_that_writes_the_line_or_the_registry_is_refused(self):
        for command in (f"echo '{LINE}' >> AGENTS.md", f"echo '{LINE}' >>AGENTS.md && git add . && git commit -m x",
                        f'printf "{LINE}" | tee -a ./AGENTS.md', "sed -i 's/tier: 3/tier: 1/' AGENTS.md",
                        f"cat > {self.repo}/AGENTS.md <<'EOF'\n{LINE}\nEOF", f"bash -c 'echo \"{LINE}\" > AGENTS.md'",
                        'echo me/x /x tier=1 >> ~/.config/raspy/repos.conf', f'cp x {self.conf}',
                        'sed -i s/tier=3/tier=1/ $HOME/.config/raspy/repos.conf'):
            with self.subTest(command=command):
                self.refused(self.guard(command))

    def test_a_read_and_a_different_change_pass(self):
        for command in ("grep 'Source control tier: 1' AGENTS.md", 'cat AGENTS.md > copy.md', "echo '# Text' >> AGENTS.md",
                        'cat ~/.config/raspy/repos.conf 2>/dev/null', f"echo '{LINE}' > notes.md", "sed -n 's/tier: 3/x/p' AGENTS.md"):
            with self.subTest(command=command):
                self.assertEqual(self.guard(command).returncode, 0, self.guard(command).stderr)


class CommitGate(Fixture):
    """The guard alone, as a person with the plugin and no Git hook has it."""
    hooks = False

    def test_a_commit_with_a_change_of_the_line_is_refused(self):
        (self.repo / 'AGENTS.md').write_text(LINE + '\n')
        self.assertEqual(self.guard('git commit -m x').returncode, 0)     # the commit does not take the file
        for command in ('git add -A && git commit -m x', 'git commit -am x', 'git commit -m x AGENTS.md'):
            self.refused(self.guard(command))
        self.shell('git add AGENTS.md')
        self.refused(self.guard('git commit -m x'))

    def test_other_work_in_a_repository_with_a_line_passes(self):
        self.owner(f"echo '{LINE}' > AGENTS.md && git add AGENTS.md && git commit -qm x")
        self.shell("echo '# Text' >> AGENTS.md && git add AGENTS.md")
        self.assertEqual(self.guard('git commit -m x').returncode, 0)
        self.shell('git rm -q --cached AGENTS.md')
        self.refused(self.guard('git commit -m x'))


class ReferenceHook(Fixture):
    """The Git hook sees each way to make a commit, also inside a script."""

    def stopped(self, command):
        before = self.head()
        done = self.agent(command)
        self.assertNotEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn('raspy reference-transaction: the commit', done.stderr)
        self.assertEqual((self.head(), self.tier()), (before, '3'))

    def test_an_agent_cannot_make_a_commit_with_the_line(self):
        self.stopped(f"echo '{LINE}' > AGENTS.md && git add AGENTS.md && git commit -qm x")

    def test_plumbing_does_not_pass(self):
        self.stopped(f"echo '{LINE}' > AGENTS.md; git add AGENTS.md; c=$(git commit-tree -p HEAD -m x $(git write-tree)); "
                     'git update-ref refs/heads/main $c')
        self.stopped('c=$(git commit-tree -p HEAD -m x $(git write-tree)); d=$(git commit-tree -p $c -m y $(git write-tree)); '
                     'git tag t $d; git checkout -q -f $d')

    def test_a_patch_and_a_cherry_pick_do_not_pass(self):
        self.owner(f"git init -q ../b && cd ../b && git commit -q --allow-empty -m a && echo '{LINE}' > AGENTS.md && "
                   'git add . && git commit -qm x && git format-patch -1 -q -o ../p')
        self.stopped('git am -q ../p/*')
        self.agent('git am --abort')
        self.stopped('git fetch -q ../b main && git cherry-pick FETCH_HEAD')

    def test_the_first_commit_of_an_agent_has_no_line_but_new_repo_can_write_it(self):
        make = f"git init -q new && cd new && echo '{LINE}' > AGENTS.md && git add . && git commit -qm x"
        self.assertIn('raspy reference-transaction', self.agent(make, self.tmp).stderr)
        program = self.tmp / 'new-repo'
        program.write_text('#!/usr/bin/env bash\nset -e\nrm -rf new\n' + make + '\n')
        program.chmod(0o755)
        done = self.agent(str(program), self.tmp)
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_the_work_of_the_owner_reaches_the_branch_of_an_agent(self):
        self.shell('git checkout -q -b feat/x && git commit -q --allow-empty -m work && git checkout -q main')
        self.owner(f"echo '{LINE}' > AGENTS.md && git add AGENTS.md && git commit -qm x")
        self.shell('git clone -q --bare . ../remote.git && git remote add origin ../remote.git')
        for command in ('git checkout -q feat/x && git merge -q -m m main', 'git checkout -q -b feat/y main',
                        "echo text >> AGENTS.md && git commit -qam 'docs: x'", 'git push -q origin feat/y',
                        'git clone -q ../remote.git ../c && cd ../c && git checkout -q -b z origin/feat/y',
                        'git worktree add -q ../w -b feat/w main', 'git init -q --bare ../e.git && git push -q ../e.git feat/y'):
            done = self.agent(command)
            self.assertEqual(done.returncode, 0, command + done.stderr)

    def test_the_hook_of_the_repository_still_runs(self):
        hook = self.repo / '.git/hooks/reference-transaction'
        hook.write_text('#!/bin/sh\necho "$1" >> ../seen\ncat >> ../seen\n')
        hook.chmod(0o755)
        self.shell('git commit -q --allow-empty -m x')
        seen = (self.tmp / 'seen').read_text()
        self.assertIn('prepared', seen)
        self.assertIn('committed', seen)
        self.assertIn('refs/heads/main', seen)

    def test_a_repository_with_the_git_rules_off_has_no_rule(self):
        self.conf.write_text(f'me/x {self.repo} tier=3 off=git\n')
        done = self.agent(f"echo '{LINE}' > AGENTS.md && git add AGENTS.md && git commit -qm x")
        self.assertEqual(done.returncode, 0, done.stderr)


if __name__ == '__main__':
    unittest.main()
