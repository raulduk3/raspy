"""Each name in a skill file of a plugin leads to a thing that exists.

A skill text becomes old with no failure when a plugin, a command or a file gets a new name. No command holds this
rule: this test is the check. It reads each Markdown file below the `skills` folder of each plugin and fails for a
skill name, a command of the platform, a relative link or a retired term that leads to nothing.
"""
from pathlib import Path
import re
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
PLUGINS = ROOT.parent

# Skills that a different product gives: a client or a plugin that is not in this repository.
OUTSIDE = {
    # Skills and commands of a client.
    'loop', 'simplify', 'run', 'code-review', 'security-review', 'skill-creator',
    # Skills of a different author that the skill `intake` names as its source.
    'grilling', 'grill-with-docs', 'to-questionnaire',
}
# A text of the form `/name` with one of these names is a folder of the system, not a skill.
SYSTEM = {'bin', 'dev', 'etc', 'home', 'opt', 'srv', 'tmp', 'usr', 'var'}
# Each term that the platform had and does not have now, with the name that replaces it.
RETIRED = {
    r'<loop skill>': '<implement skill>',
    r'\b(?:plugin|plugins) `(?:loop|method|implement)`': 'the plugin `raspy-skills`',
    r'\bplugins/(?:loop|method|implement)\b': 'plugins/raspy-skills',
    r'\braspy-loop\b': 'the skill `implement`',
    r'\bEngineer\b': 'the engineering role',
}
# The faults that are known and not corrected, each as the file and the name. The list is empty: task #54 corrected
# the texts. A new row must be a fault now, or the test fails.
KNOWN = set()

FENCE = re.compile(r'\s*(`{3,}|~{3,})')
SPAN = re.compile(r'`([^`\n]+)`')
# The word, then one name or a list of names: "the skills `a`, `b` and `c`".
SKILL_AFTER = re.compile(r'\bskills? (`[^`\n]+`(?:(?:, | and | or |, and |, or )`[^`\n]+`)*)', re.I)
SKILL_BEFORE = re.compile(r'`([^`\n]+)` skills?\b', re.I)
SLASH = re.compile(r'`/([a-z0-9][a-z0-9-]*)`')
NAME = re.compile(r'[a-z0-9][a-z0-9-]*$')
COMMAND = re.compile(r'(?:raspy-|ai-)[a-z0-9-]+$|ghx$')
PLUGIN_NAME = re.compile(r'\bplugin `([^`\n]+)`')
LINK = re.compile(r'\]\(\s*<?([^)\s>]+)>?(?:\s+"[^"]*")?\s*\)')


def markdown_files(plugins=PLUGINS):
    """Each Markdown file below the `skills` folder of each plugin."""
    return sorted(path for path in plugins.glob('*/skills/**/*.md') if path.is_file())


def skill_names(plugins=PLUGINS):
    return {path.parent.name for path in plugins.glob('*/skills/*/SKILL.md')}


def command_names(plugins=PLUGINS):
    return {path.name for path in plugins.glob('*/bin/*') if path.is_file()}


def lines(text):
    """The lines of a text with their numbers, without the lines of a fenced code block."""
    fence = None
    for number, line in enumerate(text.split('\n'), 1):
        mark = FENCE.match(line)
        if mark and fence is None:
            fence = mark.group(1)
        elif mark and mark.group(1)[0] == fence[0] and len(mark.group(1)) >= len(fence):
            fence = None
        elif fence is None:
            yield number, line


def faults(path, skills, commands, plugins=frozenset()):
    """The faults of one file, each as the line, the kind and the name. PLUGINS holds the names of the plugin folders:
    a name such as `raspy-skills` after the word "plugin" is no command."""
    found = []
    for number, line in lines(path.read_text()):
        named = [name for group in SKILL_AFTER.findall(line) for name in SPAN.findall(group)]
        named += SKILL_BEFORE.findall(line)
        slash = [name for name in SLASH.findall(line) if name not in SYSTEM]
        for name in [name for name in named if NAME.match(name)] + slash:
            if name not in skills and name not in OUTSIDE:
                found.append((number, 'skill', name))
        text = PLUGIN_NAME.sub(lambda match: '' if match.group(1) in plugins else match.group(0), line)
        for span in SPAN.findall(text):
            word = span.split()[0] if span.split() else ''
            if COMMAND.match(word) and word not in commands:
                found.append((number, 'command', word))
        for target in LINK.findall(line):
            if '://' in target or target.startswith(('#', 'mailto:', '/')):
                continue
            if not (path.parent / target.split('#')[0]).exists():
                found.append((number, 'link', target))
        for term, new in RETIRED.items():
            for match in re.finditer(term, line):
                found.append((number, 'retired', match.group(0)))
    return sorted(set(found))


def all_faults(plugins=PLUGINS):
    """The faults of each skill file, each as the file, the line, the kind and the name."""
    skills, commands = skill_names(plugins), command_names(plugins)
    folders = {path.name for path in plugins.iterdir() if path.is_dir()}
    return [(path.relative_to(plugins).as_posix(), *fault)
            for path in markdown_files(plugins) for fault in faults(path, skills, commands, folders)]


def rows_not_found(known, found):
    """The rows of a known list, each as the file and the name, that are no fault now. Such a row fails the test."""
    return sorted(set(known) - {(fault[0], fault[3]) for fault in found})


def message(fault):
    rel, number, kind, name = fault
    text = {'skill': f'the skill `{name}` is no skill folder of a plugin',
            'command': f'the command `{name}` is in no `bin` folder of a plugin',
            'link': f'the link `{name}` leads to no file',
            'retired': f'the term `{name}` is retired'}[kind]
    if kind == 'retired':
        new = next(new for term, new in RETIRED.items() if re.fullmatch(term, name))
        text += f'; write {new}' if '`' in new else f'; write `{new}`'
    return f'{rel}:{number}: {text}'


class Fixture(unittest.TestCase):
    """A small tree of plugins in a temporary folder, with one skill text."""

    def tree(self, text):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        plugins = Path(folder.name)
        for name in ('one/skills/first/SKILL.md', 'two/skills/second/SKILL.md', 'two/skills/second/notes/page.md',
                     'two/bin/raspy-two', 'two/bin/ai-two', 'two/bin/ghx'):
            (plugins / name).parent.mkdir(parents=True, exist_ok=True)
            (plugins / name).write_text('# Text\n')
        (plugins / 'one/skills/first/SKILL.md').write_text(text)
        return plugins

    def found(self, text):
        return [fault[1:] for fault in all_faults(self.tree(text))]

    def test_a_text_with_names_that_exist_has_no_fault(self):
        self.assertEqual(self.found(
            'Use the skill `second` or `/first`. The `second` skill runs `raspy-two check --all`, `ai-two` and\n'
            '`ghx pr list`. Read [the page](../../../two/skills/second/notes/page.md#part), [a part](#part),\n'
            '[a site](https://example.com/none.md) and a skill `with spaces`. The engineer reads `git-status`.\n'
            'Write to `/tmp`, not to `/etc`. The skills `first`, `second` and `first` exist.\n'), [])

    def test_a_skill_name_that_is_no_skill_folder_fails(self):
        self.assertEqual(self.found('Line one.\nUse the skill `third`.\nThe `fourth` skill and `/fifth` also.\n'),
                         [(2, 'skill', 'third'), (3, 'skill', 'fifth'), (3, 'skill', 'fourth')])
        self.assertEqual(self.found('The skills `first`, `sixth` and `seventh` or the skills `second` or `eighth`.\n'),
                         [(1, 'skill', 'eighth'), (1, 'skill', 'seventh'), (1, 'skill', 'sixth')])

    def test_a_command_that_is_in_no_bin_folder_fails(self):
        self.assertEqual(self.found('Run `raspy-none start`.\n\nRun `ai-none` and `raspy-two`.\n'),
                         [(1, 'command', 'raspy-none'), (3, 'command', 'ai-none')])
        plugins = self.tree('Run `ghx pr view`.\n')
        (plugins / 'two/bin/ghx').unlink()
        self.assertEqual(all_faults(plugins), [('one/skills/first/SKILL.md', 1, 'command', 'ghx')])

    def test_the_name_of_a_plugin_is_no_command(self):
        plugins = self.tree('The plugin `raspy-three` has it, the plugin `raspy-none` has not. Run `raspy-three`.\n')
        (plugins / 'raspy-three').mkdir()
        self.assertEqual([fault[1:] for fault in all_faults(plugins)],
                         [(1, 'command', 'raspy-none'), (1, 'command', 'raspy-three')])

    def test_a_relative_link_to_a_file_that_does_not_exist_fails(self):
        self.assertEqual(self.found('Read [the page](notes/none.md) and [one more](../second/none.md#part).\n'),
                         [(1, 'link', '../second/none.md#part'), (1, 'link', 'notes/none.md')])

    def test_a_retired_term_fails_and_the_message_gives_the_new_name(self):
        found = self.found('Read `<loop skill>/scripts/x`.\n\nThe Engineer of the plugin `loop` runs it.\n')
        self.assertEqual(found, [(1, 'retired', '<loop skill>'), (3, 'retired', 'Engineer'),
                                 (3, 'retired', 'plugin `loop`')])
        self.assertEqual(message(('a/skills/b/SKILL.md', *found[0])),
                         'a/skills/b/SKILL.md:1: the term `<loop skill>` is retired; write `<implement skill>`')

    def test_the_lines_of_a_fenced_code_block_are_not_read(self):
        self.assertEqual(self.found('```sh\nraspy-none\n`ai-none` [x](none.md)\n```\n~~~~\n```\n`/none`\n~~~~\n'
                                    'Run `raspy-none`.\n'), [(9, 'command', 'raspy-none')])

    def test_a_copy_of_a_skill_with_a_fault_fails(self):
        source = PLUGINS / 'calc/skills/calc/SKILL.md'
        plugins = self.tree(source.read_text() + '\nRead [the page](none/page.md). Run `raspy-none`.\n')
        names = {fault[2:] for fault in all_faults(plugins)}
        self.assertLessEqual({('link', 'none/page.md'), ('command', 'raspy-none')}, names)


class SkillNames(unittest.TestCase):
    def test_the_plugins_have_skills_and_commands(self):
        self.assertTrue(markdown_files())
        self.assertIn('develop', skill_names())
        self.assertIn('ai-title', command_names())

    def test_each_name_in_a_skill_file_leads_to_a_thing_that_exists(self):
        new = [message(fault) for fault in all_faults() if (fault[0], fault[3]) not in KNOWN]
        self.assertEqual(new, [], '\n' + '\n'.join(new))

    def test_each_known_fault_is_a_fault_now(self):
        old = rows_not_found(KNOWN, all_faults())
        self.assertEqual(old, [], f'remove these rows from KNOWN: {old}')

    def test_a_known_row_that_is_no_fault_now_is_found(self):
        plugins = Fixture.tree(self, 'Use the skill `third`.\n')
        known = {('one/skills/first/SKILL.md', 'third'), ('one/skills/first/SKILL.md', 'fourth'),
                 ('two/skills/second/SKILL.md', 'third')}
        self.assertEqual(rows_not_found(known, all_faults(plugins)),
                         [('one/skills/first/SKILL.md', 'fourth'), ('two/skills/second/SKILL.md', 'third')])
        self.assertEqual(rows_not_found({('one/skills/first/SKILL.md', 'third')}, all_faults(plugins)), [])


if __name__ == '__main__':
    unittest.main()
