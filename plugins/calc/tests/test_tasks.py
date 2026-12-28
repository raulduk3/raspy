"""The plan of the ready tasks of a repository as rounds of work (lib/raspy_calc/tasks.py, raspy-calc tasks)."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
STORE = tempfile.mkdtemp(prefix='raspy-calc-tasks-')
os.environ['RASPY_CALC_HOME'] = STORE  # Before the import: this file has its own receipt store.
sys.path.insert(0, str(ROOT / 'lib'))
from raspy_calc import api, receipts, tasks  # noqa: E402

READER = Path(os.environ.get('RASPY_HOME') or ROOT.parents[1]) / 'plugins/implement/skills/implement/scripts/implement-tasks.py'


def tearDownModule():
    shutil.rmtree(STORE, ignore_errors=True)


def task(number, scope, depends=(), ready=True):
    return dict(number=number, title=f'Task {number}', scope=list(scope), depends=list(depends),
                labels=[tasks.READY] if ready else [])


def book(*items):
    return {item['number']: item for item in items}


class Plan(unittest.TestCase):
    def plan(self, found, slots=2, closed=(), **options):
        result = tasks.plan(found, set(closed), slots, tasks.solver(api), **options)
        self.check(found, result, options.get('wide', ()))
        return result

    def check(self, found, result, wide):
        """The plan obeys each rule, with no use of the solver."""
        where = {n: index for index, numbers in enumerate(result['rounds'], 1) for n in numbers}
        self.assertEqual(len(where), result['planned'])
        self.assertEqual(sum(len(numbers) for numbers in result['rounds']), result['planned'])
        for numbers in result['rounds']:
            self.assertLessEqual(len(numbers), result['slots'])
            for a in numbers:
                for b in numbers:
                    if a < b:
                        self.assertFalse(tasks.clash(found[a], found[b], wide), (a, b))
        for n, index in where.items():
            for d in found[n]['depends']:
                if d in where:
                    self.assertLess(where[d], index, (d, n))
        for receipt in result['receipts']:
            self.assertEqual(receipts.check(receipt['receipt'])[0], 'valid')

    def test_tasks_with_no_shared_scope_fill_the_slots(self):
        result = self.plan(book(task(1, ['a']), task(2, ['b']), task(3, ['c'])))
        self.assertEqual([len(r) for r in result['rounds']], [2, 1])
        self.assertEqual(result['bounds'], dict(chain=1, slots=2, scope=1))
        self.assertTrue(result['early_proven'])

    def test_a_chain_of_dependencies_gives_one_round_for_each_task(self):
        result = self.plan(book(task(1, ['a']), task(2, ['b'], [1]), task(3, ['c'], [2])), slots=3)
        self.assertEqual(result['rounds'], [[1], [2], [3]])
        self.assertEqual(result['bounds']['chain'], 3)

    def test_tasks_that_share_a_scope_path_do_not_run_together(self):
        found = book(task(1, ['src/app']), task(2, ['src/app/view.py']), task(3, ['src']), task(4, ['docs']))
        result = self.plan(found, slots=4)
        self.assertEqual(len(result['rounds']), 3)
        self.assertEqual(result['bounds']['scope'], 3)
        self.assertIn(4, result['rounds'][0])  # The search for early starts puts the free task in round 1.

    def test_a_task_with_no_scope_runs_alone(self):
        result = self.plan(book(task(1, []), task(2, ['a']), task(3, ['b'])), slots=3)
        self.assertEqual(len(result['rounds']), 2)
        self.assertIn([1], result['rounds'])
        self.assertEqual(result['bounds']['scope'], 2)
        both = self.plan(book(task(1, []), task(2, []), task(3, ['a']), task(4, ['a/b'])), slots=4)
        self.assertEqual((len(both['rounds']), both['bounds']['scope']), (4, 4))
        self.assertEqual(self.plan(book(task(1, []), task(2, [])), slots=4)['bounds']['scope'], 2)

    def test_a_wide_path_makes_no_clash(self):
        found = book(task(1, ['docs', 'a']), task(2, ['docs', 'b']))
        self.assertEqual(len(self.plan(found)['rounds']), 2)
        self.assertEqual(len(self.plan(found, wide=('docs',))['rounds']), 1)

    def test_a_count_above_each_lower_bound_is_proven_by_an_infeasible_answer(self):
        # 1 and 2 share a path. 3 comes after 1, and 4 comes after 2. Each bound says 2 rounds, and 2 rounds are not possible.
        found = book(task(1, ['x']), task(2, ['x']), task(3, ['c'], [1]), task(4, ['d'], [2]))
        result = self.plan(found)
        self.assertEqual(max(result['bounds'].values()), 2)
        self.assertEqual(len(result['rounds']), 3)
        self.assertTrue(result['count_proven'])
        self.assertEqual([(r['rounds'], r['question'], r['status']) for r in result['receipts']],
                         [(2, 'possible', 'infeasible'), (3, 'possible', 'optimal'), (3, 'early', 'optimal')])
        self.assertIn('each smaller count has no plan', tasks.text(result, found))

    def test_a_draft_and_each_task_that_depends_on_it_wait(self):
        found = book(task(1, ['a']), task(2, ['b'], ready=False), task(3, ['c'], [2]), task(4, ['d'], [3]), task(5, ['e'], [9]))
        result = self.plan(found)
        self.assertEqual(result['rounds'], [[1]])
        self.assertEqual({w['number']: w['reason'] for w in result['waits']},
                         {2: 'it is a draft', 3: 'it depends on #2, which waits', 4: 'it depends on #3, which waits',
                          5: 'it depends on #9, which is not a task of this folder'})
        self.assertEqual(len(self.plan(found, drafts=True)['rounds']), 3)

    def test_a_closed_dependency_does_not_hold_a_task(self):
        self.assertEqual(self.plan(book(task(2, ['b'], [1])), closed=[1])['rounds'], [[2]])

    def test_no_ready_task_gives_an_empty_plan_and_no_receipt(self):
        result = tasks.plan(book(task(1, ['a'], ready=False)), set(), 2, tasks.solver(api))
        self.assertEqual((result['planned'], result['rounds'], result['receipts']), (0, [], []))
        self.assertIn('No task is ready.', tasks.text(result, {}))

    def test_a_circle_of_dependencies_and_a_bad_slot_count_are_refused(self):
        with self.assertRaises(tasks.Refused):
            tasks.plan(book(task(1, ['a'], [2]), task(2, ['b'], [1])), set(), 2, tasks.solver(api))
        with self.assertRaises(tasks.Refused):
            tasks.plan(book(task(1, ['a'])), set(), 0, tasks.solver(api))

    def test_the_count_of_rounds_is_the_same_as_a_full_enumeration_gives(self):
        import itertools
        import random
        random.seed(20261226)
        paths = ['a', 'a/b', 'a/c', 'd', 'd/e', 'f']
        for case in range(60):
            n = random.randint(2, 5)
            slots = random.randint(1, 3)
            found = {}
            for number in range(1, n + 1):
                scope = [] if random.random() < 0.1 else random.sample(paths, random.randint(1, 2))
                depends = [d for d in range(1, number) if random.random() < 0.3]
                found[number] = task(number, scope, depends)
            fewest = None
            for count in range(1, n + 1):
                for rounds in itertools.product(range(1, count + 1), repeat=n):
                    place = dict(zip(sorted(found), rounds))
                    if all(place[d] < place[m] for m in found for d in found[m]['depends']) \
                            and all(sum(1 for r in rounds if r == t) <= slots for t in range(1, count + 1)) \
                            and not any(place[x] == place[y] and tasks.clash(found[x], found[y])
                                        for x in found for y in found if x < y):
                        fewest = count
                        break
                if fewest:
                    break
            with self.subTest(case=case):
                result = self.plan(found, slots=slots)
                self.assertEqual(len(result['rounds']), fewest)
                self.assertTrue(result['count_proven'] or fewest == max(result['bounds'].values()))
                self.assertLessEqual(max(result['bounds'].values()), fewest)

    def test_a_stop_at_the_node_limit_is_not_called_a_proof(self):
        found = book(task(1, ['a']), task(2, ['b']), task(3, ['c']))
        real = tasks.solver(api)

        def limited(program):
            status, values, receipt = real(program)
            return ('limit' if program['task_id'].endswith('-early') else status), values, receipt

        result = tasks.plan(found, set(), 2, limited)
        self.assertFalse(result['early_proven'])
        self.assertIn('An earlier start of some tasks is possible', tasks.text(result, found))


@unittest.skipUnless(READER.is_file(), 'the plugin implement is not beside this plugin')
class Command(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='raspy-calc-repo-'))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.env = dict(os.environ, HOME=str(self.tmp / 'home'), GIT_CONFIG_GLOBAL='/dev/null', GIT_CONFIG_SYSTEM='/dev/null',
                        RASPY_CALC_HOME=str(self.tmp / 'store'), PYTHONDONTWRITEBYTECODE='1')
        repo = self.tmp / 'repo'
        (repo / 'docs/tasks/done').mkdir(parents=True)
        files = {'docs/tasks/done/1-first.md': ('ready', 'a', 'none'), 'docs/tasks/2-second.md': ('ready', 'src/app', '#1'),
                 'docs/tasks/3-third.md': ('ready', 'src/app/x.py', 'none'), 'docs/tasks/4-fourth.md': ('ready', 'docs/guide.md', '#2'),
                 'docs/tasks/5-fifth.md': ('draft', 'lib', 'none')}
        for name, (status, scope, depends) in files.items():
            (repo / name).write_text(f'# Task of {Path(name).stem}\n\nStatus: {status}\nScope: {scope}\nDepends on: {depends}\n\nThe text.\n')
        git = lambda *args: subprocess.run(['git', '-C', str(repo), *args], env=self.env, check=True, capture_output=True)
        git('init', '-q', '-b', 'main')
        git('add', '-A')
        git('-c', 'user.name=test', '-c', 'user.email=test@example.invalid', 'commit', '-q', '-m', 'tasks')
        self.repo = repo

    def run_command(self, *args):
        return subprocess.run([str(ROOT / 'bin/raspy-calc'), *args], env=self.env, capture_output=True, text=True)

    def test_the_command_reads_the_task_files_and_each_citation_has_a_receipt(self):
        done = self.run_command('tasks', str(self.repo))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn('3 tasks in 2 rounds with 2 slots', done.stdout)
        self.assertIn('#5  it is a draft', done.stdout)
        page = self.tmp / 'plan.txt'
        page.write_text(done.stdout)
        gate = self.run_command('gate', str(page))
        self.assertEqual(gate.returncode, 0, gate.stdout + gate.stderr)
        self.assertRegex(gate.stdout, r'citations: [1-9]\d*, receipts: [1-9]\d*, bad: 0')

    def test_the_json_answer_has_the_rounds_and_the_reasons(self):
        done = self.run_command('tasks', str(self.repo), '--json', '--slots', '1')
        answer = json.loads(done.stdout)
        self.assertTrue(answer['ok'])
        self.assertEqual(sorted(n for numbers in answer['rounds'] for n in numbers), [2, 3, 4])
        self.assertEqual(len(answer['rounds']), 3)
        self.assertEqual(answer['waits'], [dict(number=5, reason='it is a draft')])

    def test_a_folder_with_no_task_files_is_a_refusal_with_exit_code_2(self):
        empty = self.tmp / 'empty'
        empty.mkdir()
        done = self.run_command('tasks', str(empty))
        self.assertEqual(done.returncode, 2)
        self.assertIn('Withhold the affected numerical conclusion.', done.stderr)


if __name__ == '__main__':
    unittest.main()
