"""ai-guardrails takes the Codex title hook, the Pi title extension and the naming document from the plugin sessions,
by path and by the home rule of the commands (RASPY_HOME, else the tree of this plugin). It imports no code of it."""
import json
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


class TitleParts(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.home = self.tmp / 'home'
        (self.home / '.codex').mkdir(parents=True)
        (self.home / '.pi/agent').mkdir(parents=True)
        self.tree = self.tmp / 'raspy'
        sessions = self.tree / 'plugins/sessions'
        (sessions / 'hooks').mkdir(parents=True)
        (sessions / 'pi').mkdir()
        (sessions / 'hooks/codex-session-title.py').write_text('# hook\n')
        (sessions / 'pi/session-title.mjs').write_text('// extension\n')
        self.release = self.tmp / 'release'   # a release that holds no title file
        self.release.mkdir()

    def test_the_title_files_come_from_the_plugin_sessions(self):
        with mock.patch.dict(os.environ, {'RASPY_HOME': str(self.tree)}):
            self.assertEqual(guardrails.codex_title_hook(self.home, self.release), [])
            self.assertEqual(guardrails.pi_title_extension(self.home, self.release), [])
        link = self.home / '.codex/hooks/codex-session-title.py'
        self.assertEqual(os.readlink(link), str(self.tree / 'plugins/sessions/hooks/codex-session-title.py'))
        hooks = json.loads((self.home / '.codex/hooks.json').read_text())['hooks']
        self.assertEqual(sorted(hooks), sorted(guardrails.TITLE_EVENTS))
        self.assertEqual((self.home / '.pi/agent/extensions/session-title.ts').read_text(), '// extension\n')

    def test_without_the_plugin_sessions_each_part_prints_one_note(self):
        with mock.patch.dict(os.environ, {'RASPY_HOME': str(self.tmp / 'none')}):
            codex = guardrails.codex_title_hook(self.home, self.release)
            pi = guardrails.pi_title_extension(self.home, self.release)
        self.assertEqual(len(codex), 1)
        self.assertIn('no Codex title hook', codex[0])
        self.assertIn('install the plugin sessions', codex[0])
        self.assertEqual(len(pi), 1)
        self.assertIn('no Pi title extension', pi[0])
        self.assertFalse((self.home / '.codex/hooks.json').exists())

    def test_the_naming_rule_names_the_document_of_the_plugin_sessions(self):
        def rule(home):
            code = 'from raspy_rules.guardrails import NAMING_RULE; print(NAMING_RULE)'
            env = dict(os.environ, RASPY_HOME=str(home), PYTHONPATH=str(ROOT / 'lib'))
            return subprocess.run([sys.executable, '-c', code], env=env, capture_output=True, text=True, check=True).stdout
        (self.tree / 'plugins/sessions/docs').mkdir()
        (self.tree / 'plugins/sessions/docs/session-naming.md').write_text('# Session naming\n')
        self.assertIn(f"See {self.tree / 'plugins/sessions/docs/session-naming.md'}.", rule(self.tree))
        self.assertIn('See docs/session-naming.md of the plugin sessions.', rule(self.tmp / 'none'))


if __name__ == '__main__':
    unittest.main()
