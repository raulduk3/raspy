# <!-- spec-names: keep-file -->
"""raspy-project: the project record is the source of the registry and of the check environment (docs/spec/SDD.md, area PJ)."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / 'bin/raspy-project'
# The specification tool is the plugin spec of raspy: these tests prove that it reads the records that raspy-project writes.
RASPY_SPEC = Path(os.environ.get('RASPY_HOME') or ROOT.parents[1]) / 'plugins/spec'
SPEC = RASPY_SPEC / 'bin/raspy-spec'
TIERS = ROOT / 'lib/raspy_rules/tiers.py'
HOOK = ROOT / 'hooks/check-once.sh'


def sh(cwd, *args):
    return subprocess.run(args, cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


class Fixture(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='project-record-'))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.projects, self.conf = self.tmp / 'projects', self.tmp / 'repos.conf'
        self.env = dict(os.environ, RASPY_PROJECTS=str(self.projects), RASPY_REPOS=str(self.conf),
                        RASPY_ENV_DIR=str(self.tmp / 'env.d'),
                        RASPY_STATE=str(self.tmp / 'state'), GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1')
        self.env.pop('RASPY_CHECK', None)
        for name in ('own', 'company', 'domains'):
            repo = self.tmp / name
            sh(self.tmp, 'git', 'init', '-q', '-b', 'main', str(repo))
            (repo / 'a.txt').write_text('a\n')
            sh(repo, 'git', 'add', '-A')
            sh(repo, 'git', '-c', 'user.name=t', '-c', 'user.email=t@example.invalid', 'commit', '-q', '-m', 'first')
        self.conf.write_text('# a note of the owner\n'
                             f'me/own {self.tmp}/own local main tier=2\n'
                             f'Org/company {self.tmp}/company owner develop keep=main,release slots=4\n'
                             f'me/domains {self.tmp}/domains local main tier=1 spec=domains decisions=frozen tasks=json\n')
        (self.tmp / 'env.d').mkdir()
        (self.tmp / 'env.d/company.sh').write_text('# pinned tools\nexport PATH="$HOME/.bun/bin:$PATH"\nexport BUN_PATH="$HOME/.bun/bin/bun"\n')

    def run_cli(self, *args, expected=0):
        done = subprocess.run([sys.executable, '-I', str(CLI), *args], env=self.env, capture_output=True, text=True,
                              stdin=subprocess.DEVNULL)   # no terminal: connect asks nothing
        self.assertEqual(done.returncode, expected, done.stdout + done.stderr)
        return done

    def tier(self, name):
        done = subprocess.run([sys.executable, '-I', str(TIERS), '--json', str(self.tmp / name)], env=self.env, capture_output=True, text=True)
        return json.loads(done.stdout)

    def record(self, name):
        return json.loads((self.projects / f'{name}.json').read_text())


class Record(Fixture):
    def test_import_makes_one_record_for_each_line_and_sync_gives_the_same_settings(self):   # SDD-PJ-01
        before = {name: self.tier(name) for name in ('own', 'company', 'domains')}
        done = self.run_cli('import')
        self.assertIn('3 records to write', done.stdout)
        self.assertFalse(self.projects.exists())   # nothing is written with no --write
        self.run_cli('import', '--write')
        own, company, domains = (self.record(n)['repositories'][0] for n in ('own', 'company', 'domains'))
        self.assertEqual((own['remote'], own['git']['tier'], own['git']['mode'], own['git']['base']), ('me/own', 2, 'local', 'main'))
        self.assertEqual(company['git'], {'tier': 3, 'mode': 'owner', 'base': 'develop', 'forge': 'github', 'keep': ['main', 'release'],
                                          'slots': 4, 'large': False})
        self.assertEqual(company['work'], {'tracker': 'github', 'tasks': 'md', 'decisions': 'none', 'incoming': 'state',
                                           'check_path': ['~/.bun/bin'], 'env': {'BUN_PATH': '~/.bun/bin/bun'}})
        self.assertEqual((domains['layout'], domains['work']['decisions'], domains['work']['tasks']), ('domains', 'frozen', 'json'))
        self.assertIn('2 files differ', self.run_cli('sync').stdout)
        self.run_cli('sync', '--check', expected=1)
        done = self.run_cli('sync', '--write')
        self.assertIn('# a note of the owner', (self.tmp / 'repos.conf.by-hand').read_text())   # the notes of the owner are kept one time
        self.assertTrue(self.conf.read_text().startswith('# Made by raspy-project sync'))
        for name in ('own', 'company'):   # no specification file: the record and the registry say none
            before[name]['spec'] = 'none'
        self.assertEqual({name: self.tier(name) for name in before}, before)
        self.assertIn(f'export PATH={Path.home()}/.bun/bin:"$PATH"', (self.tmp / 'env.d/company.sh').read_text())
        self.run_cli('sync', '--check')
        self.assertIn('equal to the records', self.run_cli('sync').stdout)
        self.assertIn('Each line of the registry has a record', self.run_cli('import').stdout)

    def test_import_notes_only_a_layout_that_the_line_states(self):
        done = self.run_cli('import')   # me/own and Org/company state no spec= and have no specification
        self.assertNotIn('the registry says spec=', done.stdout)
        self.conf.write_text(self.conf.read_text().replace('local main tier=2\n', 'local main tier=2 spec=single\n'))
        self.assertIn('me/own: the registry says spec=single and the record says layout none', self.run_cli('import').stdout)

    def test_import_of_a_sections_line_gives_the_two_folders_or_no_layout(self):
        # The registry field spec= has the layout of the record, also sections. A record with that layout needs
        # the two folders; a record without them does not load (review of 2026-12-21).
        for name, folders in (('parts', True), ('bare', False)):
            repo = self.tmp / name
            sh(self.tmp, 'git', 'init', '-q', '-b', 'main', str(repo))
            (repo / 'a.txt').write_text('a\n')
            if folders:
                for part in ('SRS', 'SDD'):
                    (repo / 'docs/spec' / part).mkdir(parents=True)
                    (repo / 'docs/spec' / part / 'one.md').write_text('# one\n')
            sh(repo, 'git', 'add', '-A')
            sh(repo, 'git', '-c', 'user.name=t', '-c', 'user.email=t@example.invalid', 'commit', '-q', '-m', 'first')
        with self.conf.open('a') as conf:
            conf.write(f'me/parts {self.tmp}/parts local main tier=2 spec=sections\n'
                       f'me/bare {self.tmp}/bare local main tier=2 spec=sections\n')
        done = self.run_cli('import', '--write')
        parts, bare = (self.record(n)['repositories'][0] for n in ('parts', 'bare'))
        self.assertEqual((parts['layout'], parts['srs'], parts['sdd']), ('sections', 'docs/spec/SRS', 'docs/spec/SDD'))
        self.assertEqual(bare['layout'], 'none')
        self.assertNotIn('srs', bare)
        self.assertIn('me/bare: the registry says spec=sections, but', done.stdout)
        self.run_cli('sync', '--write')   # each record loads, and the registry follows the records
        self.assertEqual((self.tier('parts')['spec'], self.tier('bare')['spec']), ('sections', 'none'))

    def test_the_record_is_the_source_a_change_of_it_changes_the_registry(self):   # SDD-PJ-01
        self.run_cli('import', '--write')
        self.run_cli('sync', '--write')
        data = self.record('company')
        data['repositories'][0]['git']['tier'] = 4
        data['repositories'][0]['layout'] = 'domains'   # the layout of the record gives the registry field spec=
        data['repositories'][0]['work']['check'] = 'make check'
        (self.projects / 'company.json').write_text(json.dumps(data))
        self.run_cli('sync', '--check', expected=1)
        self.run_cli('sync', '--write')
        tier = self.tier('company')
        self.assertEqual((tier['tier'], tier['spec']), ('4', 'domains'))
        self.assertIn("export RASPY_CHECK='make check'", (self.tmp / 'env.d/company.sh').read_text())
        shown = self.run_cli('show', str(self.tmp / 'company')).stdout
        self.assertIn('tier=4', shown)
        self.assertIn('"check": "make check"', shown)

    def test_the_registry_field_spec_has_the_layout_of_the_record(self):   # SDD-3.7
        self.run_cli('import', '--write')
        for layout in ('none', 'sections', 'single', 'domains'):
            data = self.record('company')
            data['repositories'][0]['layout'] = layout
            if layout == 'sections':
                data['repositories'][0].update(srs='docs/spec/SRS', sdd='docs/spec/SDD')
            (self.projects / 'company.json').write_text(json.dumps(data))
            self.run_cli('sync', '--write')
            line, = (line for line in self.conf.read_text().splitlines() if line.startswith('Org/company '))
            self.assertIn(f' spec={layout} ', line)
            self.assertEqual(self.tier('company')['spec'], layout)

    def test_a_ghost_project_keeps_its_tasks_in_the_side_folder(self):   # SDD-PJ-10
        self.run_cli('import', '--write')
        data = self.record('company')
        data['repositories'][0]['work']['tracker'] = 'side'
        (self.projects / 'company.json').write_text(json.dumps(data))
        self.assertIn('work.tracker is side, so the repository needs spec_root', self.run_cli('sync', expected=1).stderr)
        side = self.tmp / 'rig'
        sh(self.tmp, 'git', 'init', '-q', str(side))
        data['repositories'][0]['spec_root'] = str(side)
        (self.projects / 'company.json').write_text(json.dumps(data))
        self.run_cli('sync', '--write')
        tier = self.tier('company')
        self.assertEqual((tier['tracker'], tier['side']), ('side', str(side)))

    def test_sync_refuses_a_wrong_record_and_a_line_with_no_record(self):   # SDD-PJ-01
        self.assertIn('has no record with Git settings', self.run_cli('sync', expected=1).stderr)
        self.run_cli('import', '--write')
        data = self.record('own')
        data['repositories'][0]['git']['tier'] = 9
        (self.projects / 'own.json').write_text(json.dumps(data))
        self.assertIn('unknown or invalid field: tier=9', self.run_cli('sync', expected=1).stderr)
        data['repositories'][0]['git'] = {'tier': 2, 'mode': 'local', 'colour': 'red'}
        (self.projects / 'own.json').write_text(json.dumps(data))
        self.assertIn('git.colour is unknown', self.run_cli('sync', expected=1).stderr)
        shutil.copy(self.projects / 'company.json', self.projects / 'second.json')
        (self.projects / 'own.json').write_text(json.dumps(self.record('domains') | {'name': 'own'}))
        self.assertIn('is in two records', self.run_cli('sync', expected=1).stderr)
        self.assertEqual(self.conf.read_text().splitlines()[0], '# a note of the owner')   # nothing was written

    def test_an_environment_file_that_is_no_list_of_exports_stays_as_it_is(self):   # SDD-PJ-01
        (self.tmp / 'env.d/company.sh').write_text('export PATH="$HOME/.bun/bin:$PATH"\nsource ~/.secrets\n')
        done = self.run_cli('import', '--write')
        self.assertIn('is not `export NAME=value`', done.stdout)
        self.assertNotIn('check_path', self.record('company')['repositories'][0]['work'])
        self.run_cli('sync', '--write')
        self.assertIn('source ~/.secrets', (self.tmp / 'env.d/company.sh').read_text())

    def test_the_compiler_reads_a_record_that_holds_the_git_and_work_settings(self):   # SDD-PJ-01
        self.run_cli('import', '--write')
        done = subprocess.run([sys.executable, '-I', str(SPEC), 'check', 'own'], env=self.env, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_the_stop_check_runs_the_check_command_of_the_record(self):   # SDD-PJ-01
        self.run_cli('import', '--write')
        data = self.record('own')
        data['repositories'][0]['work']['check'] = 'echo the check of the record'
        (self.projects / 'own.json').write_text(json.dumps(data))
        self.run_cli('sync', '--write')
        env = dict(self.env, RASPY_CHECK='false')   # a variable of the session does not state the check
        done = subprocess.run(['bash', str(HOOK)], cwd=self.tmp / 'own', env=env, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn('the check of the record', done.stdout + done.stderr)
        done = subprocess.run(['bash', str(HOOK)], cwd=self.tmp / 'domains', env=env, capture_output=True, text=True)
        self.assertEqual(done.returncode, 2)   # no command in the record and no check in the repository
        self.assertIn('refusing to record a pass', done.stderr)


class Parts(Fixture):
    """A record states the parts of the platform that are on; a part that is off does not act (SDD-PJ-03, SDD-PJ-04)."""

    def setUp(self):
        super().setUp()
        self.run_cli('import', '--write')
        self.run_cli('sync', '--write')
        (self.tmp / 'gitconfig').write_text(f'[core]\n\thooksPath = {ROOT / "hooks/git"}\n[user]\n\tname = t\n\temail = t@example.invalid\n')
        self.env['GIT_CONFIG_GLOBAL'] = str(self.tmp / 'gitconfig')

    def parts(self, name, *on):
        data = self.record(name)
        data['parts'] = list(on)
        (self.projects / f'{name}.json').write_text(json.dumps(data))
        self.run_cli('sync', '--write')

    def commit(self, name, message):
        repo = self.tmp / name
        (repo / 'a.txt').write_text(message + '\n')
        sh(repo, 'git', 'add', '-A')
        return subprocess.run(['git', 'commit', '-q', '-m', message], cwd=repo, env=self.env, capture_output=True, text=True)

    def guard(self, name, command):
        done = subprocess.run([sys.executable, '-I', str(ROOT / 'hooks/guard_git.py'), '--cwd', str(self.tmp / name)], input=command,
                              env=self.env, capture_output=True, text=True)
        return done.returncode, done.stdout + done.stderr

    def test_a_record_with_no_list_has_each_part_on(self):   # SDD-PJ-03
        self.assertEqual(self.tier('company')['off'], '')
        self.assertNotIn('off=', self.conf.read_text())
        self.assertIn('each part', self.run_cli('show', str(self.tmp / 'company')).stdout)

    def test_the_git_rules_that_are_off_refuse_nothing(self):   # SDD-PJ-04
        attributed = 'feat: change\n\nCo-Authored-By: Claude <noreply@anthropic.com>'
        done = self.commit('company', attributed)   # tier 3 with the Git rules on: no attribution
        self.assertEqual(done.returncode, 1)
        self.assertIn('no tool or model attribution', done.stderr)
        self.assertEqual(self.guard('company', 'git push --no-verify origin main')[0], 2)
        self.parts('company', 'check', 'tree', 'loop', 'team')
        self.assertEqual(self.tier('company')['off'], 'git')
        self.assertEqual(self.commit('company', attributed).returncode, 0)
        self.assertEqual(self.guard('company', 'git push --no-verify origin main'), (0, ''))
        self.assertEqual(self.guard('company', 'gh pr merge 5')[0], 0)
        # The rules that protect the hooks of the platform are no rules of the project: they stay.
        self.assertEqual(self.guard('company', 'git config core.hooksPath /tmp/x')[0], 2)
        self.assertEqual(self.guard('own', 'git push --no-verify origin main')[0], 2)   # a second project is not changed

    def test_the_full_check_that_is_off_does_not_run_at_a_stop(self):   # SDD-PJ-04
        repo = self.tmp / 'own'
        (repo / 'bin').mkdir()
        (repo / 'bin/check').write_text('#!/bin/sh\nexit 1\n')
        (repo / 'bin/check').chmod(0o755)
        (repo / 'a.txt').write_text('a change that is not committed\n')   # a clean tree with nothing to push runs no check
        stop = lambda: subprocess.run(['bash', str(ROOT / 'hooks/stop-check.sh')], cwd=repo, env=self.env, input='', capture_output=True, text=True)
        self.assertEqual(stop().returncode, 2)   # the check fails and blocks the stop
        self.parts('own', 'git', 'tree', 'loop', 'team')
        done = stop()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn('the full check is off for this project', done.stdout)

    def test_the_tree_the_loop_and_the_team_that_are_off_do_not_act(self):   # SDD-PJ-04
        self.parts('own', 'git', 'check')
        self.assertEqual(self.tier('own')['off'], 'tree,loop,team')
        done = subprocess.run([sys.executable, '-I', str(SPEC), 'compile', 'own'], env=self.env, capture_output=True, text=True)
        self.assertEqual(done.returncode, 2)
        self.assertIn('the tree is off for the project own', done.stderr)
        # The loop and the team are not parts of this plugin: their commands test their own part that is off.

    def test_the_list_of_parts_turns_the_control_of_the_specification_on(self):   # SDD-PJ-03
        sys.path.insert(0, str(RASPY_SPEC / 'lib'))
        from raspy_spec import spectree
        os.environ['RASPY_PROJECTS'] = str(self.projects)
        self.addCleanup(os.environ.pop, 'RASPY_PROJECTS', None)
        load = lambda: spectree.load_config(self.projects / 'own.json')
        self.assertEqual((load()['control'], load()['parts']), (False, None))
        self.parts('own', 'git', 'check', 'tree', 'control')
        self.assertTrue(load()['control'])
        self.parts('own', 'git', 'check', 'tree')
        self.assertFalse(load()['control'])
        data = self.record('own')
        data['parts'] = ['git', 'colour']
        (self.projects / 'own.json').write_text(json.dumps(data))
        self.assertIn('parts is a list of: git, check, tree, control, loop, team', self.run_cli('sync', expected=1).stderr)


SDD = ('# SDD\n\n## AB. Area\n<!-- section: SDD-AB -->\n\n**AB-01.** The tool MUST read the input.\n'
       '<!-- id: SDD-AB-01 | tdd: none -->\n')


class Connect(Fixture):
    """connect writes a record and changes no tracked file; a session in the folder gets its rules (SDD-PJ-05, SDD-PJ-07)."""

    def setUp(self):
        super().setUp()
        self.run_cli('import', '--write')   # the registry lines of the fixture have records, so sync can run
        repo = self.foreign = self.tmp / 'Foreign'
        sh(self.tmp, 'git', 'init', '-q', '-b', 'main', str(repo))
        (repo / 'bin').mkdir()
        (repo / 'bin/check').write_text('#!/bin/sh\nexit 0\n')
        (repo / 'bin/check').chmod(0o755)
        (repo / 'docs/spec').mkdir(parents=True)
        (repo / 'docs/spec/SDD.md').write_text(SDD)
        (repo / 'AGENTS.md').write_text('Repository rule: say the word marigold.\n')
        (repo / '.gitignore').write_text('*.log\n')
        sh(repo, 'git', 'add', '-A')
        sh(repo, 'git', '-c', 'user.name=t', '-c', 'user.email=t@example.invalid', 'commit', '-q', '-m', 'first')
        sh(repo, 'git', 'remote', 'add', 'origin', 'git@github.com:Other/foreign-tool.git')

    def snapshot(self, repo):
        """The status, the index and the content of each file of the checkout (tracked or not)."""
        files = {str(p.relative_to(repo)): p.read_bytes() for p in sorted(repo.rglob('*')) if p.is_file() and '.git' not in p.relative_to(repo).parts}
        return (sh(repo, 'git', 'status', '--porcelain', '--ignored'), sh(repo, 'git', 'ls-files', '-s'), files,
                (repo / '.git/info/exclude').read_bytes() if (repo / '.git/info/exclude').exists() else b'')

    def test_connect_proposes_each_value_and_writes_nothing_with_no_confirmation(self):   # SDD-PJ-05
        done = self.run_cli('connect', str(self.foreign / 'docs'))   # a folder in the checkout: the checkout is connected
        for row in ('name: foreign', 'remote: Other/foreign-tool', 'tier: 3', 'mode: owner', 'base: main', 'forge: github',
                    'tracker: github', 'check: bin/check', 'layout: single'):
            self.assertIn(f'  {row}\n', done.stdout)
        self.assertIn('Nothing written', done.stdout)
        self.assertFalse((self.projects / 'foreign.json').exists())
        sh(self.foreign, 'git', 'remote', 'add', 'upstream', 'https://example.invalid/up/foreign.git')
        (self.foreign / 'bin/check').unlink()
        (self.foreign / 'package.json').write_text('{"scripts": {"check": "tsc"}}')
        done = self.run_cli('connect', str(self.foreign), '--layout', 'none')
        self.assertIn('  tier: 4\n', done.stdout)   # a fork has upstream
        self.assertIn('  check: bun run check\n', done.stdout)   # the order of hooks/check-once.sh
        self.assertIn('  layout: none\n', done.stdout)

    def test_connect_writes_the_record_and_changes_no_file_of_the_repository(self):   # SDD-PJ-05
        before = self.snapshot(self.foreign)
        self.assertIn('raspy-project sync --write', self.run_cli('connect', str(self.foreign), '--yes').stdout)
        self.assertEqual(self.snapshot(self.foreign), before)
        repo = self.record('foreign')['repositories'][0]
        self.assertEqual((repo['path'], repo['layout'], repo['remote']), (str(self.foreign), 'single', 'Other/foreign-tool'))
        self.assertEqual(repo['git'], {'tier': 3, 'mode': 'owner', 'base': 'main', 'forge': 'github'})
        self.assertEqual(repo['work'], {'tracker': 'github', 'tasks': 'md', 'decisions': 'none', 'incoming': 'state', 'check': 'bin/check'})
        self.run_cli('sync', '--write')
        self.assertEqual((self.tier('Foreign')['tier'], self.tier('Foreign')['repo']), ('3', 'Other/foreign-tool'))
        done = subprocess.run([sys.executable, '-I', str(SPEC), 'check', 'foreign'], env=self.env, capture_output=True, text=True)
        self.assertIn('1 SRS', done.stdout, done.stderr)
        self.assertEqual(self.snapshot(self.foreign), before)

    def test_a_second_connect_of_the_same_repository_is_refused(self):   # SDD-PJ-05
        self.assertIn('the record own.json exists', self.run_cli('connect', str(self.foreign), '--name', 'own', expected=1).stderr)
        self.run_cli('connect', str(self.foreign), '--yes')
        self.assertIn('already holds', self.run_cli('connect', str(self.foreign), '--name', 'other', '--yes', expected=1).stderr)
        sh(self.foreign, 'git', 'worktree', 'add', '-q', '--detach', str(self.tmp / 'wt'))
        self.assertIn('already holds', self.run_cli('connect', str(self.tmp / 'wt'), '--yes', expected=1).stderr)
        self.assertIn('is no folder', self.run_cli('connect', str(self.tmp / 'missing'), expected=1).stderr)

    def test_a_folder_with_no_git_connects_at_tier_0_and_its_line_gives_its_settings(self):   # SRS-PJ-05, SRS-SC-35
        plain = self.tmp / 'Plain'
        (plain / 'docs/tasks').mkdir(parents=True)
        (plain / 'docs/tasks/1.json').write_text('{}\n')
        (plain / 'scripts').mkdir()
        (plain / 'scripts/check').write_text('#!/bin/sh\n')
        (plain / 'scripts/check').chmod(0o755)
        (plain / 'docs/spec').mkdir()
        (plain / 'docs/spec/SRS.md').write_text('# SRS\n')
        (plain / 'docs/spec/SDD.md').write_text('# SDD\n')
        (plain / 'sub').mkdir()
        files = sorted(str(p) for p in plain.rglob('*'))
        done = self.run_cli('connect', str(plain / 'sub'), '--name', 'plain')   # a folder with no Git is itself the project
        self.assertIn(f'Proposed record for {plain / "sub"}', done.stdout)
        done = self.run_cli('connect', str(plain), '--yes')
        for row in ('name: plain', 'remote: local/plain', 'tier: 0', 'mode: local', 'base: (none)', 'forge: none',
                    'tracker: files', 'tasks: json', 'check: scripts/check', 'layout: single'):
            self.assertIn(f'  {row}\n', done.stdout)
        self.assertEqual(sorted(str(p) for p in plain.rglob('*')), files)   # connect writes no file into the folder
        repo = self.record('plain')['repositories'][0]
        self.assertEqual((repo['path'], repo['remote'], repo['layout']), (str(plain), 'local/plain', 'single'))
        self.assertEqual(repo['git'], {'tier': 0, 'mode': 'local', 'forge': 'none'})
        self.assertEqual(repo['work'], {'tracker': 'files', 'tasks': 'json', 'decisions': 'none', 'incoming': 'state',
                                        'check': 'scripts/check'})
        before = self.tier('Plain')
        self.assertEqual((before['registered'], before['repo'], before['decisions']), (0, '', 'open'))
        self.run_cli('sync', '--write')
        self.assertIn(f'local/plain {plain} local tier=0 forge=none tracker=files tasks=json', self.conf.read_text())
        for place in ('Plain', 'Plain/sub'):   # the line of the folder holds each folder in it
            record = self.tier(place)
            self.assertEqual((record['registered'], record['repo'], record['tier'], record['decisions'], record['tasks']),
                             (1, 'local/plain', '0', 'none', 'json'), place)
        (self.tmp / 'PlainTwo').mkdir()   # a folder with the same start of its name is not in the folder of the line
        record = self.tier('PlainTwo')
        self.assertEqual((record['registered'], record['repo'], record['tier']), (0, '', '0'))
        self.assertIn('already holds', self.run_cli('connect', str(plain / 'sub'), '--name', 'other', expected=1).stderr)

    def test_a_ghost_connect_names_the_side_folder_and_keeps_the_work_out_of_the_repository(self):   # SDD-PJ-05, SDD-PJ-10
        before = self.snapshot(self.foreign)
        side = self.tmp / 'rigs/foreign'
        self.run_cli('connect', str(self.foreign), '--ghost', '--side', str(side), '--yes')
        self.assertEqual(self.snapshot(self.foreign), before)
        self.assertEqual(sh(side, 'git', 'rev-parse', '--show-toplevel'), str(side))   # a new Git repository
        repo = self.record('foreign')['repositories'][0]
        self.assertEqual((repo['spec_root'], repo['layout']), (str(side), 'single'))
        self.assertEqual((repo['work']['tracker'], repo['work']['decisions'], repo['work']['incoming']), ('side', 'frozen', 'state'))
        self.run_cli('sync', '--write')
        self.assertEqual((self.tier('Foreign')['tracker'], self.tier('Foreign')['side']), ('side', str(side)))
        sh(self.tmp, 'git', 'init', '-q', str(self.tmp / 'second'))
        done = self.run_cli('connect', str(self.tmp / 'second'), '--ghost', '--side', str(self.tmp / 'second/rig'), '--check', '', '--yes', expected=1)
        self.assertIn('is in the checkout', done.stderr)   # the side folder is outside the repository
        self.assertFalse((self.projects / 'second.json').exists() or (self.tmp / 'second/rig').exists())

    def test_a_session_in_a_connected_folder_gets_the_parts_and_their_rules(self):   # SDD-PJ-07
        hook = json.loads((ROOT / 'hooks/claude-settings.hooks.json').read_text())['hooks']['SessionStart'][0]['hooks'][0]
        self.assertIn('bin/raspy-project brief --hook', hook['command'])
        brief = lambda cwd: subprocess.run([sys.executable, '-I', str(CLI), 'brief', '--hook'], input=json.dumps({'cwd': str(cwd)}),
                                           env=self.env, capture_output=True, text=True)
        done = brief(self.foreign)
        self.assertEqual((done.returncode, done.stdout), (0, ''))   # no record: no text
        self.run_cli('connect', str(self.foreign), '--yes')
        data = self.record('foreign')
        data['parts'] = ['git', 'check', 'tree']
        (self.projects / 'foreign.json').write_text(json.dumps(data))
        done = brief(self.foreign / 'docs/spec')
        self.assertEqual(done.returncode, 0, done.stderr)
        out = json.loads(done.stdout)['hookSpecificOutput']
        self.assertEqual(out['hookEventName'], 'SessionStart')
        text = out['additionalContext']
        for words in ('the project foreign', 'Tier 3, protected company', 'Base branch: main', 'Parts that are on: git (',
                      'Parts that are off: control, loop, team', 'Specification: layout single', 'Tasks: GitHub issues of Other/foreign-tool',
                      'Check: bin/check'):
            self.assertIn(words, text)
        self.assertNotIn('marigold', text)   # the instructions of the repository do not give the text
        self.assertEqual(self.run_cli('brief', str(self.foreign)).stdout.strip(), text)
        self.assertIn('no record holds', self.run_cli('brief', str(self.tmp), expected=1).stderr)
        bad = subprocess.run([sys.executable, '-I', str(CLI), 'brief', '--hook'], input='not json', env=self.env, capture_output=True, text=True)
        self.assertEqual((bad.returncode, bad.stdout), (0, ''))   # a fault never stops a session

    def test_the_read_commands_take_the_settings_as_arguments_where_no_record_exists(self):   # SDD-PJ-09
        spec = lambda *args: subprocess.run([sys.executable, '-I', str(SPEC), *args], cwd=self.foreign, env=self.env, capture_output=True, text=True)
        done = spec('compile', '--layout', 'single', '--no-fetch')
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn('Foreign: 1 SRS', done.stdout)
        self.assertEqual(sh(self.foreign, 'git', 'status', '--porcelain'), '')   # the page is in the Git folder
        done = spec('check', '--layout', 'single', '--root', str(self.foreign))
        self.assertIn('1 SRS', done.stdout, done.stderr)
        done = spec('why', 'AB-01', '--layout', 'single')
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn('The tool MUST read the input', done.stdout)
        self.assertEqual(spec('find', 'input', '--layout', 'single').returncode, 0)
        self.assertIn('not two of them', spec('check', 'own', '--layout', 'single').stderr)
        self.assertIn('the sections layout needs', spec('check', '--layout', 'sections').stderr)


    def test_a_tree_with_the_new_names_gets_a_record_of_schema_2_and_a_record_of_schema_1_stays(self):   # SDD-PJ-05
        fresh = self.tmp / 'Fresh'
        sh(self.tmp, 'git', 'init', '-q', '-b', 'main', str(fresh))
        (fresh / 'docs/spec').mkdir(parents=True)
        (fresh / 'docs/spec/SRS.md').write_text(SDD.replace('SDD-AB', 'SRS-AB').replace('tdd: none', 'sdd: none'))
        (fresh / 'docs/spec/SDD.md').write_text('# SDD\n')
        sh(fresh, 'git', 'add', '-A')
        sh(fresh, 'git', '-c', 'user.name=t', '-c', 'user.email=t@example.invalid', 'commit', '-q', '-m', 'first')
        self.run_cli('connect', str(fresh), '--check', '', '--yes')
        data = self.record('fresh')
        self.assertEqual((data['schema'], data['repositories'][0]['layout']), ('raspy.spec-tree@2', 'single'))
        self.assertFalse({'srs', 'sdd', 'tdd'} & set(data['repositories'][0]))   # the default places of the layout
        done = subprocess.run([sys.executable, '-I', str(SPEC), 'check', 'fresh'], env=self.env, capture_output=True, text=True)
        self.assertIn('fresh: 1 SRS (1 no SDD); 0 SDD (no item)', done.stdout, done.stderr)
        # One requirements file and one design file in other places: the record names them with the fields of @2.
        sh(fresh, 'git', 'mv', 'docs/spec', 'spec')
        sh(fresh, 'git', '-c', 'user.name=t', '-c', 'user.email=t@example.invalid', 'commit', '-q', '-m', 'move')
        (self.projects / 'fresh.json').unlink()
        self.assertIn('  srs: spec/SRS.md\n  sdd: spec/SDD.md\n', self.run_cli('connect', str(fresh), '--check', '', '--yes').stdout)
        repo = self.record('fresh')['repositories'][0]
        self.assertEqual((repo['srs'], repo['sdd'], 'tdd' in repo), ('spec/SRS.md', 'spec/SDD.md', False))
        self.assertIn('Specification: layout single in', self.run_cli('brief', str(fresh)).stdout)
        self.assertIn('(spec/SRS.md, spec/SDD.md)', self.run_cli('brief', str(fresh)).stdout)
        done = subprocess.run([sys.executable, '-I', str(SPEC), 'check', 'fresh'], env=self.env, capture_output=True, text=True)
        self.assertIn('fresh: 1 SRS', done.stdout, done.stderr)
        # An old tree keeps the fields of @1, and import does not change the schema of a record.
        self.run_cli('connect', str(self.foreign), '--yes')
        self.assertEqual(self.record('foreign')['schema'], 'raspy.spec-tree@1')
        self.run_cli('import', '--write')
        # A folder with no specification file gets @2: a new specification has the new names (SRS-PJ-14).
        self.assertEqual((self.record('foreign')['schema'], self.record('fresh')['schema'], self.record('own')['schema']),
                         ('raspy.spec-tree@1', 'raspy.spec-tree@2', 'raspy.spec-tree@2'))


class Examine(Fixture):
    """examine prints each setting with one value and one reason, the facts and the open settings (SRS-PJ-11, SRS-PJ-12)."""

    def setUp(self):
        super().setUp()
        self.run_cli('import', '--write')
        repo = self.old = self.tmp / 'Old'
        commit = ('-c', 'user.name=t', '-c', 'user.email=t@example.invalid', 'commit', '-q', '-m')
        self.git(self.tmp, 'init', '-q', '-b', 'main', str(repo))
        (repo / 'src').mkdir()
        (repo / 'tests').mkdir()
        (repo / 'src/model.py').write_text('VALUE = 1\n')
        (repo / 'src/scan.py').write_text('import model\n')
        (repo / 'tests/test_model.py').write_text('import unittest\n')
        (repo / 'requirements.txt').write_text('requests==2.32.5\n')
        (repo / 'README.md').write_text('# Old\n\nRun the tests.\n\n```\npython -m unittest discover -s tests\n```\n')
        (repo / '.gitignore').write_text('.venv/\n')
        self.git(repo, 'add', '-A')
        self.git(repo, *commit, 'first')
        self.git(self.tmp, 'init', '-q', '--bare', '-b', 'main', str(self.tmp / 'old.git'))
        self.git(repo, 'remote', 'add', 'origin', str(self.tmp / 'old.git'))
        self.git(repo, 'push', '-q', '-u', 'origin', 'main')
        self.git(repo, 'remote', 'set-head', 'origin', 'main')
        (repo / 'src/scan.py').write_text('import model\nprint(model.VALUE)\n')
        self.git(repo, *commit, 'second', '-a')   # main is one commit ahead of origin/main
        self.git(repo, 'branch', 'wip/x')

    def git(self, cwd, *args):
        """A Git command with the environment of the test: no global hook of the machine acts on the fixture."""
        return subprocess.run(('git',) + args, cwd=cwd, env=self.env, check=True, capture_output=True, text=True).stdout.strip()

    def examine(self, *args):
        return json.loads(self.run_cli('examine', *args, '--json').stdout)

    def rows(self, data):
        return {(row['level'], row['key']): row for row in data['settings']}

    def snapshot(self, repo):
        files = {str(p.relative_to(repo)): p.read_bytes() for p in sorted(repo.rglob('*')) if p.is_file() and '.git' not in p.relative_to(repo).parts}
        return self.git(repo, 'status', '--porcelain', '--ignored'), self.git(repo, 'ls-files', '-s'), files

    def agent(self, name, cwd):
        """A live process with the name of an agent and its working folder in CWD (as the guard tests make one)."""
        exe = self.tmp / 'bin' / name
        exe.parent.mkdir(exist_ok=True)
        if not exe.exists():
            shutil.copy(shutil.which('bash'), exe)
        process = subprocess.Popen([str(exe), '-c', 'read -r _'], cwd=cwd, stdin=subprocess.PIPE)
        self.addCleanup(process.wait)
        self.addCleanup(process.stdin.close)
        self.addCleanup(process.kill)
        link = Path(f'/proc/{process.pid}/exe')
        for _ in range(200):
            if not link.parent.is_dir() or os.path.realpath(link) == os.path.realpath(exe):
                break
            time.sleep(0.01)
        return process

    def test_each_key_of_the_record_tables_has_one_row_with_a_value_a_source_and_a_reason(self):   # SRS-PJ-11
        sys.path[:0] = [str(ROOT / 'lib'), str(RASPY_SPEC / 'lib')]
        self.addCleanup(lambda: sys.path.__delitem__(slice(0, 2)))
        from raspy_rules import projectrecord
        from raspy_spec import spectree
        before = self.snapshot(self.old)
        data = self.examine(str(self.old / 'src'))   # a folder in the checkout: the checkout is examined
        self.assertEqual(self.snapshot(self.old), before)   # the command writes no file
        self.assertEqual((data['folder'], data['record']), (str(self.old), None))
        rows = self.rows(data)
        self.assertEqual(len(rows), len(data['settings']))   # one row for each key
        wanted = [('repository', f'git.{key}') for key in projectrecord.GIT] + [('repository', f'work.{key}') for key in projectrecord.WORK]
        wanted += [('project', f'parts.{part}') for part in projectrecord.PARTS]
        wanted += [('repository', key) for key in spectree.repo_fields(rows['project', 'schema']['value']) if key not in ('git', 'work', 'reasons')]
        wanted += [('project', key) for key in spectree.TOP_FIELDS if key != 'reasons']   # the object of the reasons is no setting
        self.assertEqual([key for key in wanted if key not in rows], [])
        for key, row in rows.items():
            self.assertIn(row['source'], ('repository', 'record', 'default', 'open'), key)
            self.assertTrue(row['reason'] and '\n' not in row['reason'], key)
        value = lambda key: (rows['repository', key]['value'], rows['repository', key]['source'])
        self.assertEqual(value('git.tier'), (3, 'default'))
        self.assertEqual(value('git.base'), ('main', 'repository'))
        self.assertEqual(value('git.forge'), ('bare', 'repository'))
        self.assertEqual(value('git.slots'), (2, 'default'))
        self.assertEqual(value('work.tracker'), ('files', 'default'))
        self.assertEqual(value('layout'), ('none', 'repository'))
        self.assertEqual(value('path'), (str(self.old), 'repository'))
        self.assertEqual((rows['project', 'name']['value'], rows['project', 'parts.control']['value']), ('old', 'off'))

    def test_a_repository_with_tests_and_no_check_file_has_an_open_check_with_its_candidates(self):   # SRS-PJ-12
        data = self.examine(str(self.old))
        check = self.rows(data)['repository', 'work.check']
        self.assertEqual((check['value'], check['source']), (None, 'open'))
        self.assertEqual(check['candidates'], [{'command': 'python -m unittest discover -s tests', 'file': 'README.md', 'line': 6}])
        self.assertEqual(data['open'], ['work.check'])
        text = self.run_cli('examine', str(self.old)).stdout
        self.assertIn('work.check: (open)', text)
        self.assertIn('python -m unittest discover -s tests  (README.md:6)', text)
        # connect takes the same rows: a write with no questions stops, and the owner gives the value or says none.
        self.assertIn('  check: (open)\n', self.run_cli('connect', str(self.old)).stdout)
        done = self.run_cli('connect', str(self.old), '--yes', expected=1)
        self.assertIn('open settings: check', done.stderr)
        self.assertFalse((self.projects / 'old.json').exists())
        self.run_cli('connect', str(self.old), '--yes', '--check', 'python -m unittest discover -s tests')
        self.assertEqual(self.record('old')['repositories'][0]['work']['check'], 'python -m unittest discover -s tests')
        (self.projects / 'old.json').unlink()
        self.run_cli('connect', str(self.old), '--yes', '--check', '')
        self.assertNotIn('check', self.record('old')['repositories'][0]['work'])
        (self.old / 'bin').mkdir()
        (self.old / 'bin/check').write_text('#!/bin/sh\n')
        (self.old / 'bin/check').chmod(0o755)
        (self.projects / 'old.json').unlink()
        check = self.rows(self.examine(str(self.old)))['repository', 'work.check']
        self.assertEqual((check['value'], check['source']), ('bin/check', 'repository'))

    def test_the_facts_name_the_languages_the_remotes_the_branches_and_the_worktrees_with_a_live_agent(self):   # SRS-PJ-11
        second = self.tmp / 'Old-second'
        self.git(self.old, 'worktree', 'add', '-q', str(second), 'wip/x')
        process = self.agent('claude', second / 'src')
        facts = self.examine(str(self.old))['facts']
        self.assertEqual(facts['languages'], [{'language': 'Python', 'files': 3}])
        self.assertEqual(facts['build_files'], ['requirements.txt'])
        self.assertEqual(facts['remotes'], [{'name': 'origin', 'url': str(self.tmp / 'old.git')}])
        branches = {row['name']: row for row in facts['branches']}
        self.assertEqual(branches['main'], {'name': 'main', 'upstream': 'origin/main', 'ahead': 1, 'behind': 0})
        self.assertEqual(branches['wip/x'], {'name': 'wip/x', 'upstream': None, 'ahead': 0, 'behind': 0})
        self.assertEqual(facts['worktrees'], [{'path': str(self.old), 'branch': 'main', 'live': []},
                                              {'path': str(second), 'branch': 'wip/x', 'live': [{'pid': process.pid, 'name': 'claude'}]}])
        text = self.run_cli('examine', str(self.old)).stdout
        self.assertIn(f'{second}  [wip/x]  live: claude (process {process.pid})', text)
        # The agent that runs the command is no different session.
        process.kill()
        process.wait()
        script = f'{sys.executable} -I {CLI} examine {self.old} --json; :'
        done = subprocess.run([str(self.tmp / 'bin/claude'), '-c', script], cwd=second, env=self.env, capture_output=True, text=True, timeout=60)
        self.assertEqual([row['live'] for row in json.loads(done.stdout)['facts']['worktrees']], [[], []], done.stderr)

    def test_a_possible_secret_gives_its_place_and_never_its_text(self):   # SRS-PJ-11
        key = 'a1b2c3d4' * 4   # made here, so that this file holds no text with the form of a key
        token = 'sk-' + 'x9' * 15
        (self.old / 'src/odds.py').write_text(f'import os\n\nPAID_KEY = "{key}"\nNAME = "plain_name_of_a_thing"\n')
        (self.old / 'notes.txt').write_text(f'first line\nthe service gave {token} to us\n')
        (self.old / '.env').write_text(f'ODDS={key}\n')
        (self.old / '.env.example').write_text('ODDS=\n')
        self.git(self.old, 'add', '-A', '-f')
        done = self.run_cli('examine', str(self.old), '--json')
        self.assertEqual(json.loads(done.stdout)['facts']['secrets'], [
            {'path': '.env', 'line': None, 'kind': 'a secret name'},
            {'path': 'notes.txt', 'line': 2, 'kind': 'the form of a key'},
            {'path': 'src/odds.py', 'line': 3, 'kind': 'the form of a key'}])
        text = self.run_cli('examine', str(self.old))
        self.assertIn('src/odds.py:3  (the form of a key)', text.stdout)
        for out in (done.stdout, done.stderr, text.stdout, text.stderr):
            self.assertNotIn(key, out)
            self.assertNotIn(token, out)

    def test_a_folder_that_a_record_holds_gets_the_values_of_the_record(self):   # SRS-PJ-11
        data = self.examine(str(self.tmp / 'own'))
        self.assertEqual(data['record'], str(self.projects / 'own.json'))
        rows = self.rows(data)
        self.assertEqual((rows['repository', 'git.tier']['value'], rows['repository', 'git.tier']['source']), (2, 'record'))
        self.assertEqual((rows['repository', 'remote']['value'], rows['repository', 'remote']['source']), ('me/own', 'record'))
        self.assertEqual((rows['repository', 'test']['value'], rows['repository', 'test']['source']), (None, 'default'))
        self.assertEqual(data['open'], [])
        self.assertIn('is no folder', self.run_cli('examine', str(self.tmp / 'missing'), expected=1).stderr)


class Change(Fixture):
    """connect names a record of a clone of the same repository, and set changes a record (SRS-PJ-13, SRS-PJ-14)."""

    def setUp(self):
        super().setUp()
        # The repositories of Fixture can share one commit hash: one tree, made in one second. This one has its own first commit.
        self.git(self.tmp, 'init', '-q', '-b', 'main', str(self.tmp / 'first'))
        (self.tmp / 'first/only.txt').write_text('only this repository has this file\n')
        self.git(self.tmp / 'first', 'add', '-A')
        self.git(self.tmp / 'first', '-c', 'user.name=t', '-c', 'user.email=t@example.invalid', 'commit', '-q', '-m', 'first')
        self.conf.write_text(self.conf.read_text() + f'me/first {self.tmp}/first local main tier=2\n')
        self.run_cli('import', '--write')
        self.copy = self.tmp / 'Copy'
        self.git(self.tmp, 'clone', '-q', str(self.tmp / 'first'), str(self.copy))   # a second clone: the same first commit

    def git(self, cwd, *args):
        return subprocess.run(('git',) + args, cwd=cwd, env=self.env, check=True, capture_output=True, text=True).stdout.strip()

    def files(self):
        return {file.name: file.read_bytes() for file in sorted(self.projects.glob('*.json'))}

    def test_connect_names_the_record_of_a_clone_and_writes_nothing_with_no_answer(self):   # SRS-PJ-13
        before = self.files()
        done = self.run_cli('connect', str(self.copy), '--check', '', '--yes')
        for words in (str(self.projects / 'first.json'), str(self.tmp / 'first'), str(self.copy), 'the same first commit',
                      '--same move', '--same second', 'Nothing written'):
            self.assertIn(words, done.stdout)
        self.assertEqual(self.files(), before)
        # A fork has the same first commit and a different remote: the same question, and no decision.
        self.git(self.copy, 'remote', 'set-url', 'origin', 'https://example.invalid/other/fork.git')
        done = self.run_cli('connect', str(self.copy), '--check', '', '--yes')
        self.assertIn('--same move', done.stdout)
        self.assertEqual(self.files(), before)
        clones = json.loads(self.run_cli('examine', str(self.copy), '--json').stdout)['facts']['records_of_clones']
        self.assertEqual(clones, [{'record': str(self.projects / 'first.json'), 'folder': str(self.tmp / 'first'), 'exists': True,
                                   'shares': ['the same first commit']}])

    def test_the_answer_second_writes_a_record_with_its_own_name(self):   # SRS-PJ-13
        before = self.files()
        self.run_cli('connect', str(self.copy), '--same', 'second', '--check', '', '--yes')
        after = self.files()
        self.assertEqual(after.pop('copy.json') and after, before)   # the record of the first clone stays as it is
        self.assertEqual(self.record('copy')['repositories'][0]['path'], str(self.copy))

    def test_the_answer_move_gives_the_record_the_folder_the_remote_and_a_new_name(self):   # SRS-PJ-13, SRS-PJ-14
        self.git(self.copy, 'remote', 'set-url', 'origin', 'git@github.com:me/first-tool.git')
        old = self.record('first')
        done = self.run_cli('connect', str(self.copy), '--same', 'move', '--name', 'first-tool', '--yes')
        self.assertIn(f'path: {self.tmp / "first"} -> {self.copy}', done.stdout)
        self.assertIn('remote: me/first -> me/first-tool', done.stdout)
        self.assertFalse((self.projects / 'first.json').exists())
        new = self.record('first-tool')
        self.assertEqual((new['name'], new['repositories'][0]['name'], new['repositories'][0]['path'], new['repositories'][0]['remote']),
                         ('first-tool', 'first-tool', str(self.copy), 'me/first-tool'))
        self.assertEqual((new['reasons'], new['repositories'][0].pop('reasons')),
                         ({'name': 'the owner gave this value'}, {'path': 'the owner moved the record to this clone of the repository',
                                                                   'remote': 'the address of origin of this clone'}))
        new.pop('reasons')
        for data in (old, new):   # each other field keeps its value
            data.pop('name')
            for key in ('name', 'path', 'remote'):
                data['repositories'][0].pop(key)
        self.assertEqual(new, old)
        self.assertNotIn('copy.json', self.files())
        self.run_cli('sync', '--write')   # the sync accepts the moved record
        self.assertEqual((self.tier('Copy')['repo'], self.tier('first')['registered']), ('me/first-tool', 0))

    def test_the_answer_move_refuses_an_option_for_a_different_setting(self):   # SRS-PJ-13
        before = self.files(), (self.projects / 'first.json').read_text(), self.conf.read_text()
        for option in (('--tier', '1'), ('--check', 'make test'), ('--base', 'main'), ('--layout', 'single'), ('--ghost',)):
            with self.subTest(option=option[0]):
                done = self.run_cli('connect', str(self.copy), '--same', 'move', *option, '--yes', expected=1)
                self.assertIn(f'--same move changes only the folder and the remote name of the record; it does not use {option[0]}', done.stderr)
                self.assertIn('raspy-project set first KEY=VALUE', done.stderr)
        self.assertEqual((self.files(), (self.projects / 'first.json').read_text(), self.conf.read_text()), before)

    def test_a_record_with_the_old_schema_gets_the_new_names_where_the_folder_has_no_specification(self):   # SRS-PJ-14
        # A record of before this rule: the old schema, with its two place fields and their reasons.
        data = self.record('first')
        self.assertEqual(data['schema'], 'raspy.spec-tree@2')   # import: the folder has no specification file
        data['schema'] = 'raspy.spec-tree@1'
        data['repositories'][0].update(sdd='notes/REQ.md', tdd='notes/DESIGN.md', reasons={'sdd': 'the requirements', 'tdd': 'the design'})
        (self.projects / 'first.json').write_text(json.dumps(data))
        done = self.run_cli('set', 'first', 'slots=3', '--reason', 'a test of the schema', '--yes')
        self.assertIn('  schema: raspy.spec-tree@1 -> raspy.spec-tree@2\n', done.stdout)
        new = self.record('first')
        repo = new['repositories'][0]
        self.assertEqual((new['schema'], repo['srs'], repo['sdd'], 'tdd' in repo),
                         ('raspy.spec-tree@2', 'notes/REQ.md', 'notes/DESIGN.md', False))
        self.assertEqual(repo['reasons'], {'srs': 'the requirements', 'sdd': 'the design', 'git.slots': 'a test of the schema'})
        self.assertNotIn('schema:', self.run_cli('set', 'first', 'slots=2', '--reason', 'a second change', '--yes').stdout)

    def test_a_record_of_a_tree_with_the_old_names_keeps_the_old_schema(self):   # SRS-PJ-14
        first = self.tmp / 'first'
        (first / 'docs/spec').mkdir(parents=True)
        (first / 'docs/spec/SDD.md').write_text('# The requirements, with the old name\n')
        (first / 'docs/spec/TDD.md').write_text('# The design, with the old name\n')
        self.git(first, 'add', '-A')
        self.git(first, '-c', 'user.name=t', '-c', 'user.email=t@example.invalid', 'commit', '-q', '-m', 'an old tree')
        data = self.record('first')
        data['schema'] = 'raspy.spec-tree@1'
        (self.projects / 'first.json').write_text(json.dumps(data))
        done = self.run_cli('set', 'first', 'slots=3', 'layout=single', '--reason', 'a test of the schema', '--yes')
        self.assertNotIn('schema:', done.stdout)
        self.assertEqual(self.record('first')['schema'], 'raspy.spec-tree@1')

    def test_the_question_says_that_the_folder_of_the_record_does_not_exist(self):   # SRS-PJ-13
        shutil.rmtree(self.tmp / 'first')
        self.git(self.copy, 'remote', 'set-url', 'origin', 'https://github.com/me/first.git')   # the remote name of the record
        done = self.run_cli('connect', str(self.copy), '--check', '', '--yes')
        self.assertIn(f'{self.tmp / "first"} (this folder does not exist)', done.stdout)
        self.assertIn('the remote name of the record', done.stdout)
        self.assertIn('Nothing written', done.stdout)

    def test_set_changes_the_named_settings_and_keeps_each_other_field(self):   # SRS-PJ-14
        old = self.record('first')
        before = self.files()
        done = self.run_cli('set', 'first', 'tier=1', f'path={self.copy}', '--reason', 'a test of the change')   # no terminal and no --yes: the change is shown only
        self.assertIn('  git.tier: 2 -> 1\n', done.stdout)
        self.assertIn('Nothing written', done.stdout)
        self.assertEqual(self.files(), before)
        self.run_cli('sync', '--write')
        registry = self.conf.read_text()
        self.assertIn(f'me/first {self.tmp}/first local main tier=2', registry)
        done = self.run_cli('set', 'first', 'tier=1', f'path={self.copy}', 'git.slots=3', '--reason', 'a test of the change', '--yes')
        # The line of the old folder leaves the registry with the record, so that the sync accepts the record.
        self.assertIn(f'removed from the registry, the line of the old folder: me/first {self.tmp}/first local main tier=2', done.stdout)
        self.assertEqual(self.conf.read_text(), ''.join(line for line in registry.splitlines(True) if not line.startswith('me/first ')))
        for words in ('  git.tier: 2 -> 1\n', f'  path: {self.tmp / "first"} -> {self.copy}\n', '  git.slots: 2 -> 3\n',
                      f'registry line: me/first {self.copy} local main tier=1', 'raspy-project sync --write'):
            self.assertIn(words, done.stdout)
        new = self.record('first')
        self.assertEqual((new['repositories'][0]['git']['tier'], new['repositories'][0]['git']['slots'], new['repositories'][0]['path']),
                         (1, 3, str(self.copy)))
        self.assertEqual(new['repositories'][0].pop('reasons'), {key: 'a test of the change' for key in ('git.tier', 'path', 'git.slots')})
        for data in (old, new):
            data['repositories'][0].pop('path')
            for key in ('tier', 'slots'):
                data['repositories'][0]['git'].pop(key)
        self.assertEqual(new, old)
        self.run_cli('sync', '--write')
        self.assertEqual((self.tier('Copy')['tier'], self.tier('Copy')['slots'], self.tier('first')['registered']), ('1', '3', 0))

    def test_set_changes_the_parts_the_check_and_the_name_of_a_record(self):   # SRS-PJ-14
        done = self.run_cli('set', 'first', 'parts=git,check', 'check=bin/check', 'keep=main,release', 'large=true', '--reason', 'a test of the change', '--yes')
        self.assertIn('off=tree,loop,team', done.stdout)
        data = self.record('first')
        self.assertEqual((data['parts'], data['repositories'][0]['work']['check'], data['repositories'][0]['git']['keep'],
                          data['repositories'][0]['git']['large']), (['git', 'check'], 'bin/check', ['main', 'release'], True))
        self.run_cli('set', 'first', 'parts=', 'check=', '--yes')   # an empty value takes the setting out
        data = self.record('first')
        self.assertFalse('parts' in data or 'check' in data['repositories'][0]['work'])
        self.run_cli('set', 'first', 'name=mine', '--reason', 'a test of the change', '--yes')
        self.assertFalse((self.projects / 'first.json').exists())
        self.assertEqual((self.record('mine')['name'], self.record('mine')['repositories'][0]['name']), ('mine', 'mine'))
        self.assertIn('the record company.json exists', self.run_cli('set', 'mine', 'name=company', '--reason', 'a test of the change', '--yes', expected=1).stderr)

    def test_set_refuses_an_unknown_key_and_a_wrong_value_and_writes_nothing(self):   # SRS-PJ-14
        before = self.files()
        for change, words in (('colour=red', 'colour is no setting'), ('tier=9', 'tier=9'), ('forge=gitlab', 'forge=gitlab'),
                              ('tier=two', 'tier'), ('tier=', 'git.tier is necessary'), ('parts=git,paint', 'parts'),
                              ('layout=flat', 'layout'), (f'path={self.tmp / "missing"}', 'is no folder'),
                              (f'path={self.tmp / "company"}', 'already holds'), ('tier', 'KEY=VALUE')):
            self.assertIn(words, self.run_cli('set', 'first', change, '--reason', 'a test of the change', '--yes', expected=1).stderr, change)
        self.assertIn('no record', self.run_cli('set', 'absent', 'tier=1', '--yes', expected=1).stderr)
        self.assertEqual(self.files(), before)

    def test_the_brief_names_the_command_that_changes_a_setting(self):   # SRS-PJ-14
        self.assertIn('Change a setting with: raspy-project set first KEY=VALUE', self.run_cli('brief', str(self.tmp / 'first')).stdout)


class Reasons(Fixture):
    """A record holds one reason for each setting that the owner confirmed through the record command (SRS-PJ-21)."""

    def setUp(self):
        super().setUp()
        self.run_cli('import', '--write')
        repo = self.tool = self.tmp / 'Tool'
        sh(self.tmp, 'git', 'init', '-q', '-b', 'main', str(repo))
        (repo / 'bin').mkdir()
        (repo / 'bin/check').write_text('#!/bin/sh\nexit 0\n')
        (repo / 'bin/check').chmod(0o755)
        sh(repo, 'git', 'add', '-A')
        sh(repo, 'git', '-c', 'user.name=t', '-c', 'user.email=t@example.invalid', 'commit', '-q', '-m', 'first')
        sh(repo, 'git', 'remote', 'add', 'origin', 'git@github.com:Me/tool.git')

    def generated(self):
        self.run_cli('sync', '--write')
        return self.conf.read_text(), {file.name: file.read_text() for file in sorted((self.tmp / 'env.d').iterdir())}

    def test_connect_writes_the_reason_of_the_examination_for_each_setting_of_the_record(self):   # SRS-PJ-21
        self.run_cli('connect', str(self.tool), '--yes')
        data = self.record('tool')
        repo = data['repositories'][0]
        wanted = ['path', 'layout', 'remote'] + [f'git.{key}' for key in repo['git']] + [f'work.{key}' for key in repo['work']]
        self.assertEqual(sorted(repo['reasons']), sorted(wanted))
        self.assertEqual(data['reasons'], {'name': 'the name of the folder in small letters'})
        self.assertEqual((repo['reasons']['git.tier'], repo['reasons']['git.forge'], repo['reasons']['work.check']),
                         ('the tier of a Git repository that the registry does not hold', 'origin is a GitHub address',
                          'the check that the stop check finds first in the repository'))

    def test_a_value_of_the_owner_gets_the_reason_of_the_owner(self):   # SRS-PJ-21
        self.run_cli('connect', str(self.tool), '--tier', '2', '--base', 'trunk', '--reason', 'tier=a personal project', '--yes')
        reasons = self.record('tool')['repositories'][0]['reasons']
        self.assertEqual((reasons['git.tier'], reasons['git.base']), ('a personal project', 'the owner gave this value'))
        (self.projects / 'tool.json').unlink()
        self.run_cli('connect', str(self.tool), '--tier', '2', '--reason', 'the owner decided each value by hand', '--yes')
        reasons = self.record('tool')['repositories'][0]['reasons']
        self.assertEqual((reasons['git.tier'], reasons['git.forge']), ('the owner decided each value by hand', 'origin is a GitHub address'))

    def test_set_writes_the_reason_with_the_value_and_refuses_a_change_with_no_reason(self):   # SRS-PJ-21
        self.run_cli('connect', str(self.tool), '--yes')
        before = (self.projects / 'tool.json').read_bytes()
        done = self.run_cli('set', 'tool', 'tier=2', 'slots=3', '--yes', expected=1)   # no terminal: nobody can give the reason
        self.assertIn('no reason for: git.tier, git.slots', done.stderr)
        self.assertEqual((self.projects / 'tool.json').read_bytes(), before)
        self.run_cli('set', 'tool', 'tier=2', 'slots=3', 'parts=git,check', '--reason', 'slots=three workers fit this machine',
                     '--reason', 'the owner lands each goal', '--yes')
        data = self.record('tool')
        repo = data['repositories'][0]
        self.assertEqual((repo['git']['tier'], repo['git']['slots'], data['parts']), (2, 3, ['git', 'check']))
        self.assertEqual((repo['reasons']['git.tier'], repo['reasons']['git.slots'], data['reasons']['parts']),
                         ('the owner lands each goal', 'three workers fit this machine', 'the owner lands each goal'))
        # A value that stays can get a new reason. A setting that leaves the record takes its reason with it.
        done = self.run_cli('set', 'tool', 'tier=2', 'slots=', 'parts=', '--reason', 'tier=a personal project', '--yes')
        self.assertIn('  git.tier: the reason changes\n', done.stdout)
        data = self.record('tool')
        repo = data['repositories'][0]
        self.assertEqual((repo['reasons']['git.tier'], 'git.slots' in repo['reasons'], 'slots' in repo['git'], 'parts' in data['reasons']),
                         ('a personal project', False, False, False))

    def test_examine_prints_the_reason_of_the_record_or_says_that_the_record_gives_none(self):   # SRS-PJ-21, SRS-PJ-11
        self.run_cli('connect', str(self.tool), '--tier', '2', '--reason', 'tier=a personal project', '--yes')
        rows = {(row['level'], row['key']): row for row in json.loads(self.run_cli('examine', str(self.tool), '--json').stdout)['settings']}
        self.assertEqual((rows['repository', 'git.tier']['source'], rows['repository', 'git.tier']['reason']), ('record', 'a personal project'))
        self.assertEqual(rows['project', 'name']['reason'], 'the name of the folder in small letters')
        self.assertNotIn(('repository', 'reasons'), rows)   # the object of the reasons is no setting
        self.assertNotIn(('project', 'reasons'), rows)
        rows = {(row['level'], row['key']): row for row in json.loads(self.run_cli('examine', str(self.tmp / 'own'), '--json').stdout)['settings']}
        self.assertEqual((rows['repository', 'git.tier']['source'], rows['repository', 'git.tier']['reason']), ('record', 'no reason in the record'))

    def test_the_fields_of_the_form_of_a_record_have_a_fixed_reason(self):   # SRS-PJ-21
        self.run_cli('connect', str(self.tool), '--yes')
        rows = json.loads(self.run_cli('examine', str(self.tool), '--json').stdout)['settings']
        held = {(row['level'], row['key']): row['reason'] for row in rows if row['source'] == 'record'}
        form = [('project', 'schema'), ('project', 'top'), ('project', 'repositories'), ('repository', 'name')]
        for place in form:
            self.assertTrue(held[place].startswith('the form of the record: '), (place, held[place]))
        self.assertEqual([place for place, reason in held.items() if reason == 'no reason in the record'], [])
        # A record that a different command made has no reasons: only the form has one.
        rows = json.loads(self.run_cli('examine', str(self.tmp / 'own'), '--json').stdout)['settings']
        held = {(row['level'], row['key']): row['reason'] for row in rows if row['source'] == 'record'}
        self.assertEqual(sorted(place for place, reason in held.items() if reason != 'no reason in the record'), sorted(form))

    def test_the_registry_the_check_file_and_the_compiler_do_not_read_the_reasons(self):   # SRS-PJ-21
        self.run_cli('connect', str(self.tool), '--check', 'bin/check', '--yes')
        with_reasons = self.generated()
        data = self.record('tool')
        self.assertTrue(data.pop('reasons') and data['repositories'][0].pop('reasons'))
        done = subprocess.run([sys.executable, '-I', str(SPEC), 'check', 'tool'], env=self.env, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)   # the compiler accepts the object at the two levels
        (self.projects / 'tool.json').write_text(json.dumps(data))
        self.assertEqual(self.generated(), with_reasons)


if __name__ == '__main__':
    unittest.main()
