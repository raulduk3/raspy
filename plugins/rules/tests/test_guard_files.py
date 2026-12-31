"""The file rules of the guard (hooks/guard_files.py): the delete rule, the staging rule and the file guard.

The delete rule and the staging rule are tested as functions here, and through the guard script in the corpus
(tests/test_guard_corpus.py). The file guard of the edit tools is tested as the hook that Claude Code runs.
"""
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'hooks/guard_files.py'
EDIT_MATCHER = 'Edit|Write|MultiEdit|NotebookEdit'


def load():
    before = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec = importlib.util.spec_from_file_location('guard_files', SCRIPT)
        assert spec and spec.loader
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = before
    return module


guard_files = load()


class SecretNames(unittest.TestCase):
    def test_a_secret_name_gives_its_pattern(self):
        for path, pattern in (('.env', '.env'), ('config/.env.production', '.env.*'), ('/srv/app/.env.local', '.env.*'),
                              ('certs/server.pem', '*.pem'), ('keys/store.p12', '*.p12'), ('keys/store.pfx', '*.pfx'),
                              ('deploy/id_rsa', 'id_rsa'), ('/srv/keys/id_ed25519', 'id_ed25519'),
                              ('id_ecdsa', 'id_ecdsa'), ('id_dsa', 'id_dsa')):
            with self.subTest(path=path):
                self.assertEqual(guard_files.secret_name(path), pattern)

    def test_a_template_and_a_different_name_give_none(self):
        for path in ('.env.example', '.env.sample', '.env.template', '.env.dist', 'server.pem.example', '.envrc',
                     'env.py', 'docs/dotenv.md', 'id_ed25519.pub', 'id_rsa.pub', 'my.env', '.environment', 'README.md'):
            with self.subTest(path=path):
                self.assertIsNone(guard_files.secret_name(path))


class DeleteRule(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='guard-files-'))
        self.addCleanup(shutil.rmtree, self.tmp)
        self.home = self.tmp / 'homes/user'
        self.project = self.home / 'dev/project'
        self.project.mkdir(parents=True)
        before = os.environ.get('HOME')
        os.environ['HOME'] = str(self.home)
        self.addCleanup(lambda: os.environ.pop('HOME') if before is None else os.environ.update(HOME=before))

    def reason(self, command, folder=None):
        return guard_files.rule_delete(command.split(), folder or self.project)

    def test_a_refused_folder_with_the_recursive_option_is_refused(self):
        for command in ('rm -rf /', 'rm -r /usr', 'rm -R /etc', 'rm --recursive /home', 'rm -fr ~', 'rm -rf ~/',
                        'rm -rf $HOME', 'rm -rf ${HOME}', 'rm -rf -- /', 'rm -rf ../..', 'rm -rf ../../..',
                        f'rm -rf {self.home}', f'rm -rf {self.home.parent}', 'rm -rf build /var'):
            with self.subTest(command=command):
                self.assertIn('is refused', self.reason(command) or '')

    def test_all_the_content_of_a_refused_folder_is_refused_with_each_option(self):
        for command in ('rm -rf /*', 'rm ~/*', 'rm -f $HOME/*', 'rm -rf ~/.*', 'rm /etc/*', 'rm -rf ../../*'):
            with self.subTest(command=command):
                self.assertIn('all the content of', self.reason(command) or '')
        self.assertIn('all the content of', self.reason('rm -rf *', self.home))

    def test_the_reason_names_the_folder(self):
        self.assertIn(f'rm of {self.home} is refused', self.reason('rm -rf ~'))
        self.assertIn('rm of all the content of /usr is refused', self.reason('rm -rf /usr/*'))

    def test_a_folder_below_a_refused_folder_passes(self):
        for command in ('rm -rf build', 'rm -rf .', 'rm -rf ./dist node_modules', 'rm -rf ~/.cache/pip', 'rm -rf *',
                        'rm -rf /usr/local/share/app', 'rm -rf /tmp/x', 'rm -rf ~/dev/project/build', 'rm -rf ..',
                        'rm -f /etc/hosts.bak', 'rm file', 'rm -rf $HOME/dev'):
            with self.subTest(command=command):
                self.assertIsNone(self.reason(command))

    def test_a_refused_folder_with_no_recursive_option_passes(self):
        # rm refuses a folder itself without the option, so the rule has nothing to add.
        self.assertIsNone(self.reason('rm /usr'))
        self.assertIsNone(self.reason('rm -f ~'))

    def test_a_link_to_a_refused_folder_is_refused(self):
        link = self.tmp / 'link'
        link.symlink_to(self.home)
        self.assertIn('is refused', self.reason(f'rm -rf {link}/*') or '')


class StagingRule(unittest.TestCase):
    def test_a_secret_name_is_refused(self):
        for args in (['.env'], ['-f', '.env'], ['--', '.env.local'], ['README.md', 'config/.env.production'],
                     ['certs/server.pem'], ['--', '-odd', 'id_rsa']):
            with self.subTest(args=args):
                self.assertIn('is refused', guard_files.rule_add(args) or '')

    def test_the_reason_names_the_file_and_the_pattern(self):
        reason = guard_files.rule_add(['config/.env.production'])
        self.assertIn('config/.env.production', reason)
        self.assertIn('(.env.*)', reason)

    def test_a_template_a_different_name_and_a_wide_path_pass(self):
        for args in (['.env.example'], ['.'], ['-A'], ['src/env.py', '.envrc'], ['.', ':!.env'], ['id_rsa.pub'], []):
            with self.subTest(args=args):
                self.assertIsNone(guard_files.rule_add(args))


class FileGuard(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='guard-files-'))
        self.addCleanup(shutil.rmtree, self.tmp)
        for name in ('.env', '.env.example', 'id_ed25519', 'id_ed25519.pub', 'notes.md', 'book.pem'):
            (self.tmp / name).write_text('x\n')

    def hook(self, text):
        return subprocess.run([sys.executable, '-I', str(SCRIPT)], input=text, capture_output=True, text=True, timeout=30)

    def run_tool(self, tool, path, key='file_path', cwd=None):
        return self.hook(json.dumps({'tool_name': tool, 'cwd': str(cwd or self.tmp), 'tool_input': {key: path}}))

    def test_an_existing_secret_file_is_refused_for_each_edit_tool(self):
        for tool in ('Edit', 'Write', 'MultiEdit'):
            with self.subTest(tool=tool):
                done = self.run_tool(tool, str(self.tmp / '.env'))
                self.assertEqual(done.returncode, 2)
                self.assertTrue(done.stderr.startswith('raspy guard: '), done.stderr)
                self.assertIn('.env', done.stderr)
                self.assertEqual(len(done.stderr.splitlines()), 1)
        self.assertEqual(self.run_tool('NotebookEdit', str(self.tmp / 'book.pem'), key='notebook_path').returncode, 2)
        self.assertEqual(self.run_tool('Write', str(self.tmp / 'id_ed25519')).returncode, 2)

    def test_a_relative_path_starts_at_the_folder_of_the_session(self):
        self.assertEqual(self.run_tool('Edit', '.env').returncode, 2)
        self.assertEqual(self.run_tool('Edit', '.env', cwd=self.tmp.parent).returncode, 0)

    def test_a_new_file_a_template_and_a_different_file_pass(self):
        for name in ('.env.local', '.env.example', 'id_ed25519.pub', 'notes.md', 'sub/.env'):
            with self.subTest(name=name):
                done = self.run_tool('Write', str(self.tmp / name))
                self.assertEqual((done.returncode, done.stderr), (0, ''))

    def test_a_different_tool_and_an_input_that_is_no_object_pass(self):
        self.assertEqual(self.run_tool('Read', str(self.tmp / '.env')).returncode, 0)
        self.assertEqual(self.run_tool('Bash', str(self.tmp / '.env')).returncode, 0)
        for text in ('', 'no json', '[]', '{}', '{"tool_name": "Write"}', '{"tool_name": "Write", "tool_input": "x"}',
                     '{"tool_name": "Write", "tool_input": {"file_path": 7}}'):
            with self.subTest(text=text):
                self.assertEqual(self.hook(text).returncode, 0)

    def test_the_two_hook_settings_name_the_file_guard_for_the_edit_tools(self):
        for name in ('hooks/hooks.json',):
            with self.subTest(file=name):
                groups = json.loads((ROOT / name).read_text())['hooks']['PreToolUse']
                commands = [hook['command'] for group in groups if group.get('matcher') == EDIT_MATCHER
                            for hook in group['hooks']]
                self.assertTrue(any(command.endswith('hooks/guard_files.py') or command.endswith('hooks/guard_files.py"')
                                    for command in commands), commands)

    def test_the_guard_script_gets_the_two_shell_rules(self):
        # The guard helper imports the file rules with -I, from its own folder.
        helper = ROOT / 'hooks/guard_git.py'
        for command, status in (('rm -rf /', 2), ('git add .env', 2), ('rm -rf build', 0), ('git add README.md', 0)):
            with self.subTest(command=command):
                done = subprocess.run([sys.executable, '-I', str(helper), '--cwd', str(self.tmp)], input=command,
                                      env={**os.environ, 'HOME': str(self.tmp)},
                                      capture_output=True, text=True, timeout=30)
                self.assertEqual(done.returncode, status, done.stdout + done.stderr)


if __name__ == '__main__':
    unittest.main()
