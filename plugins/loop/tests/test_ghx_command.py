"""ghx is a command of the plugin: bin/ghx runs skills/loop/scripts/ghx, also through a link."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class GhxCommand(unittest.TestCase):
    def test_the_command_runs_the_script_of_the_skill_through_a_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            link = Path(tmp) / 'ghx'
            link.symlink_to(ROOT / 'bin/ghx')
            conf = Path(tmp) / 'repos.conf'
            conf.write_text('acme/local /srv/local local main\n')
            env = dict(os.environ, HOME=tmp, RASPY_REPOS=str(conf), RASPY_BRIEF=str(Path(tmp) / 'none'))
            owner_act = subprocess.run([str(link), 'acme/local', 'pr', 'merge', '1'], env=env, capture_output=True, text=True)
            self.assertEqual(owner_act.returncode, 3)
            self.assertIn("ghx: requested operation is an owner's act; refused", owner_act.stderr)
            override = subprocess.run([str(link), 'acme/local', 'issue', 'list', '--repo', 'x/y'], env=env,
                                      capture_output=True, text=True)
            self.assertIn('ghx: repository/host override refused', override.stderr)
            self.assertTrue(os.access(ROOT / 'bin/ghx', os.X_OK))

    def test_the_registry_of_the_older_settings_folder_or_of_the_older_variable_is_read(self):
        with tempfile.TemporaryDirectory() as tmp:
            older = Path(tmp) / '.config/dev-platform'
            older.mkdir(parents=True)
            (older / 'repos.conf').write_text('acme/local /srv/local local main\n')
            names = ('RASPY_REPOS', 'DEV_PLATFORM_REPOS', 'RASPY_BRIEF', 'DEV_PLATFORM_BRIEF')
            env = dict({k: v for k, v in os.environ.items() if k not in names}, HOME=tmp)

            def answer():
                return subprocess.run([str(ROOT / 'bin/ghx'), 'acme/local', 'issue', 'list'], env=env, capture_output=True, text=True).stderr

            self.assertIn('acme/local is a local repository', answer())
            (Path(tmp) / '.config/raspy').mkdir()
            self.assertIn('acme/local is not mapped', answer())
            env['DEV_PLATFORM_REPOS'] = str(older / 'repos.conf')
            self.assertIn('acme/local is a local repository', answer())

    def test_the_bot_token_item_with_the_older_name_is_read_when_the_new_one_is_absent(self):

        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            conf = tmp / 'repos.conf'
            conf.write_text(f'acme/tool {tmp} bot main tier=1\n')
            stubs = tmp / 'bin'
            stubs.mkdir()
            # Stand-ins: `op read -n ITEM` knows the items that OP_ITEMS names; `gh` prints the token that it got.
            (stubs / 'op').write_text('#!/usr/bin/env bash\ncase "$OP_ITEMS" in *"|$3|"*) printf "token of %s" "$3"; exit 0 ;; esac\nexit 1\n')
            (stubs / 'gh').write_text('#!/usr/bin/env bash\nprintf "%s\\n" "$GH_TOKEN"\n')
            for stub in stubs.iterdir():
                stub.chmod(0o755)
            env = {k: v for k, v in os.environ.items() if not k.endswith('_BOT_TOKEN_REF')}
            env.update(HOME=str(tmp), PATH=f'{stubs}{os.pathsep}{env["PATH"]}', RASPY_REPOS=str(conf), RASPY_BRIEF=str(tmp / 'none'))
            new, older = 'op://Private/raspy bot GitHub token/credential', 'op://Private/dev-platform bot GitHub token/credential'

            def token(items, **more):
                return subprocess.run([str(ROOT / 'bin/ghx'), 'acme/tool', 'issue', 'list'], env=dict(env, OP_ITEMS=items, **more),
                                      capture_output=True, text=True)

            self.assertEqual(token(f'|{new}|{older}|').stdout.strip(), f'token of {new}')
            self.assertEqual(token(f'|{older}|').stdout.strip(), f'token of {older}')
            none = token('|')
            self.assertEqual(none.returncode, 4)
            self.assertIn(f"no bot token at '{new}'", none.stderr)
            # A variable names the item: the older name of the variable is read when the new one is not set.
            self.assertEqual(token('|op://x/y/z|', DEV_PLATFORM_BOT_TOKEN_REF='op://x/y/z').stdout.strip(), 'token of op://x/y/z')
            self.assertEqual(token('|op://x/y/z|op://new|', DEV_PLATFORM_BOT_TOKEN_REF='op://x/y/z', RASPY_BOT_TOKEN_REF='op://new').stdout.strip(),
                             'token of op://new')


if __name__ == '__main__':
    unittest.main()
