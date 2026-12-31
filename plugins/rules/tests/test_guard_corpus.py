"""The corpus of the command guard (tests/guard_corpus.tsv) against the guard script (SDD-5.1).

Each line of the corpus holds a tier, a place, the decision that the guard must give and one command. The test
runs each line through hooks/pre-tool-use-guard.sh in a real repository with a main checkout and two linked
worktrees, and it lists each line whose decision is different. A limit line records a known miss (limit-allow) or
a known false refusal (limit-refuse): the test fails when the guard changes there, so that the line gets its
plain decision.
"""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
GUARD = ROOT / 'hooks/pre-tool-use-guard.sh'
CORPUS = Path(__file__).resolve().parent / 'guard_corpus.tsv'
TIERS = ('1', '2', '3')
PLACES = ('mine', 'main')
# The exit status of the guard for each decision of the corpus.
STATUS = {'refuse': 2, 'allow': 0, 'limit-refuse': 2, 'limit-allow': 0}


def corpus_lines():
    """(line number, tiers, place, decision, command) for each line of the corpus; a fault raises ValueError."""
    out = []
    for number, line in enumerate(CORPUS.read_text().splitlines(), 1):
        if not line.strip() or line.startswith('#'):
            continue
        fields = line.split('\t', 3)
        if len(fields) != 4:
            raise ValueError(f'line {number}: not four fields')
        tier, place, decision, command = fields
        if tier not in TIERS + ('*',) or place not in PLACES or decision not in STATUS or not command:
            raise ValueError(f'line {number}: a field has no known value')
        command = command.replace('\\n', '\n').replace('\\t', '\t')
        out.append((number, TIERS if tier == '*' else (tier,), place, decision, command))
    return out


class GuardCorpus(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='guard-corpus-'))
        self.addCleanup(shutil.rmtree, self.tmp)
        home = self.tmp / 'home'
        home.mkdir()
        base = {k: v for k, v in os.environ.items() if k in ('PATH', 'LANG', 'TMPDIR', 'RASPY_HOME')}
        base.update(HOME=str(home), GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull,
                    GIT_AUTHOR_NAME='Test', GIT_AUTHOR_EMAIL='test@example.invalid',
                    GIT_COMMITTER_NAME='Test', GIT_COMMITTER_EMAIL='test@example.invalid')
        self.places = {'main': self.tmp / 'repo', 'mine': self.tmp / 'mine'}
        repo = self.places['main']

        def git(cwd, *args):
            done = subprocess.run(['git', *args], cwd=cwd, env=base, capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)

        git(self.tmp, 'init', '-q', '-b', 'main', str(repo))
        (repo / 'file').write_text('x\n')
        git(repo, 'add', '.')
        git(repo, 'commit', '-qm', 'test: first')
        git(repo, 'worktree', 'add', '-q', '-b', 'feat/mine', str(self.places['mine']))
        git(repo, 'worktree', 'add', '-q', '-b', 'feat/other', str(self.tmp / 'other'))
        git(repo, 'branch', 'stale')
        # One registry for each tier, so that the lines of the three tiers can run at the same time.
        self.env = {}
        for tier in TIERS:
            conf = self.tmp / f'repos-{tier}.conf'
            conf.write_text(f'test/repo\t{repo}\towner\tmain\ttier={tier}\n')
            self.env[tier] = {**base, 'RASPY_REPOS': str(conf)}

    def status(self, tier, place, command):
        payload = json.dumps({'cwd': str(self.places[place]), 'tool_input': {'command': command}})
        return subprocess.run(['bash', str(GUARD), '--rules', str(self.tmp / 'no-rules')], input=payload, env=self.env[tier], capture_output=True,
                              text=True, timeout=120).returncode

    def test_each_line_gets_its_decision(self):
        cases = [(number, tier, place, decision, command)
                 for number, tiers, place, decision, command in corpus_lines() for tier in tiers]
        with ThreadPoolExecutor(max_workers=8) as pool:
            found = list(pool.map(lambda case: self.status(case[1], case[2], case[4]), cases))
        wrong = [f'line {number}, tier {tier}, {decision}: status {status}: {command!r}'
                 for (number, tier, _, decision, command), status in zip(cases, found)
                 if status != STATUS[decision]]
        self.assertEqual(wrong, [], '\n' + '\n'.join(wrong))

    def test_the_corpus_covers_each_decision_and_each_tier(self):
        lines = corpus_lines()
        self.assertGreaterEqual(len(lines), 150)
        self.assertEqual({decision for _, _, _, decision, _ in lines}, set(STATUS))
        self.assertEqual({tier for _, tiers, _, _, _ in lines for tier in tiers}, set(TIERS))


if __name__ == '__main__':
    unittest.main()
