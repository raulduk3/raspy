"""The pstack skills in skills/ of this plugin are what bin/pstack-port builds from the unmodified vendor copy."""
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True  # The port has no file ending; loading it must leave no cache in bin/.
ROOT = Path(__file__).resolve().parents[1]
PORTED = (ROOT / 'ported.txt').read_text().split()
# The ports that the model can start alone: the overlays of unslop and typescript-best-practices remove the flag (the
# owner, 2026-12-13), so that each applies when it fits. setup-pstack has no flag in the vendor copy; its overlay adds
# one, because the owner changes the models only a few times a year.
MODEL_INVOCATION = {'unslop', 'typescript-best-practices'}


class PstackPort(unittest.TestCase):
    def test_skills_match_a_fresh_port(self):
        result = subprocess.run([str(ROOT / 'bin/pstack-port'), '--check'], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_the_vendor_copy_carries_its_license_and_source(self):
        license_text = (ROOT / 'vendor/pstack/LICENSE').read_text()
        self.assertIn('Copyright (c) 2026 Lauren Tan', license_text)
        self.assertRegex((ROOT / 'vendor/pstack/UPSTREAM').read_text(), r'commit: [0-9a-f]{40}')
        # The notice of the plugin holds the full license text of the vendor, for each copy of the built skills.
        self.assertIn(license_text.strip(), (ROOT / 'NOTICE').read_text())

    def test_every_ported_skill_points_at_the_platform_map(self):
        self.assertIn('raspy', PORTED)
        self.assertNotIn('poteto-mode', PORTED)
        self.assertNotIn('make-bot-ui', PORTED)
        self.assertTrue((ROOT / 'docs/pstack-platform.md').is_file())
        for name in PORTED:
            with self.subTest(skill=name):
                self.assertIn('(../../docs/pstack-platform.md)', (ROOT / 'skills' / name / 'SKILL.md').read_text())

    def test_the_setup_overlay_writes_the_one_file_every_user_reads(self):
        text = (ROOT / 'skills/setup-pstack/SKILL.md').read_text()
        self.assertIn('/etc/dev-platform/pstack-models.md', text)
        self.assertIn('~/.config/dev-platform/pstack-models.md', text)  # the personal override
        self.assertNotIn('Write `~/.cursor', text)
        self.assertIn('`overlays/setup-pstack/`', text)
        # The loop resolves through pstack-model, so it sees the system file and any override.
        # The loop is the plugin loop of raspy: RASPY_HOME, else the tree that holds this plugin.
        home = Path(os.environ.get('RASPY_HOME') or ROOT.parents[1])
        script = home / 'plugins/loop/skills/loop/scripts/loop.sh'
        if not script.is_file():
            self.skipTest('the plugin loop is not beside this plugin')
        loop = script.read_text()
        self.assertIn('"$PSTACK_MODEL" resolve', loop)
        self.assertNotIn('DEV_PLATFORM_PSTACK_MODELS=', loop)

    def test_no_ported_skill_names_a_model(self):
        product = re.compile(r'claude-opus|gpt-5|grok|\b(fable|opus|sonnet|haiku)\b|codex:')
        for name in PORTED:
            if name == 'setup-pstack':  # It sorts detected families into tiers, so it names examples.
                continue
            for path in (ROOT / 'skills' / name).rglob('*.md'):
                with self.subTest(path=str(path.relative_to(ROOT))):
                    self.assertIsNone(product.search(path.read_text()))

    def test_every_tier_slug_a_skill_names_resolves(self):
        env = dict(os.environ, DEV_PLATFORM_PSTACK_MODELS=os.devnull)
        slugs = set()
        for name in PORTED:
            for path in (ROOT / 'skills' / name).rglob('*.md'):
                slugs |= set(re.findall(r'`((?:judgment|implementation|mechanical)(?:\.\d+)?(?:-[a-z]+)?)`', path.read_text()))
        self.assertIn('judgment.2-max', slugs)
        for slug in sorted(slugs):
            with self.subTest(slug=slug):
                subprocess.run([str(ROOT / 'bin/pstack-model'), 'resolve', slug], check=True,
                               capture_output=True, env=env)

    def test_a_left_out_path_stays_in_the_vendor_copy_and_no_ported_skill_holds_or_names_it(self):
        loader = SourceFileLoader('pstack_port', str(ROOT / 'bin/pstack-port'))
        port = module_from_spec(spec_from_loader(loader.name, loader))
        loader.exec_module(port)
        self.assertIn('scripts/watch-pr', port.LEFT_OUT['poteto-mode'])
        for skill, paths in port.LEFT_OUT.items():
            ported = ROOT / 'skills' / port.RENAMED.get(skill, skill)
            for rel in paths:
                with self.subTest(path=f'{skill}/{rel}'):
                    self.assertTrue((ROOT / 'vendor/pstack/skills' / skill / rel).exists())
                    self.assertFalse((ported / rel).exists())
                    for path in ported.rglob('*'):
                        if path.suffix in ('.md', '.json', '.ts', '.mjs', '.sh'):
                            self.assertNotIn(Path(rel).name, path.read_text(), path.relative_to(ROOT))

    def test_each_port_keeps_its_name_and_its_invocation_flag(self):
        self.assertEqual(len(PORTED), 46)
        self.assertEqual(sorted(PORTED), sorted(path.name for path in (ROOT / 'skills').iterdir()))
        for name in PORTED:
            with self.subTest(skill=name):
                head = (ROOT / 'skills' / name / 'SKILL.md').read_text().split('\n---\n', 1)[0]
                self.assertIn(f'\nname: {name}\n', head + '\n')
                self.assertEqual('disable-model-invocation: true' in head, name not in MODEL_INVOCATION)
                # Codex reads no such flag: the port writes the Codex setting that stops the same start.
                policy = ROOT / 'skills' / name / 'agents/openai.yaml'
                if name in MODEL_INVOCATION:
                    self.assertFalse(policy.exists())
                else:
                    self.assertEqual(policy.read_text(), 'policy:\n  allow_implicit_invocation: false\n')

    def test_the_overlays_and_the_map_use_the_general_terms_and_the_paths_of_a_home(self):
        stubs = ('shipping', 'babysit', 'autopilot-full', 'autopilot-stack')
        for name in stubs:
            self.assertIn('The owner lands the goal.', (ROOT / 'skills/raspy/playbooks' / f'{name}.md').read_text())
        for path in [*(ROOT / 'skills').rglob('*.md'), ROOT / 'docs/pstack-platform.md']:
            with self.subTest(path=str(path.relative_to(ROOT))):
                # A skill is in a plugin now: a path into the skills folder of a machine release is stale.
                self.assertNotIn('/opt/dev-platform/current/skills', path.read_text())

    def test_a_port_stops_when_a_skill_of_a_different_plugin_has_the_name_of_a_new_port(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp) / 'plugins'
            copy = tree / 'method'
            for rel in ('bin', 'overlays', 'skills', 'vendor/pstack/skills'):
                shutil.copytree(ROOT / rel, copy / rel)
            shutil.copy(ROOT / 'ported.txt', copy / 'ported.txt')
            other = tree / 'other/skills/how'
            other.mkdir(parents=True)
            (other / 'SKILL.md').write_text('---\nname: how\ndescription: A skill of a different plugin.\n---\n')
            marker = copy / 'skills/how/marker'
            marker.write_text('kept')
            result = subprocess.run([sys.executable, str(copy / 'bin/pstack-port')], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('already uses the name how', result.stderr)
            self.assertTrue(marker.is_file(), 'the port wrote no skill')

    def test_the_setup_skill_shows_the_resolver_defaults(self):
        defaults = subprocess.run([str(ROOT / 'bin/pstack-model'), 'defaults'], capture_output=True,
                                  text=True, check=True).stdout
        self.assertIn('```\n' + defaults + '```', (ROOT / 'skills/setup-pstack/SKILL.md').read_text())


if __name__ == '__main__':
    unittest.main()
