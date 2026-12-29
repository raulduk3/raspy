"""The adoption skill is a text, so this test reads the text (SDD-3.17): its front matter, the order of its steps,
the commands that it names and its instruction file template.

The skill adds no command. Each command that its text names is a command of a plugin, and each verb is a verb that
the command accepts.
"""
from pathlib import Path
import re
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
PLUGINS = ROOT.parent
SKILL = ROOT / 'skills/adopt-repo'
TEXT = (SKILL / 'SKILL.md').read_text()
TEMPLATE = (SKILL / 'AGENTS.template.md').read_text()
STEPS = ('Examine', 'Stop on a live session', 'Page', 'Record', 'Specification', 'Instruction file', 'Page')
# A name of this form is a command of the platform. A different first word of a code span is no command of a plugin.
PLATFORM_NAME = re.compile(r'(raspy|ai)-[a-z-]+$|new-repo$')


def front_matter():
    lines = TEXT.split('\n')
    return '\n'.join(lines[1:lines.index('---', 1)])


def step(title):
    """The text of the first step with this title, to the next heading."""
    found = re.search(rf'^### \d+\. {re.escape(title)}\n(.*?)(?=^##+ |\Z)', TEXT, re.M | re.S)
    assert found, title
    return found.group(1)


def commands(text):
    """Each (command, verb) pair of the code spans of a text. A span can go over two lines. The verb is None where
    the second word is an option or a placeholder."""
    pairs = set()
    for span in re.findall(r'`([^`]+)`', text):
        words = span.split()
        if PLATFORM_NAME.match(words[0]):
            verb = words[1] if len(words) > 1 and re.match(r'[a-z][a-z-]*$', words[1]) else None
            pairs.add((words[0], verb))
    return pairs


class Skill(unittest.TestCase):
    def test_the_front_matter_stops_a_start_by_the_model_in_each_client(self):
        self.assertEqual(TEXT.split('\n')[0], '---')
        matter = front_matter()
        self.assertIn('name: adopt-repo\n', matter)
        self.assertIn('description: >-\n', matter)
        self.assertTrue(matter.rstrip().endswith('disable-model-invocation: true'))
        self.assertEqual((SKILL / 'agents/openai.yaml').read_text(), 'policy:\n  allow_implicit_invocation: false\n')

    def test_the_steps_are_in_the_order_of_the_design(self):
        titles = re.findall(r'^### (\d+)\. (.+)$', TEXT, re.M)
        self.assertEqual([title for _, title in titles], list(STEPS))
        self.assertEqual([int(number) for number, _ in titles], list(range(1, len(STEPS) + 1)))

    def test_the_examination_is_the_first_command_and_the_one_source_of_the_settings(self):
        named = [span.split()[:2] for span in re.findall(r'`([^`]+)`', TEXT.split('## Procedure')[1])
                 if PLATFORM_NAME.match(span.split()[0])]
        self.assertEqual(named[0], ['raspy-project', 'examine'])
        self.assertIn('Its output is the list of the settings; this text holds none.', TEXT)
        # No table of settings, and no key of the record with its group.
        self.assertFalse([line for line in TEXT.split('\n') if line.startswith('|')])
        self.assertFalse(re.findall(r'\b(?:git|work|parts)\.[a-z]+', TEXT))

    def test_a_live_session_stops_the_adoption_before_each_write(self):
        stop = step('Stop on a live session')
        self.assertIn('Change no tracked file and no record.', stop)
        self.assertIn('The owner can still write the record with `raspy-project connect` in a\nterminal.', stop)
        before = TEXT.split('### 4. Record')[0]   # the text of the steps that write nothing
        for command in ('--yes', 'raspy-project set', 'raspy-project sync --write', 'raspy-spec start', 'raspy-spec add'):
            self.assertNotIn(command, before, command)

    def test_each_write_step_waits_for_the_owner(self):
        self.assertIn('owner accepts the table', step('Record'))
        self.assertIn('The owner accepts, changes or removes each item of the section. Only then write the section',
                      step('Specification'))
        self.assertIn('After the owner accepts the file, write it', step('Instruction file'))

    def test_the_record_step_gives_reasons_and_then_runs_the_sync(self):
        record = step('Record')
        self.assertIn('--reason KEY=TEXT', record)
        self.assertLess(record.index('raspy-project connect'), record.index('raspy-project sync --write'))
        self.assertIn('raspy-project connect PATH --ghost', record)

    def test_the_text_says_where_the_tracked_files_change(self):
        self.assertIn('The record step changes no tracked file of the repository.', TEXT)
        for title in ('Specification', 'Instruction file'):
            self.assertIn('This step changes tracked files', step(title), title)
        self.assertIn('its tier is 4 or where the\n  owner says so', TEXT)
        self.assertIn('Leave this step out for a repository that is not ours.', step('Instruction file'))

    def test_the_text_says_what_is_no_requirement(self):
        spec = step('Specification')
        for line in ('A behavior that only a document states is a question for the owner, not a requirement.',
                     'Write no requirement\n  before the answer.', 'A plan or a wish in a document is a source for `intake`'):
            self.assertIn(line, spec)
        self.assertLess(spec.index('raspy-spec start'), spec.index('raspy-spec add --level system'))
        self.assertLess(spec.index('Propose one section at a time'), spec.index('--new TITLE'))

    def test_the_text_holds_the_rules_that_the_proof_on_one_repository_showed(self):
        # A move of a record uses no other option of the command: the other values need `raspy-project set`.
        record = step('Record')
        self.assertLess(record.index('--same move'), record.index('After a move, change the name and each other value with `raspy-project set`'))
        # A default with a large effect is a question, and a check candidate is run before it is proposed.
        self.assertIn('A default of the examination is a proposal, not a fact.', step('Page'))
        self.assertIn('Run each candidate for the check command one time, when it calls no service.', step('Examine'))
        # Work that the base does not hold: the owner says which code the specification describes.
        spec = step('Specification')
        self.assertIn('ask the owner which code the specification describes', spec)
        self.assertLess(spec.index('**Which code.**'), spec.index('raspy-spec start'))
        self.assertIn('A rule that a test disproves is no requirement', spec)
        # `raspy-spec start` leaves example values in the document control.
        self.assertLess(spec.index('--new TITLE'), spec.index('raspy-spec text --level requirement --text FILE'))

    def test_each_command_of_the_text_is_a_command_of_a_plugin(self):
        pairs = commands(TEXT) | commands(TEMPLATE)
        self.assertLessEqual({'raspy-project', 'raspy-spec', 'ai-session', 'raspy-forge', 'raspy-implement'}, {name for name, _ in pairs})
        loop_verbs = (ROOT / 'skills/implement/scripts/implement.sh').read_text()
        for name, verb in sorted(pairs, key=str):
            with self.subTest(command=name, verb=verb):
                files = list(PLUGINS.glob(f'*/bin/{name}'))
                self.assertEqual(len(files), 1, f'{name} is no command of a plugin')
                if verb is None:
                    continue
                if name == 'raspy-implement':   # a shell command with no help text: its verbs are the labels of one case, or a test of the first argument
                    self.assertRegex(loop_verbs, rf'(?m)^  (?:[a-z|]+\|)?{verb}(?:\|[a-z|]+)?\)|^if \[ "\$\{{1:-\}}" = {verb} \]; then', verb)
                    continue
                done = subprocess.run([str(files[0]), verb, '--help'], capture_output=True, text=True,
                                      env={'PATH': f'{Path(sys.executable).parent}:/usr/bin:/bin', 'HOME': '/nonexistent'})
                self.assertEqual(done.returncode, 0, done.stderr[-300:])

    def test_the_skill_names_a_skill_of_a_plugin_for_each_hand_over(self):
        for name in ('intake', 'new-repo'):
            self.assertIn(f'`{name}`', TEXT)
            self.assertTrue(list(PLUGINS.glob(f'*/skills/{name}/SKILL.md')), name)


class Template(unittest.TestCase):
    def test_the_template_has_the_three_parts_and_names_the_brief(self):
        self.assertEqual(re.findall(r'^## (.+)$', TEMPLATE, re.M), ['Commands', 'Boundaries', 'Facts'])
        self.assertIn('`raspy-project brief`', TEMPLATE)
        for row in ('Install', 'Run', 'Tests', 'Full check'):
            self.assertRegex(TEMPLATE, rf'(?m)^\| {row} \| `@[A-Z]+@` \|$')

    def test_the_template_holds_no_setting_of_a_record(self):
        for word in ('tier', 'base branch', 'forge', 'tracker', 'slots', 'layout'):
            self.assertNotIn(word, TEMPLATE.lower(), word)

    def test_the_skill_names_the_template_and_the_import_line(self):
        instruction = step('Instruction file')
        self.assertIn('`AGENTS.template.md`', instruction)
        self.assertIn('`CLAUDE.md` holds only the line `@AGENTS.md`', instruction)


if __name__ == '__main__':
    unittest.main()
