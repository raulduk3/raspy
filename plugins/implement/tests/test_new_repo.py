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

    def test_the_repository_names_the_marketplace_and_three_plugins_of_raspy(self):
        """The project settings turn the plugins on; a person installs them one time on a new machine."""
        self.assertEqual(self.new_repo().returncode, 0)
        settings = json.loads((self.tmp / 'game/.claude/settings.json').read_text())
        self.assertEqual(settings['extraKnownMarketplaces'],
                         {'raspy': {'source': {'source': 'github', 'repo': 'raulduk3/raspy'}}})
        self.assertEqual(settings['enabledPlugins'], {'rules@raspy': True, 'implement@raspy': True, 'method@raspy': True})
        tracked = subprocess.run(['git', 'ls-files', '.claude'], cwd=self.tmp / 'game', capture_output=True, text=True)
        self.assertEqual(tracked.stdout.split(), ['.claude/settings.json'])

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
        self.assertEqual(result.returncode, 2)
        self.assertTrue(result.stdout.rstrip().endswith('Exit 0 on success.'), result.stdout)
        self.assertIn('--tier N', result.stdout)
        self.assertNotIn('platform', result.stdout)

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

    def test_the_marketplace_is_a_setting(self):
        self.env['RASPY_MARKETPLACE'] = 'other/tools'
        self.assertEqual(self.new_repo().returncode, 0)
        settings = json.loads((self.tmp / 'game/.claude/settings.json').read_text())
        self.assertEqual(settings['extraKnownMarketplaces']['raspy']['source']['repo'], 'other/tools')

    def test_the_template_names_no_platform_and_installs_no_unused_package(self):
        self.new_repo()
        game = self.tmp / 'game'
        for path in sorted(p for p in game.rglob('*') if p.is_file() and '.git' not in p.relative_to(game).parts):
            with self.subTest(file=str(path.relative_to(game))):
                self.assertNotRegex(path.read_text(), r'(?i)platform|engineering owner|jsonschema')

    def github(self, *args):
        """Run new-repo --github with a stand-in for gh that records each call and makes a bare remote."""
        log = self.tmp / 'gh.log'
        fake = self.tmp / 'fake'
        fake.mkdir(exist_ok=True)
        (fake / 'gh').write_text(
            '#!/bin/sh\n'
            'echo "$*" >> "$GH_LOG"\n'
            'if [ "$1 $2" = "repo create" ]; then\n'
            '  git init -q --bare "$GH_REMOTE" && git remote add origin "$GH_REMOTE"\n'
            'fi\n')
        (fake / 'gh').chmod(0o755)
        env = dict(self.env, PATH=f'{fake}:/usr/bin:/bin', GH_LOG=str(log), GH_REMOTE=str(self.tmp / 'remote.git'))
        result = subprocess.run([str(self.tmp / 'bin/new-repo'), str(self.tmp / 'game'), '--github', 'someone/game', *args],
                                capture_output=True, text=True, env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        return [line.rsplit('/', 1)[-1] for line in log.read_text().splitlines() if '/rulesets --input' in line]

    def test_tier_1_on_github_gets_rules_that_permit_a_push_of_the_base(self):
        self.assertEqual(self.github('--tier', '1'), ['main-tier1.json'])
        rules = json.loads((ROOT / 'github/rulesets/main-tier1.json').read_text())
        self.assertEqual(sorted(rule['type'] for rule in rules['rules']), ['deletion', 'non_fast_forward'])

    def test_tier_2_on_github_gets_rules_that_one_person_can_satisfy(self):
        self.assertEqual(self.github('--personal'), ['main-tier2.json'])
        rules = json.loads((ROOT / 'github/rulesets/main-tier2.json').read_text())
        pull = next(rule for rule in rules['rules'] if rule['type'] == 'pull_request')['parameters']
        self.assertEqual(pull['required_approving_review_count'], 0)
        self.assertFalse(pull['require_code_owner_review'])

    def test_tier_3_on_github_keeps_the_review_rules_on_both_branches(self):
        self.assertEqual(self.github(), ['develop.json', 'main.json'])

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
