"""The method skills: each is one short text with a name, a description and names that lead to files."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / 'skills'
NAMES = (
    'architect arena automate-me benchmark-checklist blast-radius bro correct figure-it-out '
    'formal-verification-skill how intake interrogate ketchup no-comments no-prose perfect-docs '
    'principles raspy recall reflect reframe sharpen show-me-your-work swarm '
    'tdd teach technical-writing typescript-best-practices unslop verification-skill why '
).split()
# Names of deleted parts. A skill does not send a reader to them.
DELETED = [r'raspy-implement', r'raspy-forge', r'raspy-project', r'raspy-model', r'ai-jev',
           r'OpenRig', r'herdr', r'\bseat\b', r'docs/tasks/\d', r'SRS\.md', r'SDD\.md']
# Skills of Claude Code that the skills name.
CLIENT = {'simplify', 'run', 'skill-creator'}
MARKDOWN = sorted(SKILLS.rglob('*.md'))
LIMIT = 48000   # words of all the skills of this plugin


def front(path):
    match = re.match(r'---\n(.*?)\n---\n', path.read_text(), re.S)
    return match.group(1) if match else ''


class MethodSkills(unittest.TestCase):
    def test_the_skill_folders_are_the_list_and_the_model_can_start_each(self):
        self.assertEqual(sorted(NAMES), sorted(path.name for path in SKILLS.iterdir()))
        for name in NAMES:
            with self.subTest(skill=name):
                matter = front(SKILLS / name / 'SKILL.md')
                self.assertRegex(matter, rf'(?m)^name: {re.escape(name)}$')
                self.assertRegex(matter, r'(?m)^description: \S')
                self.assertNotIn('disable-model-invocation', matter)
                self.assertFalse((SKILLS / name / 'agents').exists())

    def test_no_skill_names_a_deleted_part(self):
        for path in MARKDOWN:
            text = path.read_text()
            for term in DELETED:
                with self.subTest(path=str(path.relative_to(ROOT)), term=term):
                    found = re.search(term, text)
                    self.assertIsNone(found, found and text[max(0, found.start() - 40):found.end() + 40])

    def test_each_name_in_a_skill_leads_to_a_file(self):
        # A skill of this repository, or a skill that the client has (CLIENT).
        beside = {path.parent.name for path in ROOT.parent.glob('*/skills/*/SKILL.md')} | CLIENT
        for path in MARKDOWN:
            text = path.read_text()
            rel = str(path.relative_to(ROOT))
            for name in re.findall(r'\bskills? `([a-z0-9-]+)`', text):
                with self.subTest(path=rel, skill=name):
                    self.assertIn(name, beside)
            for link in re.findall(r'\]\(([^)#\s]+)(?:#[^)]*)?\)', text):
                if '://' in link or link.startswith('mailto:'):
                    continue
                with self.subTest(path=rel, link=link):
                    self.assertTrue((path.parent / link).exists())

    def test_the_notice_states_the_two_sources(self):
        notice = (ROOT / 'NOTICE').read_text()
        for line in ('Copyright (c) 2026 Lauren Tan', 'Copyright (c) 2026 Matt Pocock',
                     'Permission is hereby granted, free of charge', 'THE SOFTWARE IS PROVIDED "AS IS"'):
            self.assertIn(line, notice)

    def test_the_skills_use_the_paths_of_a_home(self):
        for path in MARKDOWN:
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertNotRegex(path.read_text(), r'/home/[a-z]|/Users/|/opt/dev-platform/')

    def test_the_text_stays_in_the_word_limit(self):
        count = sum(len(path.read_text().split()) for path in MARKDOWN)
        self.assertLessEqual(count, LIMIT, f'{count} words, limit {LIMIT}')


if __name__ == '__main__':
    unittest.main()
