import subprocess
import os
import sys
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
os.environ['RASPY_TITLE_FIELDS'] = 'full'   # these tests examine the full form, whatever the setting of the tester
sys.path[:0] = [str(ROOT / 'lib'), str(Path(os.environ.get('RASPY_HOME') or ROOT.parents[1]) / 'plugins/rules/lib')]
from raspy_sessions import naming  # noqa: E402


class NamingTest(unittest.TestCase):
    def test_format_from_a_prompt_takes_the_first_line_that_describes_the_task(self):
        # One limit and one reader of a prompt for each client: the Pi extension passes the prompt with --from-prompt.
        text = 'You are operating in a git worktree.\n<system-reminder>x</system-reminder>\n' + 'Align the photo captions ' * 6
        done = subprocess.run([sys.executable, str(ROOT / 'bin/ai-title'), 'format', '--client', 'pi', '--from-prompt',
                               '--', text], capture_output=True, text=True, timeout=20)
        description = naming.parse(done.stdout.strip())['description']
        self.assertTrue(description.startswith('Align the photo captions'), description)
        self.assertLessEqual(len(description), naming.DESCRIPTION_MAX)

    def test_format_round_trips(self):
        title = naming.format_title('feat(platform): Unify session naming', client='claude-desktop', who='owner',
                                    host='server', project='raspy', date='2026-11-06',
                                    provider='anthropic', model='claude-opus-5-5', kind='interactive')
        self.assertEqual(title, '[server/raspy] feat(platform): Unify session naming · owner · claude-desktop · anthropic/opus-5-5 · interactive · 2026-11-06')
        fields = naming.parse(title)
        self.assertEqual((fields['project'], fields['purpose'], fields['area']), ('raspy', 'feat', 'platform'))
        self.assertEqual(naming.problems(title), [])

    def test_a_title_keeps_what_and_is_idempotent(self):
        first = naming.format_title('Plan  October travel', client='chatgpt', who='owner', host='web', project='none', date='2026-10-01')
        again = naming.format_title(first, client='chatgpt', who='owner', host='web', project='none', date='2026-10-01')
        self.assertEqual(first, again)
        self.assertEqual(naming.parse(first)['what'], 'plan(october): Plan October travel')
        self.assertIsNone(naming.parse(first)['model'])       # no model is known: the title has no model field
        self.assertTrue(first.endswith('· owner · chatgpt · interactive · 2026-10-01'), first)
        self.assertEqual(naming.problems(first), [])

    def test_no_provider_no_model_and_no_client_is_required_or_assumed(self):
        def title(**given):
            return naming.format_title('fix(ui): Align the captions', who='owner', host='h', project='p',
                                       date='2026-10-01', **given)
        self.assertEqual(naming.parse(title(client='a-new-client', model='Some_Model-9'))['model'], 'Some_Model-9')
        self.assertEqual(naming.parse(title(client='a-new-client', provider='acme'))['model'], 'acme')
        self.assertEqual(naming.parse(title(client='a-new-client', provider='acme', model='m1'))['model'], 'acme/m1')
        for made in (title(client='a-new-client'), title(client='x', model='Some_Model-9'), title(client='x', provider='acme')):
            self.assertEqual(naming.problems(made), [], made)
        self.assertEqual(naming.parse(title(client='a-new-client'))['client'], 'a-new-client')
        self.assertFalse(hasattr(naming, 'CLIENTS'))

    def test_account_and_hostile_text(self):
        title = naming.format_title('App · Acme sk-abcdefghijklmnopqrstu ' + 'x' * 200, client='claude-cli',
                                    account='acme', who='loop#12', host='server', project='acme', date=1762387200000,
                                    model='openrouter/moonshotai/kimi-k2.6', kind='loop')
        parsed = naming.parse(title)
        self.assertEqual(parsed['client'], 'claude-cli:acme')
        self.assertEqual(parsed['who'], 'loop#12')
        self.assertEqual((parsed['model'], parsed['type']), ('openrouter/kimi-k2.6', 'loop'))
        self.assertNotIn('sk-abc', title)
        self.assertLessEqual(len(parsed['what']), naming.WHAT_MAX)

    def test_check_rejects_legacy_titles(self):
        self.assertTrue(naming.problems('Polish Acme UI/UX'))
        run = subprocess.run([str(ROOT / 'bin/ai-title'), 'check', 'writing'], capture_output=True, text=True)
        self.assertEqual(run.returncode, 1)

    def test_guess_uses_branch_and_words(self):
        self.assertEqual(naming.infer_purpose('Server prompt fix', 'claude/fix-server-prompt-545b19'), ('fix', 'server'))
        self.assertEqual(naming.infer_purpose('Guardian review'), ('review', 'guardian'))
        self.assertEqual(naming.infer_purpose('anything', 'feat/crm-links'), ('feat', 'crm'))
        self.assertEqual(naming.infer_purpose('Add links for CRM file uploads')[0], 'feat')

    def test_project_from_vanished_worktree(self):
        self.assertEqual(naming.project_of('/nope/raspy/.claude/worktrees/x', home='/home/owner'), 'raspy')
        self.assertEqual(naming.project_of('/home/owner', home='/home/owner'), 'home')


if __name__ == '__main__':
    unittest.main()
