"""new-repo runs through a link (a client puts the bin folder of a plugin on the command path) and must still find
the templates of its plugin."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class NewRepo(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        (self.tmp / 'bin').mkdir()
        (self.tmp / 'bin/new-repo').symlink_to(ROOT / 'bin/new-repo')
        home = self.tmp / 'home'
        home.mkdir()
        self.config = self.tmp / 'config'
        # No language package manager on PATH keeps the run offline; the skeleton still commits.
        self.env = {'PATH': '/usr/bin:/bin', 'HOME': str(home), 'GIT_CONFIG_GLOBAL': str(home / '.gitconfig'),
                    'GIT_AUTHOR_NAME': 't', 'GIT_AUTHOR_EMAIL': 't@example.com',
                    'GIT_COMMITTER_NAME': 't', 'GIT_COMMITTER_EMAIL': 't@example.com',
                    'RASPY_REPOS': str(self.config / 'repos.conf')}

    def new_repo(self, *args):
        return subprocess.run([str(self.tmp / 'bin/new-repo'), str(self.tmp / 'game'), '--owner', 'someone', *args],
                              capture_output=True, text=True, env=self.env)

    def test_runs_through_a_link_like_the_installed_command(self):
        result = self.new_repo()
        self.assertNotIn('No such file or directory', result.stderr)
        self.assertTrue((self.tmp / 'game/AGENTS.md').is_file(), result.stderr)
        self.assertFalse((self.tmp / 'game/docs/spec').exists())

    def test_the_dependabot_zone_is_a_setting_with_utc_as_default(self):
        self.new_repo()
        self.assertIn('timezone: "Etc/UTC"', (self.tmp / 'game/.github/dependabot.yml').read_text())
        self.env['RASPY_TIME_ZONE'] = 'Europe/Berlin'
        other = self.tmp / 'other'
        subprocess.run([str(self.tmp / 'bin/new-repo'), str(other), '--owner', 'someone'], capture_output=True, text=True, env=self.env)
        self.assertIn('timezone: "Europe/Berlin"', (other / '.github/dependabot.yml').read_text())

    def branches(self, game):
        out = subprocess.run(['git', '-C', str(game), 'branch', '--format=%(refname:short)'],
                             capture_output=True, text=True)
        return sorted(out.stdout.split())

    def test_a_personal_repository_is_tier_2_on_main_with_no_develop_branch(self):
        result = self.new_repo('--register', '--personal')
        game = (self.tmp / 'game').resolve()
        branch = subprocess.run(['git', '-C', str(game), 'branch', '--show-current'], capture_output=True, text=True)
        self.assertEqual(branch.stdout.strip(), 'main')
        self.assertEqual(self.branches(game), ['main'])
        self.assertEqual((self.config / 'repos.conf').read_text(),
                         f'someone/game {game} local main tier=2 tracker=files\n')
        self.assertIn('Source control tier: 2 (', (game / 'AGENTS.md').read_text())
        self.assertNotIn('develop', (game / 'CONTRIBUTING.md').read_text())
        self.assertNotIn('develop', (game / '.github/workflows/checks.yml').read_text())
        self.assertIn('registered', result.stdout)

    def test_tier_1_is_main_only_and_the_tier_is_written(self):
        self.new_repo('--register', '--personal', '--tier', '1')
        game = (self.tmp / 'game').resolve()
        self.assertEqual(self.branches(game), ['main'])
        self.assertIn(' tier=1 tracker=files', (self.config / 'repos.conf').read_text())
        self.assertIn('Source control tier: 1 (', (game / 'AGENTS.md').read_text())

    def test_a_company_repository_is_tier_3_and_keeps_develop(self):
        self.new_repo('--register')
        game = (self.tmp / 'game').resolve()
        branch = subprocess.run(['git', '-C', str(game), 'branch', '--show-current'], capture_output=True, text=True)
        self.assertEqual(branch.stdout.strip(), 'develop')
        self.assertEqual(self.branches(game), ['develop', 'main'])
        self.assertEqual((self.config / 'repos.conf').read_text(),
                         f'someone/game {game} local develop tier=3 tracker=files\n')
        self.assertIn('Source control tier: 3 (', (game / 'AGENTS.md').read_text())

    def test_a_tier_outside_1_to_4_is_refused(self):
        result = self.new_repo('--tier', '7')
        self.assertEqual(result.returncode, 2)
        self.assertFalse((self.tmp / 'game').exists())

    def test_the_repository_depends_on_no_account_and_no_client(self):
        """No file of a new repository names a plugin marketplace, and no settings file turns on plugins."""
        self.assertEqual(self.new_repo().returncode, 0)
        game = self.tmp / 'game'
        self.assertFalse((game / '.claude').exists())
        found = subprocess.run(['git', 'grep', '-l', '-i', '-E', 'marketplace|enabledPlugins|[a-z0-9-]+/raspy"'], cwd=game, capture_output=True, text=True)
        self.assertEqual(found.stdout, '')

    def test_skeleton_is_language_neutral_and_versioned(self):
        result = self.new_repo()
        game = self.tmp / 'game'
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((game / 'scripts/check').is_file())
        self.assertTrue((game / 'scripts/version.py').is_file())
        self.assertTrue((game / 'scripts/checks/hygiene.py').is_file())
        self.assertTrue((game / 'docs/VERSIONING.md').is_file())
        self.assertFalse((game / 'package.json').exists())
        self.assertFalse((game / 'tsconfig.json').exists())
        version = subprocess.run(['python3', 'scripts/version.py'], cwd=game, capture_output=True, text=True)
        self.assertEqual(version.returncode, 0, version.stderr)
        self.assertEqual(version.stdout.strip(), '0.1.0')
        subprocess.run(['git', 'checkout', '-q', '-b', 'feat/branch-version'], cwd=game, check=True)
        (game / 'README.md').write_text((game / 'README.md').read_text() + '\nBranch work.\n')
        subprocess.run(['git', 'add', 'README.md'], cwd=game, check=True)
        subprocess.run(['git', 'commit', '-q', '-m', 'docs(repo): describe branch work'], cwd=game, check=True,
                       env=self.env)
        sha = subprocess.run(['git', 'rev-parse', '--short=8', 'HEAD'], cwd=game, capture_output=True, text=True)
        version = subprocess.run(['python3', 'scripts/version.py'], cwd=game, capture_output=True, text=True)
        self.assertEqual(version.stdout.strip(), f'0.1.1-feat-branch-version.1+{sha.stdout.strip()}')

    def test_the_help_is_the_full_usage_text(self):
        result = subprocess.run([str(self.tmp / 'bin/new-repo'), '--help'], capture_output=True, text=True, env=self.env)
        self.assertEqual(result.returncode, 0)
        self.assertIn('~/.config/raspy/repos.conf).', result.stdout)
        self.assertTrue(result.stdout.rstrip().endswith('.'), result.stdout)
        self.assertIn('--tier N', result.stdout)
        self.assertNotIn('platform', result.stdout)

    def test_a_wrong_option_gives_the_usage_on_the_error_stream(self):
        result = self.new_repo('--wrong')
        self.assertEqual((result.returncode, result.stdout), (2, ''))
        self.assertIn('--tier N', result.stderr)

    def test_no_git_identity_stops_the_command_before_it_writes(self):
        for name in ('GIT_AUTHOR_NAME', 'GIT_AUTHOR_EMAIL', 'GIT_COMMITTER_NAME', 'GIT_COMMITTER_EMAIL'):
            del self.env[name]
        gitconfig = Path(self.env['GIT_CONFIG_GLOBAL'])
        gitconfig.write_text('[user]\n\tuseConfigOnly = true\n')
        result = self.new_repo()
        self.assertEqual(result.returncode, 2)
        self.assertIn('git config --global user.name', result.stderr)
        self.assertFalse((self.tmp / 'game').exists())
        gitconfig.write_text('[user]\n\tname = t\n\temail = t@example.com\n')
        self.assertEqual(self.new_repo().returncode, 0)

    def test_the_text_gives_one_way_of_work_for_each_tier(self):
        want = {'1': 'Work on `main`', '2': 'one pull request to `main`', '3': 'one pull request to `develop`', '4': '`local/'}
        for tier, words in want.items():
            target = self.tmp / f'way{tier}'
            subprocess.run([str(self.tmp / 'bin/new-repo'), str(target), '--owner', 'someone', '--tier', tier],
                           capture_output=True, text=True, env=self.env)
            for name in ('AGENTS.md', 'CONTRIBUTING.md'):
                with self.subTest(tier=tier, file=name):
                    text = (target / name).read_text()
                    self.assertIn(words, text)
                    self.assertNotIn('No cumulative integration branches', text)

    def test_the_tier_line_names_the_registry_only_as_a_source_with_precedence(self):
        """With no --register the registry has no line, so the text must not cite a line as a fact."""
        self.new_repo('--personal')
        line = [l for l in (self.tmp / 'game/AGENTS.md').read_text().splitlines() if l.startswith('Source control tier:')]
        self.assertEqual(len(line), 1)
        self.assertRegex(line[0], r'^Source control tier: 2 \(a line of this repository in `~/\.config/raspy/repos\.conf` '
                                  r'has precedence, where one exists\)\.')

    def test_the_text_of_a_main_only_repository_has_no_leftover_of_develop(self):
        self.new_repo('--personal')
        game = self.tmp / 'game'
        for name in ('AGENTS.md', 'CONTRIBUTING.md', 'docs/VERSIONING.md', '.github/dependabot.yml',
                     '.github/workflows/checks.yml', '.github/workflows/release.yml', 'scripts/checks/hygiene.py'):
            with self.subTest(file=name):
                text = (game / name).read_text()
                self.assertNotIn('develop', text)
                self.assertNotIn('`main` or `main`', text)
                self.assertNotIn('@OWNER_NAME@', text)

    def test_the_owner_name_is_in_the_text_at_each_tier(self):
        self.env['RASPY_OWNER_NAME'] = 'Ana'
        for tier in ('1', '2', '3', '4'):
            with self.subTest(tier=tier):
                target = self.tmp / f'named{tier}'
                subprocess.run([str(self.tmp / 'bin/new-repo'), str(target), '--owner', 'someone', '--tier', tier],
                               capture_output=True, text=True, env=self.env)
                self.assertIn('Ana merges', (target / 'AGENTS.md').read_text())
                self.assertNotIn('@OWNER_NAME@', (target / 'AGENTS.md').read_text())

    def test_the_template_names_no_platform_and_installs_no_unused_package(self):
        self.new_repo()
        game = self.tmp / 'game'
        for path in sorted(p for p in game.rglob('*') if p.is_file() and '.git' not in p.relative_to(game).parts):
            with self.subTest(file=str(path.relative_to(game))):
                self.assertNotRegex(path.read_text(), r'(?i)platform|engineering owner|jsonschema')

    def run_github(self, *args):
        """Run new-repo --github with a stand-in for gh. It makes a bare remote and keeps the JSON of each branch rule."""
        fake, sent = self.tmp / 'fake', self.tmp / 'sent'
        fake.mkdir()
        sent.mkdir()
        (fake / 'gh').write_text(
            '#!/bin/sh\n'
            'if [ "$1 $2" = "repo create" ]; then\n'
            '  git init -q --bare "$GH_REMOTE" && git remote add origin "$GH_REMOTE"\n'
            'fi\n'
            'case "$*" in *"/rulesets --input "*) for last; do :; done; cp "$last" "$GH_SENT/";; esac\n')
        (fake / 'gh').chmod(0o755)
        env = dict(self.env, PATH=f'{fake}:/usr/bin:/bin', GH_SENT=str(sent), GH_REMOTE=str(self.tmp / 'remote.git'))
        result = subprocess.run([str(self.tmp / 'bin/new-repo'), str(self.tmp / 'game'), '--github', 'someone/game', *args],
                                capture_output=True, text=True, env=env)
        return result

    def github(self, *args):
        """Run it with success, and return the rules by the branch that they protect."""
        result = self.run_github(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        rules = {}
        for path in (self.tmp / 'sent').iterdir():
            body = json.loads(path.read_text())
            self.assertEqual((body['target'], body['enforcement']), ('branch', 'active'))
            (branch,) = body['conditions']['ref_name']['include']
            rules[branch.removeprefix('refs/heads/')] = {rule['type']: rule.get('parameters') for rule in body['rules']}
        return rules

    def hook(self, *refused):
        """A global pre-push hook, as the plugin rules has it, that refuses the branches in REFUSED."""
        hooks = self.tmp / 'hooks'
        hooks.mkdir()
        (hooks / 'pre-push').write_text(
            '#!/bin/sh\nwhile read -r local lsha remote rsha; do\n'
            f'  case "$remote" in {"|".join("refs/heads/" + name for name in refused)}) echo "hook: refused $remote" >&2; exit 1;; esac\n'
            'done\n')
        (hooks / 'pre-push').chmod(0o755)
        Path(self.env['GIT_CONFIG_GLOBAL']).write_text(f'[core]\n\thooksPath = {hooks}\n')

    def test_a_hook_that_refuses_the_first_push_leaves_nothing_on_github(self):
        for refused in ('main', 'develop'):
            with self.subTest(refused=refused):
                self.setUp()
                self.hook(refused)
                result = self.run_github('--register')
                self.assertEqual(result.returncode, 3, result.stderr)
                self.assertFalse((self.tmp / 'remote.git').exists())
                self.assertEqual(list((self.tmp / 'sent').iterdir()), [])
                self.assertIn(f'hook: refused refs/heads/{refused}', result.stderr)
                self.assertIn('nothing is on GitHub', result.stderr)
                for command in ('gh repo create someone/game', 'git push -q --no-verify -u origin main',
                                'git push -q --no-verify -u origin develop', 'develop.json', 'main.json'):
                    self.assertIn(command, result.stderr)
                # The local repository is complete.
                self.assertEqual(self.branches(self.tmp / 'game'), ['develop', 'main'])
                self.assertIn('someone/game', (self.config / 'repos.conf').read_text())

    def test_a_hook_that_permits_the_push_changes_nothing(self):
        self.hook('wip')
        self.assertEqual(sorted(self.github()), ['develop', 'main'])
        out = subprocess.run(['git', '-C', str(self.tmp / 'remote.git'), 'branch', '--format=%(refname:short)'],
                             capture_output=True, text=True)
        self.assertEqual(sorted(out.stdout.split()), ['develop', 'main'])

    def test_tier_1_on_github_permits_a_push_of_the_base(self):
        rules = self.github('--tier', '1')
        self.assertEqual(list(rules), ['main'])
        self.assertEqual(sorted(rules['main']), ['deletion', 'non_fast_forward'])

    def test_tier_2_on_github_lets_one_person_merge_their_own_pull_request(self):
        rules = self.github('--personal')
        self.assertEqual(list(rules), ['main'])
        pull = rules['main']['pull_request']
        self.assertEqual((pull['required_approving_review_count'], pull['require_code_owner_review'],
                          pull['require_last_push_approval']), (0, False, False))
        self.assertIn('required_status_checks', rules['main'])

    def test_tier_3_on_github_needs_the_approval_of_a_code_owner_on_both_branches(self):
        rules = self.github()
        self.assertEqual(sorted(rules), ['develop', 'main'])
        for branch in rules:
            pull = rules[branch]['pull_request']
            self.assertEqual((pull['required_approving_review_count'], pull['require_code_owner_review']), (1, True))

    def test_the_registry_line_of_a_github_repository_has_only_the_kept_fields(self):
        self.github('--personal', '--register')
        game = (self.tmp / 'game').resolve()
        self.assertEqual((self.config / 'repos.conf').read_text(), f'someone/game {game} owner main tier=2 tracker=github\n')

    def test_the_repository_states_its_tracker_so_that_no_registry_is_necessary(self):
        self.new_repo('--personal')
        self.assertIn('\nIssue tracker: files (', (self.tmp / 'game/AGENTS.md').read_text())

    def test_the_tracker_of_a_github_repository_is_github(self):
        self.github('--personal')
        self.assertIn('\nIssue tracker: github (', (self.tmp / 'game/AGENTS.md').read_text())

    def test_a_machine_with_no_registry_gets_no_word_about_one(self):
        result = self.new_repo('--personal')
        self.assertNotIn('repos.conf', result.stdout + result.stderr)
        self.assertFalse(self.config.exists())

    def test_an_already_listed_repository_is_not_told_to_add_itself(self):
        self.config.mkdir()
        game = self.tmp / 'game'
        game.mkdir()
        (self.config / 'repos.conf').write_text(f'someone/game {game.resolve()} local main tier=2\n')
        result = self.new_repo()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('already listed', result.stdout)
        self.assertNotIn('add this line', result.stdout)


if __name__ == '__main__':
    unittest.main()
