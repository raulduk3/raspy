"""The rules that a machine adds to the command guard (docs/machine-rules.md)."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
GUARD = ROOT / 'hooks/pre-tool-use-guard.sh'


class MachineRules(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='rules-'))
        self.addCleanup(shutil.rmtree, self.tmp)
        self.rules = self.tmp / 'guard.d'
        self.rules.mkdir()
        self.env = {k: v for k, v in os.environ.items() if k in ('PATH', 'LANG', 'TMPDIR')}
        self.env.update(HOME=str(self.tmp), GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull)

    def rule(self, name, body, mode=0o755, folder=None):
        path = (folder or self.rules) / name
        path.write_text(f'#!/bin/sh\n{body}\n')
        path.chmod(mode)
        return path

    def guard(self, command, *args, **env):
        payload = json.dumps({'cwd': str(self.tmp), 'tool_input': {'command': command}})
        done = subprocess.run(['bash', str(GUARD), *(args or ('--rules', str(self.rules)))], input=payload,
                              env={**self.env, **env}, capture_output=True, text=True, timeout=60)
        return done.returncode, done.stderr.strip()

    def test_a_rule_refuses_with_its_reason_and_its_file(self):
        path = self.rule('10-a.rule', 'grep -q "^make deploy" || exit 0; echo "no deploy from here"; exit 2')
        self.assertEqual(self.guard('make deploy'),
                         (2, f'raspy guard: no deploy from here (rule of this machine: {path})'))
        self.assertEqual(self.guard('make test'), (0, ''))

    def test_a_rule_gets_the_folder_and_the_tier(self):
        self.rule('10-a.rule', f'echo "$RASPY_GUARD_CWD $RASPY_GUARD_TIER" > {self.tmp}/seen')
        self.guard('ls')
        self.assertEqual((self.tmp / 'seen').read_text().split(), [str(self.tmp), '3'])      # no tier: the rules of tier 3 apply

    def test_a_rule_that_cannot_run_refuses_each_command_and_names_the_file(self):
        for make in (lambda: self.rule('10-a.rule', 'exit 0', mode=0o644), lambda: self.rule('10-a.rule', 'exit 7'),
                     lambda: (self.rules / '10-a.rule').symlink_to(self.tmp / 'absent')):
            make()
            code, reason = self.guard('ls')
            self.assertEqual(code, 2)
            self.assertIn(f'the rule {self.rules}/10-a.rule of this machine could not run', reason)
            (self.rules / '10-a.rule').unlink()

    def test_a_file_with_a_different_name_is_no_rule(self):
        self.rule('10-a.rule.off', 'exit 2')
        self.assertEqual(self.guard('ls')[0], 0)

    def test_the_folder_of_the_user_is_read_and_no_variable_moves_it(self):
        folder = self.tmp / '.config/raspy/guard.d'
        folder.mkdir(parents=True)
        self.rule('10-a.rule', 'echo no; exit 2', folder=folder)
        payload = json.dumps({'cwd': str(self.tmp), 'tool_input': {'command': 'ls'}})
        done = subprocess.run(['bash', str(GUARD)], input=payload, capture_output=True, text=True, timeout=60,
                              env={**self.env, 'RASPY_GUARD_RULES': '/nowhere', 'XDG_CONFIG_HOME': '/nowhere'})
        self.assertEqual(done.returncode, 2)

    def test_the_rules_of_raspy_come_first(self):
        self.rule('10-a.rule', 'exit 0')
        self.assertEqual(self.guard('git push --force origin x')[0], 2)


if __name__ == '__main__':
    unittest.main()
