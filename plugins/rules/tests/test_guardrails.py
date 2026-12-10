"""The formatter hook. The tests of ai-guardrails install a release of the private platform; they stay with it."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Formatter(unittest.TestCase):
    """The PostToolUse hook formats with the repository's own prettier and never fails the tool."""
    def run_hook(self, file_path):
        return subprocess.run(['bash', str(ROOT / 'hooks/post-tool-use-format.sh')],
                              input=json.dumps({'tool_input': {'file_path': str(file_path)}}),
                              capture_output=True, text=True)

    def repo(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        subprocess.run(['git', 'init', '-q', str(tmp)], check=True)
        return tmp

    def test_formats_with_the_repositorys_prettier(self):
        repo = self.repo()
        bin_dir = repo / 'node_modules/.bin'
        bin_dir.mkdir(parents=True)
        fake = bin_dir / 'prettier'
        fake.write_text('#!/bin/sh\nfor a; do f=$a; done\nprintf "formatted\\n" > "$f"\n')
        fake.chmod(0o755)
        doc = repo / 'a.md'
        doc.write_text('x\n')
        self.assertEqual(self.run_hook(doc).returncode, 0)
        self.assertEqual(doc.read_text(), 'formatted\n')

    def test_without_prettier_or_for_other_files_nothing_happens(self):
        repo = self.repo()
        doc, code = repo / 'a.md', repo / 'a.py'
        doc.write_text('x\n')
        code.write_text('x\n')
        self.assertEqual(self.run_hook(doc).returncode, 0)
        self.assertEqual(self.run_hook(code).returncode, 0)
        self.assertEqual(self.run_hook(repo / 'missing.md').returncode, 0)
        self.assertEqual(doc.read_text(), 'x\n')


if __name__ == '__main__':
    unittest.main()
