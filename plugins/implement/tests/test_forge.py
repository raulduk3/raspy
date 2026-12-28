"""raspy-forge: one goal as a forge (docs/forge.md; docs/spec/SRS.md, items SC-08 and SC-22 to SC-27)."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest

PLATFORM = Path(__file__).resolve().parents[1]
CLI = PLATFORM / 'bin/raspy-forge'
RASPY = Path(os.environ.get('RASPY_HOME') or PLATFORM.parents[1])
sys.path[:0] = [str(PLATFORM / 'lib'), str(RASPY / 'plugins' / 'rules' / 'lib'), str(RASPY / 'plugins' / 'spec' / 'lib')]
from raspy_implement import forge  # noqa: E402


class KitFixture(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='forge-test-')
        self.addCleanup(self.tmp.cleanup)
        self.rig = Path(self.tmp.name) / 'rig'
        self.rig.mkdir()
        self.env = {'PATH': __import__('os').environ['PATH'], 'HOME': self.tmp.name, 'RASPY_FORGE_RIG': str(self.rig),
                    'DEV_FORGE_STATE': str(Path(self.tmp.name) / 'state')}   # the older name of the variable; it is read

        self.profile()

    def profile(self, **over):
        self.rig.joinpath('forge.json').write_text(json.dumps({'schema': forge.SCHEMA, 'places': {'light': 2, 'heavy': 1, 'mem_min_mb': 0}, **over}))

    def forge(self, *args, expected=0, input=None):
        done = subprocess.run([sys.executable, str(CLI), *args], env=self.env, capture_output=True, text=True, input=input, timeout=60)
        self.assertEqual(done.returncode, expected, done.stdout + done.stderr)
        return done


class ChannelTests(KitFixture):
    def test_a_post_is_read_one_time_and_kept_as_the_record(self):
        self.forge('post', 'orchestrator', 'w-1', 'READY #1 abc')
        self.forge('post', 'orchestrator', 'w-2', input='READY #2\nsecond line\n')
        out = self.forge('wait', 'orchestrator', '--seconds', '1', '--poll', '0.1').stdout
        self.assertIn('From: w-1', out)
        self.assertIn('second line', out)
        self.assertEqual(len(list((self.rig / 'inbox/orchestrator/read').glob('*.md'))), 2)
        self.assertIn('wait: none', self.forge('wait', 'orchestrator', '--seconds', '0.2', '--poll', '0.1').stdout)

    def test_a_bad_name_and_an_empty_message_are_refused(self):
        self.assertIn('lowercase', self.forge('post', '../x', 'w-1', 'text', expected=2).stderr)
        self.assertIn('empty', self.forge('post', 'orchestrator', 'w-1', input='', expected=2).stderr)

    def test_stale_lists_a_message_that_nobody_read(self):
        self.forge('post', 'orchestrator', 'w-1', 'READY')
        self.assertIn('orchestrator', self.forge('stale', '0').stdout)
        self.assertEqual(self.forge('stale', '5').stdout, '')


class PlaceTests(KitFixture):
    def test_one_heavy_place_runs_one_command_at_a_time(self):
        log = Path(self.tmp.name) / 'order'
        step = f'echo start >> {log}; sleep 0.4; echo end >> {log}'
        threads = [threading.Thread(target=self.forge, args=('run', 'heavy', '--', 'sh', '-c', step)) for _ in range(3)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertEqual(log.read_text().split(), ['start', 'end'] * 3)

    def test_the_exit_code_of_the_command_comes_back(self):
        self.forge('run', 'light', '--', 'sh', '-c', 'exit 7', expected=7)

    def test_an_unknown_field_of_the_profile_is_refused(self):
        self.profile(speed=3)
        self.assertIn('unknown field speed', self.forge('profile', expected=2).stderr)

    def test_a_profile_with_a_different_identifier_is_refused(self):
        for schema in ('dev-platform.forge@1', 'other.forge@1'):
            with self.subTest(schema=schema):
                self.profile(schema=schema)
                self.assertIn('schema must be raspy.forge@1', self.forge('profile', expected=2).stderr)

    def test_a_removed_field_of_the_profile_is_refused_by_its_name(self):
        for over, name in (({'commands': {'build': 'make'}}, 'commands: the field build'), ({'batch': {'max_wait_s': 600}}, 'batch: the field max_wait_s'),
                           ({'review_kinds': ['money']}, 'the field review_kinds')):
            with self.subTest(field=name):
                self.profile(**over)
                done = self.forge('profile', expected=2)
                self.assertEqual(done.stderr, f'raspy-forge: forge.json: {name} is removed and nothing reads it; '
                                              'delete it from the profile\n')
        self.profile()
        shown = json.loads(self.forge('profile').stdout)
        self.assertEqual((set(shown['commands']), set(shown['batch']), 'review_kinds' in shown),
                         ({'install', 'cheap', 'proof', 'affected', 'full'}, {'max_tasks'}, False))


class RigProfileTests(KitFixture):
    """forge.json is the one profile of a rig: it names the project record and states its kind (SRS-PJ-01, SRS-SC-23)."""

    def setUp(self):
        super().setUp()
        home = Path(self.tmp.name)
        self.checkout = home / 'product'
        subprocess.run(['git', 'init', '-q', '-b', 'main', str(self.checkout)], check=True)
        (self.checkout / 'bin').mkdir()
        (self.checkout / 'bin/check').write_text('#!/bin/sh\n')
        (self.checkout / 'bin/check').chmod(0o755)
        self.records = home / '.config/raspy/projects'
        self.records.mkdir(parents=True)
        self.record(check='make all-checks')

    def record(self, **work):
        (self.records / 'product.json').write_text(json.dumps({
            'schema': 'raspy.spec-tree@1', 'name': 'product', 'top': None, 'repositories': [
                {'name': 'server', 'path': str(self.checkout), 'layout': 'none', 'remote': 'acme/product',
                 'git': {'tier': 3, 'mode': 'local', 'slots': 7}, 'work': work}]}))

    def shown(self):
        return json.loads(self.forge('profile').stdout)

    def test_a_profile_takes_the_repository_the_slots_and_the_check_from_the_project_record(self):
        self.profile(project='product')
        shown = self.shown()
        self.assertEqual((shown['repo'], shown['workers']['limit'], shown['commands']['full']), ('acme/product', 7, 'make all-checks'))
        self.profile(project='product', workers={'limit': 2}, commands={'full': 'bin/check'})   # a stated value wins
        shown = self.shown()
        self.assertEqual((shown['workers']['limit'], shown['commands']['full']), (2, 'bin/check'))
        self.profile(project='product', repo='acme/other')
        self.assertIn('state one of the two', self.forge('profile', expected=2).stderr)
        self.profile(project='absent')
        self.assertIn('no project record has the name absent', self.forge('profile', expected=2).stderr)
        self.profile()   # a profile with no project and no repository: the default of the loop
        self.assertEqual(self.shown()['workers']['limit'], 2)

    def test_the_kind_of_a_rig_gives_the_worker_runtime(self):
        self.assertEqual((self.shown()['kind'], self.shown()['workers']['runtime']), ('forge', 'claude'))
        for kind, runtime in (('openrig', 'seat'), ('harness', 'hand'), ('api', 'pi')):
            self.profile(kind=kind)
            self.assertEqual(self.shown()['workers']['runtime'], runtime)
        self.profile(workers={'runtime': 'hand'})   # the older profile with a runtime only
        self.assertEqual(self.shown()['kind'], 'harness')
        self.profile(kind='harness', workers={'runtime': 'seat'})
        self.assertIn('a rig of the kind harness has the worker runtime hand, not seat', self.forge('profile', expected=2).stderr)
        self.profile(kind='swarm')
        self.assertIn('kind is one of forge, openrig, harness, api', self.forge('profile', expected=2).stderr)

    def test_the_rig_file_names_the_agent_folder_of_the_setting(self):
        rig = Path(self.tmp.name) / 'rigs'
        self.env['RASPY_MACHINE_HOME'] = '/srv/machine/current'
        self.forge('init', str(self.checkout), '--rig', str(rig / 'one'), '--write')
        text = (rig / 'one/rig.yaml').read_text()
        self.assertIn('agent_ref: path:/srv/machine/current/integrations/openrig/agents/control', text)
        self.assertIn('agent_ref: path:/srv/machine/current/integrations/openrig/agents/overseer', text)
        self.env['RASPY_RIG_AGENTS'] = '/srv/agents/'
        self.forge('init', str(self.checkout), '--rig', str(rig / 'two'), '--write')
        text = (rig / 'two/rig.yaml').read_text()
        self.assertIn('agent_ref: path:/srv/agents/control', text)
        self.assertIn('agent_ref: path:/srv/agents/overseer', text)
        # The older name of the variable is not read.
        del self.env['RASPY_RIG_AGENTS']
        self.env['DEV_PLATFORM_RIG_AGENTS'] = '/srv/older'
        self.forge('init', str(self.checkout), '--rig', str(rig / 'three'), '--write')
        self.assertNotIn('/srv/older', (rig / 'three/rig.yaml').read_text())

    def test_init_names_the_project_and_repeats_no_value_of_its_record(self):
        done = self.forge('init', str(self.checkout))
        proposed = json.loads(done.stdout)
        self.assertEqual((proposed['kind'], proposed['project'], proposed['repo']), ('forge', 'product', ''))
        self.assertEqual((proposed['workers']['limit'], proposed['commands']['full']), (None, None))
        self.assertIn('the full check is the check command of the project record', done.stderr)
        self.record()   # the record states no check: the check script of the repository is the full check
        proposed = json.loads(self.forge('init', str(self.checkout)).stdout)
        self.assertEqual(proposed['commands']['full'], 'bin/check')
        (self.records / 'product.json').unlink()
        done = self.forge('init', str(self.checkout))
        self.assertEqual(json.loads(done.stdout)['project'], None)
        self.assertIn('no project record holds this checkout', done.stderr)


class DetectTests(unittest.TestCase):
    def detect(self, files):
        with tempfile.TemporaryDirectory() as tmp:
            for name, text in files.items():
                path = Path(tmp) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
                if name.startswith(('bin/', 'scripts/')):
                    path.chmod(0o755)
            return forge.detect(tmp)

    def test_each_project_type_gets_its_commands(self):
        bun, _ = self.detect({'package.json': json.dumps({'scripts': {'check': 'x', 'test': 'y', 'typecheck': 'z'}}), 'bun.lock': ''})
        self.assertEqual((bun['install'], bun['cheap'], bun['proof'], bun['full']),
                         ('bun install --frozen-lockfile', 'bun run typecheck', 'bun run test', 'bun run check'))
        python, _ = self.detect({'pyproject.toml': ''})
        self.assertEqual(python['full'], 'python3 -m pytest -q')
        rust, _ = self.detect({'Cargo.toml': ''})
        self.assertEqual((rust['cheap'], rust['full']), ('cargo check', 'cargo test'))

    def test_a_proposal_holds_no_build_command(self):
        for files in ({'package.json': json.dumps({'scripts': {'build': 'b', 'check': 'c'}})}, {'Cargo.toml': ''}, {'go.mod': ''}):
            with self.subTest(files=list(files)):
                self.assertNotIn('build', self.detect(files)[0])

    def test_a_check_script_is_the_full_check_and_a_static_project_has_none(self):
        commands, _ = self.detect({'pyproject.toml': '', 'bin/check': '#!/bin/sh\n'})
        self.assertEqual(commands['full'], 'bin/check')
        commands, notes = self.detect({'index.html': ''})
        self.assertIsNone(commands['full'])
        self.assertTrue(any('folds nothing' in note for note in notes))


if __name__ == '__main__':
    unittest.main()
