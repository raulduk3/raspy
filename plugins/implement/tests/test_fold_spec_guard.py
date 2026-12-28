"""The fold's specification guard of the loop (skills/implement/scripts/spec-guard.py). From tests/test_stability.py."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

PLATFORM = Path(__file__).resolve().parents[1]
RASPY = Path(os.environ.get('RASPY_HOME') or PLATFORM.parents[1])
sys.path[:0] = [str(PLATFORM / 'lib'), str(RASPY / 'plugins' / 'spec' / 'lib')]
from raspy_spec import specnames  # noqa: E402


class FoldSpecGuardNames(unittest.TestCase):
    """The fold's specification guard (skills/implement/scripts/spec-guard.py) with spec=domains: a domain tree with the old
    names (sdd.md, tdd.md), its twin with the new names (srs.md, sdd.md; docs/spec-names.md), and a repository with no
    specification."""

    GUARD = PLATFORM / 'skills/implement/scripts/spec-guard.py'
    REQ = ('### SDD-GR1 Growth\nstatus: pending\n\nThe snake must grow when it eats.\n\n'
           '### SDD-GR2 Wall\nstatus: pending\n\nThe game must end at a wall.\n')
    DESIGN = '### TDD-1.1 Grow\nimplements: SDD-GR1\nstatus: pending\n\nThe body grows.\n'

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='fold-guard-'))
        self.addCleanup(subprocess.run, ['rm', '-rf', str(self.tmp)])
        self.env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1', GIT_AUTHOR_NAME='t',
                        GIT_AUTHOR_EMAIL='t@example.invalid', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@example.invalid')

    def git(self, repo, *args):
        return subprocess.run(['git', '-C', str(repo), *args], env=self.env, check=True, capture_output=True, text=True).stdout.strip()

    def repo(self, name, files):
        repo = self.tmp / name
        self.git(self.tmp, 'init', '-q', '-b', 'main', str(repo))
        for rel, text in files.items():
            (repo / rel).parent.mkdir(parents=True, exist_ok=True)
            (repo / rel).write_text(text)
        self.git(repo, 'add', '-A')
        self.git(repo, 'commit', '-qm', 'first')
        self.git(repo, 'branch', 'rig')
        return repo

    def tree(self, vocab):
        """The domain tree in one vocabulary; the new one is the old one with renamed files and specnames.rewrite_ids."""
        places = specnames.PLACES['domains'][vocab]
        text = (lambda t: t) if vocab == specnames.OLD else specnames.rewrite_ids
        return {f'docs/spec/game/{places[specnames.REQ]}': text(self.REQ), f'docs/spec/game/{places[specnames.DESIGN]}': text(self.DESIGN),
                'docs/spec/index.json': '{}\n', 'source': 'x\n'}

    def fold(self, repo, changes, body):
        self.git(repo, 'checkout', '-q', '-B', 'work', 'rig')
        for rel, text in changes.items():
            (repo / rel).parent.mkdir(parents=True, exist_ok=True)
            (repo / rel).write_text(text)
        self.git(repo, 'add', '-A')
        self.git(repo, 'commit', '-qm', 'work')
        done = subprocess.run([sys.executable, '-I', str(self.GUARD), str(repo), 'rig', 'HEAD', 'domains', 'frozen', '0'],
                              input=body, env=self.env, capture_output=True, text=True)
        return done.returncode, done.stdout

    def results(self, vocab):
        files = self.tree(vocab)
        req, design = (f'docs/spec/game/{specnames.PLACES["domains"][vocab][k]}' for k in (specnames.REQ, specnames.DESIGN))
        repo = self.repo(vocab, files)
        mark = files[req].replace('status: pending\n\nThe snake', 'status: implemented\n\nThe snake')
        wall = files[req].replace('status: pending\n\nThe game', 'status: implemented\n\nThe game')
        return [
            self.fold(repo, {req: mark, 'source': 'y\n'}, 'Build SDD-GR1.'),                        # an old cite
            self.fold(repo, {req: mark}, specnames.rewrite_ids('Build SDD-GR1.') if vocab == specnames.NEW else 'Build SDD-GR1.'),
            self.fold(repo, {req: wall}, 'Build SDD-GR1.'),                                         # a marker of an item it does not cite
            self.fold(repo, {req: files[req].replace('grow when', 'grow by two when')}, 'Build SDD-GR1.'),
            self.fold(repo, {design: files[design].replace('status: pending', 'status: implemented')}, 'Build TDD-1.1.'),
            self.fold(repo, {'docs/spec/game/notes.md': 'x\n'}, 'Build SDD-GR1.'),
            self.fold(repo, {'docs/spec/index.json': '{"items": {}}\n'}, 'Build SDD-GR1.'),
        ]

    def test_a_domain_tree_with_the_new_names_gets_the_rule_of_its_old_twin(self):
        old = self.results(specnames.OLD)
        self.assertEqual([code for code, _ in old], [0, 0, 1, 1, 0, 1, 0])
        self.assertIn('changes a marker of SDD-GR2, which the task does not cite', old[2][1])
        self.assertIn('changes requirement text', old[3][1])
        self.assertIn('docs/spec/game/notes.md: only a spec task changes this file', old[5][1])
        new = self.results(specnames.NEW)
        self.assertEqual(new, [(code, specnames.rewrite_ids(out).replace('/sdd.md', '/srs.md')) for code, out in old])

    def test_an_old_tree_refuses_a_file_with_the_new_names_and_a_new_tree_a_file_with_the_old_names(self):
        for vocab, other in ((specnames.OLD, 'srs.md'), (specnames.NEW, 'tdd.md')):
            with self.subTest(vocab=vocab):
                repo = self.repo(vocab, self.tree(vocab))
                code, out = self.fold(repo, {f'docs/spec/game/{other}': 'x\n'}, 'Build SDD-GR1.')
                self.assertEqual(code, 1)   # a build task gives a tree no file of the other names
                self.assertTrue(out.startswith(f'docs/spec/game/{other}: '), out)

    def test_a_repository_with_no_specification_passes(self):
        repo = self.repo('none', {'source': 'x\n'})
        self.assertEqual(self.fold(repo, {'source': 'y\n', 'docs/readme.md': 'x\n'}, 'Build it.'), (0, '\n'))

    def test_the_brief_gets_the_file_names_of_the_tree(self):
        for vocab, names in ((specnames.OLD, 'sdd.md tdd.md'), (specnames.NEW, 'srs.md sdd.md')):
            repo = self.repo(vocab, self.tree(vocab))
            done = subprocess.run([sys.executable, '-I', str(self.GUARD), '--names', str(repo), 'rig'], env=self.env, capture_output=True, text=True)
            self.assertEqual((done.returncode, done.stdout.strip()), (0, names))
# <!-- spec-names: end -->


if __name__ == '__main__':
    unittest.main()
