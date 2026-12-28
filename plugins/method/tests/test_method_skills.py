"""The method skills are the skills of raspy: written for this platform, with names that lead to files."""
import os
from pathlib import Path
import re
import subprocess
import sys
import unittest

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
HOME = Path(os.environ.get('RASPY_HOME') or ROOT.parents[1])
SKILLS = ROOT / 'skills'
NAMES = ('architect arena automate-me benchmark-checklist blast-radius bro correct figure-it-out formal-verification-skill '
         'how in-your-own-words interrogate ketchup method-help models no-comments no-prose perfect-docs principles raspy recall '
         'reflect reframe sharpen show-me-your-work statechart swarm tdd teach technical-writing typescript-best-practices unslop '
         'verification-skill why').split()
# The model starts these two when they fit (decision of the owner, 2026-12-13). A person starts each other skill.
NO_FLAG = {'unslop', 'typescript-best-practices'}
PLAYBOOKS = ('authoring-a-skill autonomous-run bug-fix eval feature hillclimb investigation multi-phase-plan opening-a-pr '
             'orchestrate pause-safely perf-issue prototype refactoring runtime-forensics session-pickup trace-forensics '
             'visual-parity').split()
# Skills of other plugins and of the clients that a method skill can name.
OTHER = {'implement', 'intake', 'distill', 'spec-lint', 'grill', 'calc', 'new-repo', 'adopt-repo', 'development-workspace',
         'simplify', 'run', 'skill-creator'}
# Terms of the platform that the two sources were written for, and names that this plugin no longer has.
FOREIGN = [r'cursor', r'bugbot', r'poteto', r'pstack', r'\bAskQuestion\b', r'comment sicko', r'deslop',
           r'graphite', r'\bgt (create|submit|sync|restack|log)\b', r'origin pr\b', r'\bbun\b', r'watch-pr', r'\bvendor/',
           r'principle-[a-z]', r'setup-pstack', r'(create|maintain)-verification-skill', r'On this platform\.\*\*',
           r'playbooks/(shipping|babysit|autopilot-full|autopilot-stack|worktree-cleanup)\b']
PRODUCT = re.compile(r'claude-opus|gpt-5|grok|\b(fable|opus|sonnet|haiku)\b|codex:')
# Words. A person raises a limit here in the same change as the text (SRS SK-52).
LIMITS = {'front door': 2000, 'principles': 4500, 'method page': 900, 'all skills': 50000}
MARKDOWN = sorted(SKILLS.rglob('*.md'))


def words(path):
    return len(path.read_text().split())


def front(path):
    match = re.match(r'---\n(.*?)\n---\n', path.read_text(), re.S)
    return match.group(1) if match else ''


class MethodSkills(unittest.TestCase):
    def test_the_skill_folders_are_the_list_and_each_keeps_its_name_and_its_flag(self):
        self.assertEqual(len(NAMES), 34)
        self.assertEqual(sorted(NAMES), sorted(path.name for path in SKILLS.iterdir()))
        for name in NAMES:
            with self.subTest(skill=name):
                matter = front(SKILLS / name / 'SKILL.md')
                self.assertRegex(matter, rf'(?m)^name: {re.escape(name)}$')
                description = re.search(r'(?m)^description: "(.+)"$', matter)
                self.assertIsNotNone(description, 'the description is one line in double quotes')
                self.assertLessEqual(len(description.group(1).split()), 40)
                policy = SKILLS / name / 'agents/openai.yaml'
                if name in NO_FLAG:
                    self.assertNotIn('disable-model-invocation', matter)
                    self.assertFalse(policy.exists())
                else:
                    self.assertRegex(matter, r'(?m)^disable-model-invocation: true$')
                    self.assertEqual(policy.read_text(), 'policy:\n  allow_implicit_invocation: false\n')

    def test_the_front_door_has_a_route_to_each_skill_of_the_platform(self):
        text = ''.join(path.read_text() for path in (SKILLS / 'raspy').rglob('*.md'))
        for path in sorted(HOME.glob('plugins/*/skills/*/SKILL.md')):
            name = path.parent.name
            if name in ('raspy', 'develop'):  # The front door itself, and the entry that each session reads.
                continue
            with self.subTest(skill=name):
                self.assertRegex(text, rf'`{re.escape(name)}`|skills/{re.escape(name)}/SKILL\.md')

    def test_the_playbooks_are_the_list(self):
        self.assertEqual(sorted(PLAYBOOKS), sorted(path.stem for path in (SKILLS / 'raspy/playbooks').iterdir()))

    def test_no_skill_names_a_tool_of_a_different_platform(self):
        for path in [*MARKDOWN, ROOT / 'docs/method.md']:
            text = path.read_text()
            if path.name == 'method.md':  # The page credits the two sources by name.
                text = text.replace('pstack by Lauren Tan', '')
            for term in FOREIGN:
                with self.subTest(path=str(path.relative_to(ROOT)), term=term):
                    found = re.search(term, text, re.I)
                    self.assertIsNone(found, found and text[max(0, found.start() - 40):found.end() + 40])

    def test_each_name_in_a_skill_leads_to_a_file(self):
        titles = set(re.findall(r'(?m)^## (.+)$', (SKILLS / 'principles/SKILL.md').read_text()))
        self.assertEqual(len(titles), 24)
        beside = {path.parent.name for path in HOME.glob('plugins/*/skills/*/SKILL.md')} | OTHER
        for path in MARKDOWN:
            text = path.read_text()
            rel = str(path.relative_to(ROOT))
            for name in re.findall(r'\bskills? `([a-z0-9-]+)`', text):
                with self.subTest(path=rel, skill=name):
                    self.assertIn(name, beside)
            for name in re.findall(r'\bplaybook `([a-z0-9-]+)`', text):
                with self.subTest(path=rel, playbook=name):
                    self.assertIn(name, PLAYBOOKS)
            for title in re.findall(r'\bprinciples? \*\*([^*]+)\*\*', text):
                with self.subTest(path=rel, principle=title):
                    self.assertIn(title, titles)
            for link in re.findall(r'\]\(([^)#\s]+)(?:#[^)]*)?\)', text):
                if '://' in link or link.startswith('mailto:'):
                    continue
                with self.subTest(path=rel, link=link):
                    self.assertTrue((path.parent / link).exists())

    def test_no_skill_has_the_name_of_a_skill_of_a_different_plugin(self):
        for path in HOME.glob('plugins/*/skills/*/SKILL.md'):
            if path.parents[2] != ROOT:
                self.assertNotIn(path.parent.name, NAMES, str(path))

    def test_no_skill_names_a_model(self):
        for path in MARKDOWN:
            if path.is_relative_to(SKILLS / 'models'):  # It sorts detected families into tiers, so it names examples.
                continue
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertIsNone(PRODUCT.search(path.read_text()))

    def test_every_tier_slug_a_skill_names_resolves(self):
        env = dict(os.environ, RASPY_MODELS=os.devnull)
        slugs = set()
        for path in MARKDOWN:
            slugs |= set(re.findall(r'`((?:judgment|implementation|mechanical)(?:\.\d+)?(?:-[a-z]+)?)`', path.read_text()))
        self.assertIn('judgment.2-max', slugs)
        for slug in sorted(slugs):
            with self.subTest(slug=slug):
                subprocess.run([str(ROOT / 'bin/raspy-model'), 'resolve', slug], check=True,
                               capture_output=True, env=env)

    def test_every_role_a_skill_gives_to_the_resolver_is_a_role_of_the_defaults(self):
        env = dict(os.environ, RASPY_MODELS=os.devnull, RASPY_MODELS_SYSTEM=os.devnull)
        roles = set()
        for path in MARKDOWN:
            roles |= set(re.findall(r"raspy-model resolve '([^'<]+)'", path.read_text()))
        self.assertIn('feature, refactoring', roles)
        for role in sorted(roles):
            if re.fullmatch(r'(judgment|implementation|mechanical|overseer)(\.\d+)?(-[a-z]+)?', role):
                continue  # A tier slug, which a different test resolves.
            with self.subTest(role=role):
                done = subprocess.run([str(ROOT / 'bin/raspy-model'), 'source', role], capture_output=True, text=True, env=env)
                self.assertEqual((done.returncode, done.stdout.strip()), (0, 'default'), 'a name that is no role passes through as a model')

    def test_the_skill_models_writes_the_one_file_every_user_reads(self):
        text = (SKILLS / 'models/SKILL.md').read_text()
        self.assertIn('/etc/raspy/models.md', text)
        self.assertIn('~/.config/raspy/models.md', text)  # the personal override
        defaults = subprocess.run([str(ROOT / 'bin/raspy-model'), 'defaults'], capture_output=True,
                                  text=True, check=True).stdout
        self.assertIn('```\n' + defaults + '```', text)
        # The loop resolves through raspy-model, so it sees the system file and any override.
        script = HOME / 'plugins/implement/skills/implement/scripts/implement.sh'
        if not script.is_file():
            self.skipTest('the plugin implement is not beside this plugin')
        loop = script.read_text()
        self.assertIn('"$RASPY_MODEL" resolve', loop)
        self.assertNotIn('RASPY_MODELS=', loop)

    def test_the_notice_states_the_two_sources(self):
        notice = (ROOT / 'NOTICE').read_text()
        for line in ('Copyright (c) 2026 Lauren Tan', 'Copyright (c) 2026 Matt Pocock',
                     'Permission is hereby granted, free of charge',
                     'THE SOFTWARE IS PROVIDED "AS IS"'):
            self.assertIn(line, notice)
        commits = re.findall(r'\b[0-9a-f]{40}\b', notice)
        self.assertEqual(len(commits), 3)
        table = (ROOT / 'docs/skill-map.tsv').read_text()
        for commit in commits[1:]:
            self.assertIn(commit, table)

    def test_the_skills_and_the_page_use_the_general_terms_and_the_paths_of_a_home(self):
        for path in [*MARKDOWN, ROOT / 'docs/method.md']:
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertNotRegex(path.read_text(), r'/home/[a-z]|/Users/|/opt/dev-platform/')

    def test_the_text_stays_in_the_word_limits(self):
        counts = {'front door': words(SKILLS / 'raspy/SKILL.md'), 'principles': words(SKILLS / 'principles/SKILL.md'),
                  'method page': words(ROOT / 'docs/method.md'), 'all skills': sum(words(path) for path in MARKDOWN)}
        for part, limit in LIMITS.items():
            with self.subTest(part=part):
                self.assertLessEqual(counts[part], limit, f'{part}: {counts[part]} words, limit {limit}')


if __name__ == '__main__':
    unittest.main()
