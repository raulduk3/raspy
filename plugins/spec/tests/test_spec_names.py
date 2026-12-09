# <!-- spec-names: keep-file -->
"""The names of the two specification documents, old and new (lib/raspy_spec/specnames.py)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'lib'))
from raspy_spec import specnames as n  # noqa: E402


class VocabularyTest(unittest.TestCase):
    def test_a_tree_with_an_srs_is_new_in_each_layout(self):
        self.assertEqual(n.vocabulary(['docs/spec/SRS.md', 'docs/spec/SDD.md']), n.NEW)
        self.assertEqual(n.vocabulary(['docs/spec/accounts/srs.md', 'docs/spec/accounts/sdd.md']), n.NEW)
        self.assertEqual(n.vocabulary(['docs/agent-server/spec/SRS/1.1.md']), n.NEW)

    def test_each_other_tree_is_old(self):
        self.assertEqual(n.vocabulary(['docs/spec/SDD.md', 'docs/spec/TDD.md']), n.OLD)
        self.assertEqual(n.vocabulary(['docs/spec/SDD.md']), n.OLD)
        self.assertEqual(n.vocabulary(['docs/spec/accounts/sdd.md', 'docs/spec/accounts/tdd.md']), n.OLD)
        self.assertEqual(n.vocabulary(['docs/agent-server/spec/SDD/1.1.md', 'docs/agent-server/spec/TDD/1.1.md']), n.OLD)
        self.assertEqual(n.vocabulary([]), n.OLD)

    def test_an_srs_in_a_template_or_vendored_folder_is_no_mark(self):
        for path in ('templates/docs/spec/SRS.md', 'vendor/x/docs/spec/SRS.md', 'web/node_modules/a/SRS.md'):
            self.assertEqual(n.vocabulary(['docs/spec/SDD.md', 'docs/spec/TDD.md', path]), n.OLD, path)

    def test_a_name_that_only_holds_srs_is_no_mark(self):
        self.assertEqual(n.vocabulary(['docs/NOTSRS.md', 'src/srs.mdx', 'docs/SRS-notes.md']), n.OLD)


class KindTest(unittest.TestCase):
    def test_the_shape_rule_without_a_vocabulary(self):
        for req in ('SDD-SC-01', 'SDD-P10.579', 'SDD-D75', 'SDD-PRE.security', 'SRS-SC-01', 'SRS-P10.579'):
            self.assertEqual(n.kind(req), n.REQ, req)
        for design in ('TDD-4.1', 'TDD-12.374-b', 'SDD-4.1', 'SDD-12.374-b', 'TDD-x.y.z', 'SDD-x.y.z'):
            self.assertEqual(n.kind(design), n.DESIGN, design)

    def test_the_vocabulary_wins_over_the_shape(self):
        # voice-agent-server names requirement section 2.1 `SDD-2.1` in its old tree.
        self.assertEqual(n.kind('SDD-2.1', n.OLD), n.REQ)
        self.assertEqual(n.kind('SDD-2.1', n.NEW), n.DESIGN)
        self.assertEqual(n.kind('TDD-FRONT', n.OLD), n.DESIGN)
        self.assertIsNone(n.kind('TDD-4.1', n.NEW))
        self.assertIsNone(n.kind('SRS-SC-01', n.OLD))

    def test_no_prefix_is_no_kind(self):
        for other in ('SC-01', 'SYS-PL-01', 'CO-FN-1', 'SDD', 'xSDD-SC-01'):
            self.assertIsNone(n.kind(other), other)


class RewriteTest(unittest.TestCase):
    def test_to_new(self):
        self.assertEqual(n.to_new('SDD-SC-01'), 'SRS-SC-01')
        self.assertEqual(n.to_new('TDD-4.1'), 'SDD-4.1')
        self.assertEqual(n.to_new('SDD-4.1'), 'SDD-4.1')
        self.assertEqual(n.to_new('SRS-SC-01'), 'SRS-SC-01')
        self.assertEqual(n.to_new('SDD-2.1', n.OLD), 'SRS-2.1')
        self.assertEqual(n.to_new('SYS-PL-01'), 'SYS-PL-01')

    def test_one_pass_rewrites_each_id_once(self):
        old = ('<!-- id: TDD-4.1 | implements: SDD-SC-01, SDD-SC-29 | code: a.py -->\n'
               '<!-- id: SDD-SC-01 | tdd: TDD-4.1 -->\n'
               'spec-lock: SDD-2.1 sha256:ab; spec-lock: TDD-FRONT sha256:cd; skills/tdd stays; TDD alone stays\n')
        self.assertEqual(n.rewrite_ids(old),
                         '<!-- id: SDD-4.1 | implements: SRS-SC-01, SRS-SC-29 | code: a.py -->\n'
                         '<!-- id: SRS-SC-01 | tdd: SDD-4.1 -->\n'
                         'spec-lock: SRS-2.1 sha256:ab; spec-lock: SDD-FRONT sha256:cd; skills/tdd stays; TDD alone stays\n')

    def test_a_placeholder_in_angle_brackets_is_part_of_the_id(self):
        self.assertEqual(n.rewrite_ids('a `#### TDD-<section>.<n> Title` heading and `SDD-<XX>-<nn>`'),
                         'a `#### SDD-<section>.<n> Title` heading and `SRS-<XX>-<nn>`')
        self.assertEqual(n.kind('TDD-<section>.<n>'), n.DESIGN)
        self.assertEqual(n.rewrite_ids('a <b>SDD-</b> tag'), 'a <b>SDD-</b> tag')

    def test_an_id_inside_a_longer_word_is_not_an_id(self):
        self.assertEqual(n.rewrite_ids('XSDD-SC-01 my_TDD-4.1 a-TDD-4.1'), 'XSDD-SC-01 my_TDD-4.1 a-TDD-4.1')

    def test_bare(self):
        self.assertEqual(n.bare('SDD-SC-01'), 'SC-01')
        self.assertEqual(n.bare('SRS-SC-01'), 'SC-01')
        self.assertEqual(n.bare('SDD-4.1'), 'SDD-4.1')
        self.assertEqual(n.bare('SDD-2.1', n.OLD), '2.1')


class FieldsTest(unittest.TestCase):
    def test_the_record_schema_gives_the_meaning_of_the_fields(self):
        self.assertEqual(n.RECORD_FIELDS[n.SCHEMA_V1], {n.REQ: 'sdd', n.DESIGN: 'tdd'})
        self.assertEqual(n.RECORD_FIELDS[n.SCHEMA_V2], {n.REQ: 'srs', n.DESIGN: 'sdd'})

    def test_the_link_fields(self):
        self.assertEqual((n.DESIGN_LINK[n.OLD], n.DESIGN_LINK[n.NEW]), ('tdd', 'sdd'))
        self.assertEqual((n.TOP_LINK[n.OLD], n.TOP_LINK[n.NEW]), ('sdd', 'srs'))


if __name__ == '__main__':
    unittest.main()
