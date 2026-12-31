"""The method skills: each is one text with a name, a description that says when to use it, and names of files."""
from pathlib import Path
import json
import os
import re
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / 'skills'
NAMES = (
    'architect arena automate-me benchmark-checklist blast-radius bro correct figure-it-out '
    'formal-verification-skill how intake interrogate ketchup no-comments no-prose perfect-docs '
    'principles raspy recall reflect reframe sharpen show-me-your-work swarm '
    'tdd teach technical-writing typescript-best-practices unslop verification-skill why '
).split()
# Names of deleted parts, and words of the removed system. A skill does not send a reader to them.
DELETED = [r'raspy-implement', r'raspy-forge', r'raspy-project', r'raspy-model', r'ai-jev',
           r'OpenRig', r'herdr', r'\bseat\b', r'docs/tasks/\d', r'this platform', r'loop goal',
           r'\brole `', r'\bRole `', r'Role line', r'multi-phase-plan', r'check-plan']
# The fields that the front matter of a skill can have.
FIELDS = {'name', 'description', 'paths', 'mode', 'icon', 'color', 'reminder'}
# The skills of a different section. Their texts follow the shared rules in their own change.
OTHER = {'raspy', 'intake'}
# Skills of Claude Code that the skills name.
CLIENT = {'simplify', 'run', 'skill-creator'}
MARKDOWN = sorted(SKILLS.rglob('*.md'))
FILES = sorted(path for path in SKILLS.rglob('*') if path.is_file())
OWN = [path for path in MARKDOWN if path.relative_to(SKILLS).parts[0] not in OTHER]
PLAYBOOKS = SKILLS / 'raspy' / 'playbooks'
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
                self.assertRegex(matter, r'(?m)^description: "[^"\n]+"$|^description: "(?:[^"\n]|\\")+"$')
                self.assertLessEqual(set(re.findall(r'(?m)^([a-z-]+):', matter)), FIELDS)
                self.assertNotIn('disable-model-invocation', matter)
                self.assertFalse((SKILLS / name / 'agents').exists())

    def test_each_description_says_when_to_use_the_skill(self):
        # The model sees only the name and the description before it selects a skill.
        for name in NAMES:
            with self.subTest(skill=name):
                line = re.search(r'(?m)^description: (.*)$', front(SKILLS / name / 'SKILL.md')).group(1)
                self.assertRegex(line, r'(?:^"|[.:] )Use (?:for|when|to|before|only when|each time|it|also)\b')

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
            for names in re.findall(r'\bskills? ((?:`[a-z0-9-]+`(?:, | and | or )?)+)', text):
                for name in re.findall(r'`([a-z0-9-]+)`', names):
                    with self.subTest(path=rel, skill=name):
                        self.assertIn(name, beside)
            for link in re.findall(r'\]\(([^)#\s]+)(?:#[^)]*)?\)', text):
                if '://' in link or link.startswith('mailto:'):
                    continue
                with self.subTest(path=rel, link=link):
                    self.assertTrue((path.parent / link).exists())

    def test_each_playbook_and_principle_in_a_skill_exists(self):
        playbooks = {path.stem for path in PLAYBOOKS.glob('*.md')}
        principles = set(re.findall(r'(?m)^## (.+)$', (SKILLS / 'principles' / 'SKILL.md').read_text()))
        for path in MARKDOWN:
            text = path.read_text()
            rel = str(path.relative_to(ROOT))
            for names in re.findall(r'\bplaybooks? ((?:`[a-z0-9-]+`(?:, | and | or )?)+)', text):
                for name in re.findall(r'`([a-z0-9-]+)`', names):
                    with self.subTest(path=rel, playbook=name):
                        self.assertIn(name, playbooks)
            for names in re.findall(r'\bprinciples? ((?:\*\*[^*\n]+\*\*(?:, | and | or )?)+)', text):
                for name in re.findall(r'\*\*([^*\n]+)\*\*', names):
                    with self.subTest(path=rel, principle=name):
                        self.assertIn(name, principles)

    def test_a_skill_that_names_a_playbook_says_where_the_playbooks_are(self):
        for path in OWN:
            text = path.read_text()
            if re.search(r'\bplaybooks? `', text):
                with self.subTest(path=str(path.relative_to(ROOT))):
                    self.assertIn('of the skill `raspy`', text)

    def test_a_part_of_a_different_plugin_has_a_fallback(self):
        # The plugin method works alone: a line that needs the plugin calc or implement says what to do without it.
        for path in OWN:
            for line in path.read_text().splitlines():
                if re.search(r'raspy-calc|skill `(?:calc|implement)`', line):
                    with self.subTest(path=str(path.relative_to(ROOT)), line=line[:60]):
                        self.assertRegex(line, r'[Ww]here the plugin `(?:calc|implement)` is installed')
                        self.assertRegex(line, r'[Ee]lse|[Ww]ith no')

    def test_no_skill_requires_a_client_a_provider_or_a_model(self):
        # raspy gives a development flow. The user selects the client, the provider and the model.
        for path in OWN:
            rel = str(path.relative_to(ROOT))
            for line in path.read_text().splitlines():
                with self.subTest(path=rel, line=line[:60]):
                    if re.search(r'`Agent`|`codex exec`|AskUserQuestion|subagent_type', line):
                        self.assertIn('for example', line)
                    if re.search(r'model famil|second family|different famil', line):
                        self.assertRegex(line, r'where the client has')
                    if 'refuses a model' in line:
                        self.assertIn('If the client refuses a model, omit the model and say so.', line)
                    self.assertNotRegex(line, r'\b(?:Opus|Sonnet|Haiku|Fable|GPT|Gemini|Anthropic|OpenAI)\b')

    def test_the_texts_name_no_product_for_an_outside_source(self):
        # A source is a category (tracker, documents, chat). The session shows which product it has.
        for path in OWN:
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertNotRegex(path.read_text(), r'\b(?:Linear|Notion|Slack|Datadog|Sentry|Databricks|Jira|Grafana)\b')

    def test_the_folder_rule_of_the_session_records_is_the_same(self):
        # Claude Code writes each `/` and each `.` of the workspace path as `-`.
        for path in OWN:
            for line in path.read_text().splitlines():
                if '~/.claude/projects/' in line:
                    with self.subTest(path=str(path.relative_to(ROOT))):
                        self.assertIn('<workspace path with / and . as ->', line)

    def test_the_readme_and_the_manifest_agree_with_the_skills(self):
        readme = (ROOT / 'README.md').read_text()
        count = len(NAMES)
        self.assertIn(f'{count} skills', readme)
        self.assertIn(f'{len(list(PLAYBOOKS.glob("*.md")))} playbooks', readme)
        self.assertIn(f'{count} skills', json.loads((ROOT / '.claude-plugin/plugin.json').read_text())['description'])
        rows = dict(re.findall(r'(?m)^\| `([a-z0-9-]+)` \| (.+) \|$', readme))
        self.assertEqual(sorted(NAMES), sorted(rows))
        for name in NAMES:
            with self.subTest(skill=name):
                line = re.search(r'(?m)^description: "(.*)"$', front(SKILLS / name / 'SKILL.md')).group(1)
                self.assertEqual(re.split(r'(?<=\.) ', line.replace('\\"', '"'))[0], rows[name])

    def test_the_log_helper_writes_a_header_and_one_safe_row(self):
        helper = SKILLS / 'show-me-your-work' / 'scripts' / 'log.sh'
        self.assertTrue(os.access(helper, os.X_OK))
        with tempfile.TemporaryDirectory() as folder:
            log = Path(folder) / 'audit' / 'decisions.tsv'
            done = subprocess.run([str(helper), str(log), 'p1', '=cmd', 'a\tb', 'file:1', 'open'],
                                  capture_output=True, text=True)
            self.assertEqual(0, done.returncode, done.stderr)
            header, row = log.read_text().splitlines()
            self.assertEqual('ts\tphase\tdecision\twhy\tevidence\tresult', header)
            self.assertEqual(header, (helper.parents[1] / 'references/decision-log-template.tsv').read_text().strip())
            self.assertEqual(['p1', "'=cmd", 'a b', 'file:1', 'open'], row.split('\t')[1:])
            self.assertEqual(1, subprocess.run([str(helper)], capture_output=True).returncode)

    def test_the_notice_states_the_two_sources(self):
        notice = (ROOT / 'NOTICE').read_text()
        for line in ('Copyright (c) 2026 Lauren Tan', 'Copyright (c) 2026 Matt Pocock',
                     'Permission is hereby granted, free of charge', 'THE SOFTWARE IS PROVIDED "AS IS"'):
            self.assertIn(line, notice)

    def test_the_skills_use_the_paths_of_a_home(self):
        for path in FILES:
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertNotRegex(path.read_text(), r'/home/[a-z]|/Users/|/opt/[a-z]')

    def test_the_text_stays_in_the_word_limit(self):
        count = sum(len(path.read_text().split()) for path in MARKDOWN)
        self.assertLessEqual(count, LIMIT, f'{count} words, limit {LIMIT}')


if __name__ == '__main__':
    unittest.main()
