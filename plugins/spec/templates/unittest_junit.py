#!/usr/bin/env python3
"""Run the unittest tests of a folder and write a JUnit report that names the file of each test.

    python3 unittest_junit.py TEST_FOLDER REPORT.xml

Copy this file into a repository and name it in the field `test` of its config file. It exits 1 when a test fails.
"""
import os
import sys
import unittest
import xml.etree.ElementTree as ET


def cases(suite):
    for test in suite:
        yield from cases(test) if isinstance(test, unittest.TestSuite) else (test,)


def main(folder, report):
    suite = unittest.defaultTestLoader.discover(folder)
    # The run removes the tests from the suite, so the names come first.
    found = []
    for test in cases(suite):
        module = sys.modules.get(type(test).__module__)
        file = getattr(module, '__file__', None)
        name = test.id()
        if type(test).__module__ == 'unittest.loader':   # a module that does not load: the name of the test is its module
            file = os.path.join(folder, *name.rsplit('.', 1)[-1].split('.')) + '.py'
        found.append((name, os.path.relpath(file) if file else ''))
    result = unittest.TextTestRunner(stream=sys.stderr).run(suite)
    failed = [getattr(test, 'test_case', test).id() for test, _ in result.failures + result.errors]
    failed += [test.id() for test in result.unexpectedSuccesses]
    skipped = {test.id() for test, _ in result.skipped}
    root = ET.Element('testsuite', name='unittest')
    for name, file in found:
        # An error of setUpClass or setUpModule has the name of the class or of the module in brackets.
        bad = any(name == f or f.endswith(')') and name.startswith(f[f.index('(') + 1:-1] + '.') for f in failed)
        case = ET.SubElement(root, 'testcase', name=name, file=file)
        if bad:
            ET.SubElement(case, 'failure')
        elif name in skipped:
            ET.SubElement(case, 'skipped')
    ET.ElementTree(root).write(report, encoding='utf-8', xml_declaration=True)
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2]))
