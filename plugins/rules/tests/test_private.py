"""The private check (raspy_rules.private): patterns, the word list of the owner, the allow file and the output.

Each private-looking text of a test is built at run time from harmless parts, so this file passes the check."""
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'lib'))
from raspy_rules import private  # noqa: E402

AT = '@'
HOME_PATH = '/' + 'home/' + 'jdoe'
MAC_PATH = '/' + 'Users/' + 'Jane'
LAN = '10.' + '0.0.5'
MAIL = 'jane' + AT + 'corp.io'
WORD = 'zanzibar'
PHRASE = 'blue heron'


class Lines(unittest.TestCase):
    """One line of text, with no repository."""

    def kinds(self, line, words=(), texts=()):
        return private.kinds_of(line, private.word_pattern(list(words)), texts)

    def test_a_home_path_of_a_person_is_a_hit_and_a_placeholder_is_not(self):
        self.assertEqual(self.kinds(f'cd {HOME_PATH}/dev'), ['home path'])
        self.assertEqual(self.kinds(f'open {MAC_PATH}/Dev/x'), ['home path'])
        for name in ('owner', 'assistant', 'you', 'AGENT', 'user'):
            self.assertEqual(self.kinds('/' + f'home/{name}/memory'), [], name)
        self.assertEqual(self.kinds('$HOME' + '/home/' + 'x', ()), [])          # the text after a variable is no root path
        self.assertEqual(self.kinds("grep '/" + "home/[^/ ]+'"), [])             # a pattern, not a name

    def test_a_private_network_address_is_a_hit(self):
        for address in (LAN, '192.' + '168.1.20', '172.' + '16.4.1', '100.' + '100.1.2', 'box.tail0.' + 'ts.net'):
            self.assertEqual(self.kinds(f'ssh {address} uptime'), ['network address'], address)

    def test_a_public_address_and_an_item_number_are_no_hit(self):
        for text in ('8.8.8.8', '172.' + '15.0.1', '100.' + '63.0.1', 'TDD-10.' + '1.1.1', 'section 10.' + '2.1',
                     'version 10.' + '0.0.1.2'):
            self.assertEqual(self.kinds(text), [], text)

    def test_an_account_address_is_a_hit_and_an_example_address_is_not(self):
        self.assertEqual(self.kinds(f'mail {MAIL} now'), ['account address'])
        for address in ('t' + AT + 'example.com', 'a' + AT + 'b.invalid', 'x' + AT + 'mail.example.org', 'spec' + AT + 'raspy',
                        'pkg' + AT + '1.2.3'):
            self.assertEqual(self.kinds(address), [], address)

    def test_a_word_of_the_list_matches_as_a_full_word_in_each_case(self):
        self.assertEqual(self.kinds(f'the host {WORD}.', [WORD]), ['private word'])
        self.assertEqual(self.kinds(f'The Host {WORD.upper()}', [WORD]), ['private word'])
        self.assertEqual(self.kinds(f'a {PHRASE} flies', [PHRASE]), ['private word'])
        self.assertEqual(self.kinds(f'{WORD}s and un{WORD} and {WORD}_x', [WORD]), [])

    def test_an_allowed_text_is_removed_before_the_line_is_read(self):
        self.assertEqual(self.kinds(f'origin {MAIL}:x.git', texts=[MAIL]), [])
        self.assertEqual(self.kinds(f'see {WORD}/tool', [WORD], texts=[f'{WORD}/tool']), [])
        self.assertEqual(self.kinds(f'see {WORD}/other', [WORD], texts=[f'{WORD}/tool']), ['private word'])


class Repository(unittest.TestCase):
    """A repository in a temporary folder, with its own word list and allow file."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.repo = self.tmp / 'repo'
        self.repo.mkdir()
        self.env = {**os.environ, 'GIT_CONFIG_GLOBAL': '/dev/null', 'GIT_CONFIG_SYSTEM': '/dev/null',
                    'GIT_AUTHOR_NAME': 'T', 'GIT_AUTHOR_EMAIL': 't' + AT + 'example.invalid',
                    'GIT_COMMITTER_NAME': 'T', 'GIT_COMMITTER_EMAIL': 't' + AT + 'example.invalid'}
        self.git('init', '-q', '-b', 'main')
        self.words = self.tmp / 'words.txt'
        self.words.write_text(f'# a comment\n{WORD}\n{PHRASE}\nwidget\n')
        self.old_env = dict(os.environ)
        self.addCleanup(lambda: (os.environ.clear(), os.environ.update(self.old_env)))
        os.environ.update(self.env)
        os.environ.pop(private.REQUIRED_ENV, None)
        os.environ[private.WORDS_ENV] = str(self.tmp / 'no-list.txt')

    def git(self, *argv):
        return subprocess.run(['git', '-C', str(self.repo), *argv], check=True, capture_output=True, text=True, env=self.env)

    def write(self, rel, text):
        path = self.repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text if isinstance(text, bytes) else text.encode())

    def check(self, words=True, revisions='main..HEAD'):
        out, err = io.StringIO(), io.StringIO()
        code = private.check(self.repo, self.words if words else None, revisions=revisions, out=out, err=err)
        return code, out.getvalue(), err.getvalue()

    def test_a_clean_tree_passes_and_the_last_line_gives_the_counts(self):
        self.write('README.md', 'A tool.\n')
        code, out, _ = self.check()
        self.assertEqual(code, 0)
        self.assertEqual(out.strip(), 'raspy-private: patterns and 3 word(s) of the list, 0 hit(s)')

    def test_each_hit_names_its_place_and_never_its_text(self):
        self.write('docs/a.md', f'one\nthe host {WORD}\n{HOME_PATH}/x and {LAN}\n')
        self.write(f'tools/{WORD}/run.sh', 'echo\n')
        self.write('untracked.txt', f'{MAIL}\n')
        code, out, _ = self.check()
        self.assertEqual(code, 1)
        lines = out.splitlines()
        self.assertIn('docs/a.md:2: private word', lines)
        self.assertIn('docs/a.md:3: home path', lines)
        self.assertIn('docs/a.md:3: network address', lines)
        self.assertIn('untracked.txt:1: account address', lines)
        self.assertTrue(any(line.endswith(': private word in the path') for line in lines))
        places = '\n'.join(line.split(': ', 1)[1] for line in lines)   # the text after each place
        for secret in (WORD, 'jdoe', LAN, MAIL):
            self.assertNotIn(secret, places)

    def test_a_file_that_git_ignores_and_the_text_of_a_binary_file_are_not_examined(self):
        self.write('.gitignore', 'build/\n')
        self.write('build/out.txt', f'{WORD}\n')
        self.write('image.bin', b'\0\1' + WORD.encode())
        self.assertEqual(self.check()[0], 0)

    def test_the_allow_file_permits_a_word_and_an_exact_text(self):
        self.write('a.md', f'the widget, and {MAIL}\n')
        self.assertEqual(self.check()[0], 1)
        self.write(private.ALLOW_FILE, f'# reasons\nword widget\ntext {MAIL}\n')
        code, out, _ = self.check()
        self.assertEqual((code, out.strip()), (0, 'raspy-private: patterns and 2 word(s) of the list, 0 hit(s)'))
        self.write(private.ALLOW_FILE, 'anything else\n')
        with self.assertRaises(private.Fault):
            self.check()

    def test_a_commit_of_the_range_with_a_word_in_its_message_is_a_hit(self):
        self.write('a.md', 'a\n')
        self.git('add', '.')
        self.git('commit', '-q', '-m', 'first')
        self.git('checkout', '-q', '-b', 'work')
        self.write('b.md', 'b\n')
        self.git('add', '.')
        self.git('commit', '-q', '-m', f'feat: add b\n\nSeen on {WORD}.')
        code, out, _ = self.check()
        self.assertEqual(code, 1)
        self.assertRegex(out.splitlines()[0], r'^commit [0-9a-f]{12}: private word$')
        self.assertNotIn(WORD, out)

    def test_a_range_that_the_checkout_does_not_have_gives_a_note_and_examines_no_commit(self):
        self.write('a.md', 'a\n')
        code, _, err = self.check(revisions='origin/main..HEAD')
        self.assertEqual(code, 0)
        self.assertIn('no commit is examined', err)

    def test_with_no_range_the_base_on_the_remote_gives_the_commits(self):
        self.git('commit', '-q', '--allow-empty', '-m', 'first')
        self.git('update-ref', 'refs/remotes/origin/master', 'HEAD')
        self.write('a.md', 'a\n')
        self.git('add', '-A')
        self.git('commit', '-q', '-m', f'feat: add a\n\nSeen on {WORD}.')
        code, out, err = self.check(revisions=None)
        self.assertEqual((code, err), (1, ''))
        self.assertIn('private word', out)
        self.git('update-ref', 'refs/remotes/origin/main', 'HEAD')    # origin/main comes first
        self.assertEqual(self.check(revisions=None)[0], 0)

    def test_with_no_word_list_the_patterns_run_and_a_note_says_so(self):
        self.write('a.md', f'the host {WORD}\n')
        code, out, err = self.check(words=False)
        self.assertEqual(code, 0)
        self.assertIn('the word part did not run', err)
        self.assertEqual(out.strip(), 'raspy-private: patterns only, 0 hit(s)')
        self.write('b.md', f'{LAN}\n')
        self.assertEqual(self.check(words=False)[0], 1)

    def test_a_required_word_list_that_is_missing_fails_the_check(self):
        self.write('a.md', 'a\n')
        os.environ[private.REQUIRED_ENV] = '1'
        self.assertEqual(self.check(words=False)[0], 1)

    def test_the_command_reads_the_list_that_the_environment_names(self):
        self.write('a.md', f'the host {WORD}\n')
        command = [sys.executable, str(ROOT / 'bin/raspy-private'), 'check', '--root', str(self.repo), '--range', 'main..HEAD']
        done = subprocess.run(command, capture_output=True, text=True, env={**self.env, private.WORDS_ENV: str(self.words)})
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn('a.md:1: private word', done.stdout)
        done = subprocess.run(command[:2] + ['check', '--root', str(self.tmp / 'nothing')], capture_output=True, text=True, env=self.env)
        self.assertEqual(done.returncode, 2)


if __name__ == '__main__':
    unittest.main()
