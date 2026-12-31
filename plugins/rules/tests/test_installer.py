"""ai-guardrails: the parts, the clients that the machine has, the skills, the session entry and the values."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'lib'))
from raspy_rules import guardrails  # noqa: E402

COMMAND = ROOT / 'bin/ai-guardrails'


class Home(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.home = self.tmp / 'home'
        self.home.mkdir()
        # A command path with git and no client: the machine of the test has only what the test makes.
        self.bin = self.tmp / 'bin'
        self.bin.mkdir()
        for name in ('git', 'python3'):
            (self.bin / name).symlink_to(shutil.which(name))
        # The commands of raspy are on the command path already, as with an install of a machine.
        for path in sorted(ROOT.parent.glob('*/bin/*')):
            (self.bin / path.name).symlink_to(path)
        self.env = {'HOME': str(self.home), 'PATH': str(self.bin), 'GIT_CONFIG_NOSYSTEM': '1', 'PYTHONDONTWRITEBYTECODE': '1'}

    def run_command(self, *args):
        return subprocess.run([sys.executable, str(COMMAND), *args], env=self.env, capture_output=True, text=True, timeout=60)

    def tree(self):
        return sorted(str(path.relative_to(self.home)) for path in self.home.rglob('*') if not path.is_dir() or path.is_symlink())


class Parts(Home):
    def test_a_machine_with_no_client_gets_the_git_hooks_only(self):
        done = self.run_command('install')
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.tree(), ['.gitconfig'])
        self.assertIn(': git, commands', done.stderr)
        self.assertEqual((self.run_command('status').returncode, self.run_command('status').stdout), (0, ''))

    def test_each_client_that_is_there_gets_its_files_and_no_other_client(self):
        folders = {'codex': '.codex', 'pi': '.pi/agent', 'antigravity': '.gemini/antigravity'}
        for part, folder in folders.items():
            with self.subTest(part=part):
                shutil.rmtree(self.home)
                (self.home / folder).mkdir(parents=True)
                done = self.run_command('install')
                self.assertEqual(done.returncode, 0, done.stderr)
                tops = {path.split('/')[0] for path in self.tree()}
                self.assertEqual(tops, {folder.split('/')[0], '.agents', '.gitconfig'})
                self.assertEqual((self.run_command('status').returncode, self.run_command('status').stdout), (0, ''))

    def test_a_command_on_the_path_is_a_client(self):
        (self.bin / 'codex').symlink_to('/bin/true')
        self.run_command('install')
        self.assertTrue((self.home / '.codex/hooks.json').is_file())

    def test_a_person_can_select_a_part(self):
        for folder in ('.codex', '.pi/agent'):
            (self.home / folder).mkdir(parents=True)
        self.assertEqual(self.run_command('install', 'pi').returncode, 0)
        self.assertEqual({path.split('/')[0] for path in self.tree()}, {'.pi', '.agents'})
        self.assertEqual(self.run_command('status', 'pi').stdout, '')
        self.assertIn('.codex', self.run_command('status').stdout)

    def test_a_selected_client_that_is_absent_gives_one_line_and_no_file(self):
        done = self.run_command('install', 'git', 'codex')
        self.assertEqual((done.returncode, done.stderr), (1, 'ai-guardrails: this machine has no Codex; nothing written\n'))
        self.assertEqual(self.tree(), [])

    def test_claude_code_is_no_part_and_the_message_names_its_plugin(self):
        done = self.run_command('install', 'claude')
        self.assertEqual(done.returncode, 1)
        self.assertIn('/plugin install rules@raspy', done.stderr)
        self.assertEqual(self.tree(), [])

    def test_a_second_install_changes_nothing(self):
        for folder in ('.codex', '.pi/agent', '.gemini/antigravity'):
            (self.home / folder).mkdir(parents=True)
        self.run_command('install')
        before = {name: (self.home / name).lstat().st_mtime_ns for name in self.tree()}
        self.run_command('install')
        self.assertEqual({name: (self.home / name).lstat().st_mtime_ns for name in self.tree()}, before)


class Commands(Home):
    def setUp(self):
        super().setUp()
        for path in ROOT.parent.glob('*/bin/*'):
            (self.bin / path.name).unlink()
        self.folder = self.home / '.local/bin'

    def test_each_command_of_each_plugin_gets_a_link_and_runs(self):
        self.env['PATH'] += f':{self.folder}'
        done = self.run_command('install', 'commands')
        self.assertEqual((done.returncode, done.stderr), (0, f'ai-guardrails: equipped {self.home}: commands\n'))
        names = {path.name for path in ROOT.parent.glob('*/bin/*')}
        self.assertEqual({path.name for path in self.folder.iterdir()}, names)
        self.assertLessEqual({'raspy-spec', 'raspy-calc'}, names)
        self.assertEqual(self.run_command('status', 'commands').stdout, '')
        self.assertEqual(subprocess.run(['/bin/sh', '-c', 'raspy-calc --help'], env={**self.env, 'PATH': f'{self.env["PATH"]}:/usr/bin:/bin'},
                                        capture_output=True, text=True, timeout=60).returncode, 0)

    def test_a_folder_that_is_not_on_the_path_gives_a_note(self):
        done = self.run_command('install')
        self.assertIn(f'{self.folder} is not on the command path', done.stderr)
        self.assertIn('export PATH="$HOME/.local/bin:$PATH"', done.stderr)

    def test_a_file_of_the_user_stays_and_a_link_of_a_command_that_is_gone_goes(self):
        self.folder.mkdir(parents=True)
        (self.folder / 'raspy-calc').write_text('mine')
        (self.folder / 'raspy-gone').symlink_to(ROOT.parent / 'calc/bin/raspy-gone')
        (self.folder / 'other').symlink_to('/bin/true')
        done = self.run_command('install', 'commands')
        self.assertIn('raspy-calc: a file or a folder of its own; left alone', done.stderr)
        self.assertEqual((self.folder / 'raspy-calc').read_text(), 'mine')
        self.assertFalse((self.folder / 'raspy-gone').is_symlink())
        self.assertTrue((self.folder / 'other').is_symlink())


class Skills(Home):
    def test_a_link_of_ours_whose_skill_is_gone_goes_and_a_link_of_the_user_stays(self):
        base = self.home / '.agents/skills'
        base.mkdir(parents=True)
        (base / 'gone').symlink_to('/older/clone/plugins/rules/skills/gone')
        (base / 'develop').symlink_to('/older/clone/plugins/rules/skills/develop')
        (base / 'mine').symlink_to(self.tmp / 'elsewhere')
        (base / 'raspy').mkdir()
        notes = []
        guardrails.link_into(base, guardrails.wanted_skills(), notes)
        self.assertFalse((base / 'gone').is_symlink())
        self.assertEqual(os.readlink(base / 'develop'), str(guardrails.raspy_home() / 'plugins/rules/skills/develop'))
        self.assertTrue((base / 'mine').is_symlink())
        self.assertEqual([note for note in notes if 'left alone' in note], notes)


class SessionEntry(Home):
    def values(self):
        folder = self.tmp / 'values'
        folder.mkdir()
        (folder / 'machine.md').write_text('# Names of this machine\n\nThe owner is Sam.\n')
        (folder / 'owner-words.md').write_text('# Words\n\n| ship | DECIDED | Deploy to staging. |\n')
        return folder

    def test_the_block_has_its_parts_in_the_sequence(self):
        text = guardrails.block(self.values())
        places = [text.index(part) for part in ('read and apply', '## Output format', 'The owner is Sam.',
                                                guardrails.COMMIT_RULE, '| ship | DECIDED |')]
        self.assertEqual(places, sorted(places))

    def test_the_status_reports_a_block_whose_values_changed(self):
        (self.home / '.pi/agent').mkdir(parents=True)
        values = self.values()
        self.run_command('install', '--values', str(values))
        self.assertEqual(self.run_command('status', '--values', str(values)).stdout, '')
        (values / 'machine.md').write_text('The owner is Kim.\n')
        self.assertIn('session-entry block is out of date', self.run_command('status', '--values', str(values)).stdout)

    def test_a_values_folder_that_does_not_exist_stops_the_command(self):
        done = self.run_command('install', '--values', str(self.tmp / 'no'))
        self.assertEqual((done.returncode, self.tree()), (1, []))
        self.assertIn('no values folder', done.stderr)

    def test_the_lines_around_the_block_stay(self):
        path = self.home / 'AGENTS.md'
        path.write_text('Mine.\n')
        guardrails.write_block(path, guardrails.block_text('one'))
        path.write_text(path.read_text() + '\nAlso mine.\n')
        guardrails.write_block(path, guardrails.block_text('two', '', 'three'))
        self.assertEqual(path.read_text(), f'Mine.\n\n{guardrails.BEGIN}\ntwo\n\nthree\n{guardrails.END}\n\nAlso mine.\n')

    def test_the_session_entry_names_people_by_general_terms_and_no_client_as_the_only_one(self):
        text = (ROOT / 'skills/develop/SKILL.md').read_text()
        for term in ('the owner', 'the engineering role', 'operations role', 'the personal role', 'the machine'):
            self.assertIn(term, text, term)
        for part in ('## Output format', '## Source control', '**R1**', '**R10**', '| Tier | Kind | Refs | Landing |'):
            self.assertIn(part, text, part)
        for name in ('Claude', 'Codex', 'Gemini', 'GPT', 'Opus', 'Sonnet', 'Anthropic', 'OpenAI'):
            self.assertNotRegex(text, rf'\b{name}\b')


class HooksPath(Home):
    def test_a_hooks_path_of_the_owner_stays_and_an_old_one_of_ours_moves(self):
        for current, moved in (('/my/hooks', False), ('/older/plugins/rules/hooks/git', True)):
            (self.home / '.gitconfig').write_text(f'[core]\n\thooksPath = {current}\n')
            with mock.patch.dict(os.environ, self.env):
                notes = guardrails.hooks_setting(self.home)
                self.assertEqual(guardrails.hooks_path(self.home), str(ROOT / 'hooks/git') if moved else current)
            self.assertEqual(bool(notes), not moved)


if __name__ == '__main__':
    unittest.main()
