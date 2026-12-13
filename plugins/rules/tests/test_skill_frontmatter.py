"""The front matter of each skill file is text that each client can read (SRS-SK-11).

Some clients refuse a plain value that holds a colon and a space, where other clients accept it; such a value needs
quote marks. The description is the only text that a client reads when it decides to load a skill, so it is whole.

No command holds this rule: this test is the check. `front_matter` reads a strict subset of YAML with the standard
library only. Where the package `yaml` is installed, the test also compares the result with a strict YAML parser.
"""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
KEY = re.compile(r'([A-Za-z][A-Za-z0-9_-]*):(?: (.*))?$')
# A plain value cannot start with one of these characters, or with a mark of a list or of a key.
NO_START = tuple('[]{}&*!|>\'"%@`,#')


class Refused(ValueError):
    pass


def skill_files():
    """Each skill file of each plugin beside this plugin. The vendor copy of a plugin is not a skill folder."""
    return sorted(ROOT.parent.glob('*/skills/*/SKILL.md'))


def plain(value):
    if value.startswith(NO_START) or value.startswith(('- ', '? ')):
        raise Refused(f'a plain value cannot start with {value[:2]!r}; give it quote marks')
    if ': ' in value or value.endswith(':') or ' #' in value:
        raise Refused('a plain value holds a colon with a space, or a comment mark; give it quote marks')
    return {'true': True, 'false': False}.get(value, value)


def front_matter(text):
    """The keys and values between the two `---` lines of a skill file. Raises Refused for a text outside the subset:
    a key at the first column with a plain value, a value in quote marks, a list in the JSON form, or a block value
    (`>`, `>-`, `|`, `|-`) on the lines below it."""
    lines = text.split('\n')
    if lines[0] != '---':
        raise Refused('the front matter does not open on line 1')
    if '---' not in lines[1:]:
        raise Refused('the front matter is not closed')
    block = lines[1:lines.index('---', 1)]
    data, at = {}, 0
    while at < len(block):
        line = block[at]
        at += 1
        if not line.strip() or line.startswith('#'):
            continue
        if '\t' in line:
            raise Refused('a tab character')
        match = KEY.match(line)
        if not match:
            raise Refused(f'no `key: value` line: {line[:40]!r}')
        key, value = match.group(1), (match.group(2) or '').strip()
        if key in data:
            raise Refused(f'the key {key} two times')
        if value in ('>', '>-', '|', '|-'):
            rows = []
            while at < len(block) and (block[at].startswith(' ') or not block[at].strip()):
                rows.append(block[at].strip())
                at += 1
            data[key] = (' ' if value.startswith('>') else '\n').join(row for row in rows if row or value.startswith('|'))
        elif value.startswith('"'):
            try:
                data[key] = json.loads(value)
            except ValueError:
                raise Refused(f'{key}: the double quote marks are not closed, or hold a bad escape') from None
        elif value.startswith("'"):
            if len(value) < 2 or not value.endswith("'") or "'" in value[1:-1].replace("''", ''):
                raise Refused(f'{key}: the single quote marks are not closed')
            data[key] = value[1:-1].replace("''", "'")
        elif value.startswith('['):
            try:
                data[key] = json.loads(value)
            except ValueError:
                raise Refused(f'{key}: the list is not in the JSON form') from None
        elif not value:
            raise Refused(f'{key}: no value')
        else:
            data[key] = plain(value)
    return data


# Codex does not read the flag `disable-model-invocation`. This file of a skill stops the same start in Codex.
CODEX_POLICY = 'agents/openai.yaml'
CODEX_TEXT = 'policy:\n  allow_implicit_invocation: false\n'


class Reader(unittest.TestCase):
    def read(self, body):
        return front_matter(f'---\n{body}\n---\n# Text\n')

    def test_the_forms_of_the_subset(self):
        data = self.read('name: a-skill\ndescription: >-\n  One line\n  and one more.\nflag: true\n'
                         'title: "A: quoted, with \\"marks\\""\nother: \'it\'\'s\'\npaths: ["**/*.ts", "x"]')
        self.assertEqual(data, {'name': 'a-skill', 'description': 'One line and one more.', 'flag': True,
                                'title': 'A: quoted, with "marks"', 'other': "it's", 'paths': ['**/*.ts', 'x']})

    def test_a_text_that_a_strict_client_refuses_is_refused(self):
        for body in ('description: Use for this: the first case', 'description: "not closed', 'name: a\nname: b',
                     'description:', 'description: [a, b', 'description: *star', 'just text', 'description: it #1 of all'):
            with self.subTest(body=body):
                with self.assertRaises(Refused):
                    self.read(body)
        with self.assertRaises(Refused):
            front_matter('# Title\n---\nname: a\n---\n')
        with self.assertRaises(Refused):
            front_matter('---\nname: a\n')


class SkillFrontMatter(unittest.TestCase):
    def test_this_plugin_or_a_plugin_beside_it_has_a_skill(self):
        self.assertTrue(skill_files())

    def test_each_skill_has_a_front_matter_that_each_client_can_read(self):
        try:
            import yaml
        except ImportError:
            yaml = None
        for path in skill_files():
            rel = path.relative_to(ROOT.parent)
            with self.subTest(skill=str(rel)):
                text = path.read_text()
                try:
                    data = front_matter(text)
                except Refused as fault:
                    self.fail(f'{rel}: {fault}')
                self.assertEqual(data.get('name'), path.parent.name, f'{rel}: the name is the name of the folder')
                description = data.get('description')
                self.assertIsInstance(description, str, rel)
                assert isinstance(description, str)
                self.assertTrue(description.strip(), f'{rel}: the description is empty')
                self.assertFalse(description.rstrip().endswith(('…', '...')), f'{rel}: the description is cut')
                policy = path.parent / CODEX_POLICY
                if data.get('disable-model-invocation') is True:
                    self.assertTrue(policy.is_file(), f'{rel}: a skill with the flag needs {CODEX_POLICY} for Codex')
                    self.assertEqual(policy.read_text(), CODEX_TEXT, f'{rel}: {CODEX_POLICY}')
                else:
                    self.assertFalse(policy.exists(), f'{rel}: a skill with no flag has no {CODEX_POLICY}')
                if yaml is not None:
                    lines = text.split('\n')
                    strict = yaml.safe_load('\n'.join(lines[1:lines.index('---', 1)]))
                    self.assertEqual(strict, data, f'{rel}: a strict YAML parser reads a different front matter')


if __name__ == '__main__':
    unittest.main()
