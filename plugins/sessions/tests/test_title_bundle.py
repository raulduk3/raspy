import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
os.environ['RASPY_TITLE_FIELDS'] = 'full'   # these tests examine the full form, whatever the setting of the tester
# The installer packs files of the plugin rules: guardrails, the guard and the Git hooks.
RULES = Path(os.environ.get('RASPY_HOME') or ROOT.parents[1]) / 'plugins/rules'
NEEDS_RULES = unittest.skipUnless((RULES / 'lib/raspy_rules/guardrails.py').is_file(), 'needs the plugin rules')
# The owner's words and the STE text are personal files of the session entry. The tests use samples.
OWNER_WORDS = '# The words of the owner\n\n## Ask first\n\nAsk one short question when a prompt names no object.\n'
STE_TEXT = ('<!-- ste100: begin (sample for the tests) -->\n# Writing standard: ASD-STE100 with an expanded vocabulary\n\n'
            'Write short sentences.\n<!-- ste100: end -->\n')


def entry_folder(test):
    """A session entry with sample files, removed after the test."""
    folder = Path(tempfile.mkdtemp())
    test.addCleanup(shutil.rmtree, folder)
    (folder / 'owner-words.md').write_text(OWNER_WORDS)
    (folder / 'ste100.md').write_text(STE_TEXT)
    return folder


def bundle(test, *args, entry=True, **extra):
    """Run ai-title-bundle with the sample session entry, or with no session entry."""
    env = dict(os.environ)
    for name in ('SESSION_ENTRY', 'SERVER_HOST'):   # the variable and its older name
        env.pop('RASPY_' + name, None)
        env.pop('DEV_PLATFORM_' + name, None)
    env.update(extra)
    if entry:
        env['RASPY_SESSION_ENTRY'] = str(entry_folder(test))
    return subprocess.run([str(ROOT / 'bin/ai-title-bundle'), *args], env=env, capture_output=True, text=True)


@NEEDS_RULES
class TitleBundle(unittest.TestCase):
    def test_installer_adds_hooks_and_rule_and_keeps_owner_settings(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        home = tmp / 'home'
        (home / '.claude').mkdir(parents=True)
        (home / '.claude-accounts/work').mkdir(parents=True)
        (home / '.claude/settings.json').write_text('{"model": "opus", "hooks": {"Stop": [{"hooks": [{"type": "command", "command": "echo keep"}]}]}}')
        script = tmp / 'naming-install.py'
        script.write_text(bundle(self).stdout)
        env = dict(os.environ, HOME=str(home))
        env.pop('CLAUDE_CONFIG_DIR', None)
        for _ in range(2):
            run = subprocess.run(['python3', '-I', str(script), 'install'], env=env, capture_output=True, text=True, cwd=tmp)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        settings = json.loads((home / '.claude/settings.json').read_text())
        self.assertEqual(settings['model'], 'opus')
        self.assertEqual(settings['hooks']['Stop'][0]['hooks'][0]['command'], 'echo keep')
        self.assertEqual(len(settings['hooks']['UserPromptSubmit']), 1)
        self.assertIn('purpose(area)', (home / '.claude-accounts/work/CLAUDE.md').read_text())
        words = OWNER_WORDS.strip()
        self.assertIn(words, (home / '.claude/CLAUDE.md').read_text())
        self.assertEqual((home / '.claude/CLAUDE.md').read_text().count('## Ask first'), 1)
        hook = home / '.local/share/raspy-naming/hooks/session-title.py'
        out = subprocess.run(['python3', str(hook)], input=json.dumps({'session_id': 'x', 'hook_event_name': 'UserPromptSubmit',
                             'prompt': 'Fix the login redirect bug', 'cwd': str(tmp)}), env=env, capture_output=True, text=True)
        title = json.loads(out.stdout)['hookSpecificOutput']['sessionTitle']
        self.assertIn('] fix(login): Fix the login redirect bug · ', title)

    def test_status_accepts_the_platform_block_that_imports_the_owner_words(self):
        # 2026-11-17, the server: ai-guardrails writes the naming rule and an import of the word list.
        # status looked for the word list as text and said "no naming rule".
        sys.path.insert(0, str(RULES / 'lib'))
        from raspy_rules.guardrails import NAMING_RULE
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        home = tmp / 'home'
        (home / '.claude').mkdir(parents=True)
        block = ('<!-- raspy guardrails: begin (managed by ai-guardrails; edit outside this block) -->\n'
                 f'{NAMING_RULE}\n\n@/opt/dev-platform/current/skills/develop/owner-words.md\n'
                 '<!-- raspy guardrails: end -->\n')
        (home / '.claude/CLAUDE.md').write_text(block)
        script = tmp / 'naming-install.py'
        script.write_text(bundle(self).stdout)
        env = dict(os.environ, HOME=str(home))
        env.pop('CLAUDE_CONFIG_DIR', None)
        run = subprocess.run(['python3', '-I', str(script), 'install'], env=env, capture_output=True, text=True, cwd=tmp)
        self.assertNotIn('no naming rule', run.stdout + run.stderr)
        self.assertEqual((home / '.claude/CLAUDE.md').read_text(), block)
        (home / '.claude/CLAUDE.md').write_text(block.replace(NAMING_RULE, 'no rule here'))
        run = subprocess.run(['python3', '-I', str(script), 'status'], env=env, capture_output=True, text=True, cwd=tmp)
        self.assertIn('no naming rule', run.stdout + run.stderr)

    def test_bundle_without_the_session_entry_has_no_owner_words_and_says_so(self):
        made = bundle(self, entry=False)
        self.assertEqual(made.returncode, 0, made.stderr)
        self.assertIn('RASPY_SESSION_ENTRY is not set; the bundle has no owner-words.md', made.stderr)
        self.assertNotIn('Ask first', made.stdout)
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        home = tmp / 'home'
        (home / '.claude').mkdir(parents=True)
        script = tmp / 'naming-install.py'
        script.write_text(made.stdout)
        env = dict(os.environ, HOME=str(home))
        env.pop('CLAUDE_CONFIG_DIR', None)
        run = subprocess.run(['python3', '-I', str(script), 'install'], env=env, capture_output=True, text=True, cwd=tmp)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn('purpose(area)', (home / '.claude/CLAUDE.md').read_text())

    def test_client_bundle_without_the_session_entry_has_no_ste_text(self):
        made = bundle(self, '--client', entry=False)
        self.assertEqual(made.returncode, 0, made.stderr)
        self.assertIn('the bundle has no ste100.md', made.stderr)
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        home = tmp / 'home'
        (home / '.claude').mkdir(parents=True)
        script = tmp / 'client-install.py'
        script.write_text(made.stdout)
        env = dict(os.environ, HOME=str(home), GIT_CONFIG_NOSYSTEM='1')
        for name in ('CLAUDE_CONFIG_DIR', 'GIT_CONFIG_GLOBAL', 'XDG_CONFIG_HOME', 'GIT_CONFIG_SYSTEM'):
            env.pop(name, None)
        for command in ('install', 'status'):
            run = subprocess.run(['python3', '-I', str(script), command], env=env, capture_output=True, text=True, cwd=tmp)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertNotIn('ste100', (home / '.claude/CLAUDE.md').read_text())


@NEEDS_RULES
class ClientBundle(unittest.TestCase):
    """--client: the portable rules for local agents on a machine without the platform (the laptop)."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.home = self.tmp / 'home'
        (self.home / '.claude').mkdir(parents=True)
        (self.home / '.codex').mkdir(parents=True)
        self.script = self.tmp / 'client-install.py'
        made = bundle(self, '--client')
        self.assertEqual(made.returncode, 0, made.stderr)
        self.script.write_text(made.stdout)
        self.env = dict(os.environ, HOME=str(self.home))
        for name in ('CLAUDE_CONFIG_DIR', 'GIT_CONFIG_GLOBAL', 'XDG_CONFIG_HOME', 'GIT_CONFIG_SYSTEM'):
            self.env.pop(name, None)
        self.env['GIT_CONFIG_NOSYSTEM'] = '1'
        self.ste = STE_TEXT.strip('\n')
        self.body = self.ste.split('\n', 1)[1].rsplit('\n', 1)[0]
        self.prefix = self.home / '.local/share/raspy-naming'

    def run_installer(self, command='install'):
        return subprocess.run(['python3', '-I', str(self.script), command], env=self.env,
                              capture_output=True, text=True, cwd=self.tmp)

    def git_global(self, *args):
        return subprocess.run(['git', 'config', '--global', *args], env=self.env, capture_output=True, text=True)

    def test_client_install_carries_the_portable_rules_once(self):
        old_title = ('<!-- raspy session title: begin (managed by naming-install.py) -->\nold rule\n'
                     '<!-- raspy session title: end -->')
        (self.home / '.claude/CLAUDE.md').write_text(f'mine\n\n{self.ste}\n\n{old_title}\n')
        # Codex has the STE text with no markers, as on the Mac.
        (self.home / '.codex/AGENTS.md').write_text(f'{self.body}\n\n{old_title}\n')
        (self.home / '.codex/config.toml').write_text('sandbox_mode = "danger-full-access"\napproval_policy = "never"\n')
        for _ in range(2):
            run = self.run_installer()
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        for path in (self.home / '.claude/CLAUDE.md', self.home / '.codex/AGENTS.md'):
            text = path.read_text()
            self.assertEqual(text.count('# Writing standard: ASD-STE100'), 1, path)
            self.assertIn(self.ste, text)
            self.assertNotIn('session title: begin', text)
            self.assertNotIn('old rule', text)
            self.assertEqual(text.count('client rules: begin'), 1)
            self.assertIn('runs on server over SSH', text)
            self.assertIn('no Co-Authored-By trailer', text)
            self.assertIn('purpose(area)', text)
            self.assertEqual(text.count('## Ask first'), 1)
            self.assertNotIn('/opt/dev-platform', text)
        self.assertTrue((self.home / '.claude/CLAUDE.md').read_text().startswith('mine\n'))
        # The Codex sandbox and approval settings are the owner's.
        self.assertIn('danger-full-access', (self.home / '.codex/config.toml').read_text())
        settings = json.loads((self.home / '.claude/settings.json').read_text())
        guards = settings['hooks']['PreToolUse']
        self.assertEqual(len(guards), 1)
        self.assertEqual(guards[0]['matcher'], 'Bash')
        self.assertIn('raspy-naming/hooks/pre-tool-use-guard.sh', guards[0]['hooks'][0]['command'])
        self.assertEqual(len(settings['hooks']['UserPromptSubmit']), 1)
        self.assertEqual(self.git_global('--get', 'core.hooksPath').stdout.strip(), str(self.prefix / 'hooks/git'))
        self.assertEqual(self.run_installer('status').returncode, 0)

    def test_a_home_with_antigravity_gets_the_guard_hook_and_the_deny_list(self):
        hooks = self.home / '.gemini/config/hooks.json'
        settings = self.home / '.gemini/antigravity-cli/settings.json'
        other = {'PostToolUse': [{'matcher': 'run_command', 'hooks': [{'command': './lint.sh'}]}]}
        hooks.parent.mkdir(parents=True)
        hooks.write_text(json.dumps({'lint-checker': other}))
        settings.parent.mkdir(parents=True)
        settings.write_text(json.dumps({'toolPermission': 'strict', 'permissions': {'deny': ['command(sudo)']}}))
        self.assertEqual(self.run_installer().returncode, 0)
        data = json.loads(hooks.read_text())
        self.assertEqual(data['lint-checker'], other)
        hook, = data['raspy-guard']['PreToolUse'][0]['hooks']
        wrapper = self.prefix / 'hooks/antigravity-guard.py'
        self.assertEqual(hook['command'], f"python3 '{wrapper}'")
        self.assertEqual(data['raspy-guard']['PreToolUse'][0]['matcher'], 'run_command')
        agy = json.loads(settings.read_text())
        self.assertEqual(agy['toolPermission'], 'strict')
        self.assertEqual(agy['permissions']['deny'][0], 'command(sudo)')
        self.assertIn('command(git push --force)', agy['permissions']['deny'])
        self.assertIn('command(gh pr merge)', agy['permissions']['deny'])
        # The installed wrapper runs the installed guard, with no platform on the machine.
        call = {'toolCall': {'name': 'run_command', 'args': {'CommandLine': 'git push --force origin x'}},
                'cwd': str(self.tmp)}
        done = subprocess.run(['python3', str(wrapper)], input=json.dumps(call), env=self.env, capture_output=True,
                              text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        answer = json.loads(done.stdout)
        self.assertEqual(answer['decision'], 'deny')
        self.assertTrue(answer['reason'].startswith('raspy guard:'), answer)
        before = (hooks.read_bytes(), settings.read_bytes())
        self.assertEqual(self.run_installer().returncode, 0)
        self.assertEqual((hooks.read_bytes(), settings.read_bytes()), before)       # a second run changes nothing
        self.assertEqual(self.run_installer('status').returncode, 0)
        hooks.write_text(json.dumps({'lint-checker': other}))
        status = self.run_installer('status')
        self.assertEqual(status.returncode, 1)
        self.assertIn(f'{hooks}: no hook raspy-guard', status.stdout)

    def test_a_home_with_no_antigravity_gets_no_file_of_it(self):
        self.assertEqual(self.run_installer().returncode, 0)
        self.assertFalse((self.home / '.gemini').exists())
        self.assertEqual(self.run_installer('status').returncode, 0)

    def test_a_home_with_a_folder_of_copilot_gets_no_file_there(self):
        folder = self.home / '.copilot'
        folder.mkdir()
        (folder / 'copilot-instructions.md').write_text('the text of the owner\n')
        for command in ('install', 'status', 'install'):
            self.assertEqual(self.run_installer(command).returncode, 0, command)
        self.assertEqual([path.name for path in folder.iterdir()], ['copilot-instructions.md'])
        self.assertEqual((folder / 'copilot-instructions.md').read_text(), 'the text of the owner\n')

    def test_the_older_names_of_the_two_variables_are_not_read(self):
        made = bundle(self, '--client', entry=False, DEV_PLATFORM_SERVER_HOST='older-host',
                      DEV_PLATFORM_SESSION_ENTRY=str(entry_folder(self)))
        self.assertEqual(made.returncode, 0, made.stderr)
        self.assertNotIn('older-host', made.stdout)

    def test_installed_guard_and_git_hooks_run_without_the_platform(self):

        run = self.run_installer()
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        guard = self.prefix / 'hooks/pre-tool-use-guard.sh'
        env = dict(self.env, RASPY_REPOS=str(self.tmp / 'none.conf'))

        def decide(command):
            return subprocess.run([str(guard)], input=json.dumps({'tool_input': {'command': command}, 'cwd': str(self.tmp)}),
                                  env=env, capture_output=True, text=True)

        refused = decide('git push --force origin feature')
        self.assertEqual(refused.returncode, 2)
        self.assertNotIn('could not run', refused.stderr)
        self.assertEqual(decide('git status').returncode, 0)
        # The file rules are a second file of the guard: the bundle must carry it.
        self.assertEqual(decide('rm -rf ~').returncode, 2)
        self.assertEqual(decide('git add .env').returncode, 2)
        self.assertEqual(decide('rm -rf build').returncode, 0)
        repo = self.tmp / 'repo'
        subprocess.run(['git', 'init', '-q', str(repo)], check=True, env=env)
        commit = ['git', '-C', str(repo), '-c', 'user.name=t', '-c', 'user.email=t@example.com', 'commit', '-q',
                  '--allow-empty', '-m']
        # A repository that repos.conf does not name is tier 3: the commit-msg hook refuses attribution.
        refused = subprocess.run(commit + ['feat: x\n\nCo-Authored-By: Claude <noreply@anthropic.com>'], env=env,
                                 capture_output=True, text=True)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn('raspy commit-msg', refused.stderr)
        self.assertEqual(subprocess.run(commit + ['feat: x'], env=env).returncode, 0)

    def test_owner_hooks_path_and_different_ste_text_are_left_alone(self):
        self.git_global('core.hooksPath', '/owner/hooks')
        (self.home / '.codex/AGENTS.md').write_text('# Writing standard: ASD-STE100 with an expanded vocabulary\nolder text\n')
        run = self.run_installer()
        self.assertIn('core.hooksPath is /owner/hooks; left alone', run.stderr)
        self.assertIn('no ste100 markers', run.stderr)
        self.assertEqual(self.git_global('--get', 'core.hooksPath').stdout.strip(), '/owner/hooks')
        self.assertEqual((self.home / '.codex/AGENTS.md').read_text().count('# Writing standard'), 1)
        self.assertEqual(self.run_installer('status').returncode, 1)

    def test_the_bundle_names_the_naming_document_in_words(self):
        text = bundle(self).stdout
        self.assertIn('See docs/session-naming.md of the plugin sessions.', text)
        self.assertNotIn(str(ROOT / 'docs/session-naming.md'), text)

    def test_the_remote_rule_names_the_server_host_of_the_setting(self):
        self.assertIn('`ssh server`', bundle(self, '--client').stdout)
        made = bundle(self, '--client', RASPY_SERVER_HOST='build-host')
        self.assertIn('runs on build-host over SSH', made.stdout)
        self.assertIn('`ssh build-host`', made.stdout)
        self.assertNotIn('server over SSH', made.stdout)

    def test_plain_bundle_has_no_client_parts(self):
        text = bundle(self).stdout
        self.assertIn('CLIENT = False', text)
        self.assertNotIn('pre-tool-use-guard.sh"', text)
        self.assertEqual(subprocess.run([str(ROOT / 'bin/ai-title-bundle'), '--other'], capture_output=True).returncode, 2)


if __name__ == '__main__':
    unittest.main()
