"""Plan the ready tasks of a repository as rounds: the tasks of one round can run at the same time.

The data come from the task files only (the reader of the plugin implement): the state, the scope and the tasks that a task
depends on. A round holds at most `slots` tasks. Two tasks with scopes that overlap are not in one round, and a task
runs in a later round than each task that it depends on. The planner gives the plan with the fewest rounds; among
those, the plan in which the tasks start as early as possible. Each answer of the solver has a receipt.
"""
import json
import os
from pathlib import Path
import re
import subprocess
import sys

READY = 'sprint-ready'
POSSIBLE_NODES = 300000  # the node limit of the question "is a plan with this count of rounds possible"
EARLY_NODES = 100000     # the node limit of the search for the earliest starts


class Refused(Exception):
    pass


def reader():
    """The task reader of the plugin implement, which is beside this plugin or under RASPY_HOME."""
    home = Path(os.environ.get('RASPY_HOME') or Path(__file__).resolve().parents[4])
    script = home / 'plugins/implement/skills/implement/scripts/implement-tasks.py'
    if not script.is_file():
        raise Refused('tasks: the plugin implement is not beside this plugin; its task reader is necessary')
    return script


def field(body, name):
    found = re.search(rf'(?m)^{name}: *(.+)$', body or '')
    return found.group(1).strip() if found else ''


def read(checkout, ref='HEAD', script=None):
    """(tasks, closed): each open task with its scope, its dependencies and its labels; the numbers of the closed tasks."""
    script = script or reader()

    def call(what):
        done = subprocess.run([sys.executable, str(script), str(checkout), ref, what], capture_output=True, text=True)
        if done.returncode:
            raise Refused(f'tasks: {(done.stderr or done.stdout).strip() or "the task reader failed"}')
        return json.loads(done.stdout or '[]')

    closed = {row['number'] for row in call('closed')}
    tasks = {}
    for row in call('issues'):
        body = row.get('body') or ''
        tasks[row['number']] = dict(
            number=row['number'], title=row.get('title') or '',
            scope=[p.strip().rstrip('/') for p in field(body, 'Scope').split(',') if p.strip()],
            depends=[int(n) for n in re.findall(r'#(\d+)', field(body, 'Depends on'))],
            labels=[label['name'] for label in row.get('labels') or []])
    return tasks, closed


def overlap(first, second):
    """True when one path is the other path or a folder above it: the scope rule of the goal forge."""
    return first == second or first.startswith(second + '/') or second.startswith(first + '/')


def clash(first, second, wide=()):
    """True when two tasks cannot run at the same time. A task with no scope runs alone."""
    a, b = ([p for p in task['scope'] if p not in wide] for task in (first, second))
    if not first['scope'] or not second['scope']:
        return True
    return any(overlap(p, q) for p in a for q in b)


def select(tasks, closed, drafts=False):
    """(the tasks to plan, the tasks that wait with the reason). A task waits when a task that it depends on is
    not closed and is not in the plan."""
    chosen = {n: t for n, t in tasks.items() if drafts or READY in t['labels']}
    waits = {n: 'it is a draft' for n in tasks if n not in chosen}
    while True:
        out = {}
        for number, task in chosen.items():
            missing = [d for d in task['depends'] if d not in closed and d not in chosen]
            if missing:
                d = missing[0]
                out[number] = f'it depends on #{d}, which ' + ('waits' if d in waits else 'is not a task of this folder')
        if not out:
            return chosen, waits
        for number, reason in out.items():
            del chosen[number]
            waits[number] = reason


def chains(chosen):
    """(depth, height) of each task: the count of tasks in the longest chain that ends at it and that starts at it."""
    below = {n: [d for d in t['depends'] if d in chosen] for n, t in chosen.items()}
    above = {n: [m for m in chosen if n in below[m]] for n in chosen}

    def longest(node, links, memo, path=()):
        if node in path:
            raise Refused('tasks: the tasks ' + ', '.join(f'#{n}' for n in path + (node,)) + ' depend on each other in a circle')
        if node not in memo:
            memo[node] = 1 + max((longest(n, links, memo, path + (node,)) for n in links[node]), default=0)
        return memo[node]

    depth, height = {}, {}
    for number in chosen:
        longest(number, below, depth)
        longest(number, above, height)
    return depth, height


def cliques(chosen, wide=()):
    """Sets of tasks of which no two can run together: for each scope path, the tasks with that path or a folder above it;
    and each task with no scope, with each other task."""
    paths = {p for t in chosen.values() for p in t['scope'] if p not in wide}
    found = set()
    for path in paths:
        members = frozenset(n for n, t in chosen.items()
                            if any(p not in wide and (p == path or path.startswith(p + '/')) for p in t['scope']))
        if len(members) > 1:
            found.add(members)
    return [sorted(m) for m in found if not any(m < other for other in found)]


def model(chosen, slots, rounds, depth, height, wide=(), name='tasks', early=False, nodes=None):
    """The integer program for one count of rounds. x_<task>_<round> is 1 when the task runs in that round.
    With `early` the objective is the sum of the rounds of the tasks, so the tasks start as early as possible.
    Without it the objective is 0: the answer says only whether a plan is possible."""
    window = {n: range(depth[n], rounds - height[n] + 2) for n in chosen}
    if any(len(w) == 0 for w in window.values()):
        return None
    var = lambda n, t: f'x_{n}_{t}'
    variables = [dict(id=var(n, t), domain='binary', lb=0, ub=1) for n in sorted(chosen) for t in window[n]]
    rows = []
    for n in sorted(chosen):
        rows.append(dict(id=f'once_{n}', coeff={var(n, t): 1 for t in window[n]}, sense='=', rhs=1, unit='1'))
        for d in sorted(d for d in chosen[n]['depends'] if d in chosen):
            coeff = {var(n, t): t for t in window[n]}
            coeff.update({var(d, t): -t for t in window[d]})
            rows.append(dict(id=f'after_{n}_{d}', coeff=coeff, sense='>=', rhs=1, unit='1'))
    numbers = sorted(chosen)
    groups = cliques(chosen, wide)
    covered = {(a, b) for group in groups for a in group for b in group if a < b}
    pairs = [(a, b) for i, a in enumerate(numbers) for b in numbers[i + 1:]
             if (a, b) not in covered and clash(chosen[a], chosen[b], wide)]
    for t in range(1, rounds + 1):
        here = [n for n in numbers if t in window[n]]
        if len(here) > slots:
            rows.append(dict(id=f'slots_{t}', coeff={var(n, t): 1 for n in here}, sense='<=', rhs=slots, unit='1'))
        for index, group in enumerate(groups):
            members = [n for n in group if t in window[n]]
            if len(members) > 1:
                rows.append(dict(id=f'scope_{index}_{t}', coeff={var(n, t): 1 for n in members}, sense='<=', rhs=1, unit='1'))
        for a, b in pairs:
            if t in window[a] and t in window[b]:
                rows.append(dict(id=f'clash_{a}_{b}_{t}', coeff={var(a, t): 1, var(b, t): 1}, sense='<=', rhs=1, unit='1'))
    objective = dict(sense='min', unit='1', coeff={var(n, t): t if early else 0 for n in sorted(chosen) for t in window[n]})
    limits = dict(nodes=nodes or POSSIBLE_NODES)
    return dict(schema='1', task_id=f'{name}-rounds-{rounds}' + ('-early' if early else ''), source='task files',
                backend='exact', variables=variables, objective=objective, constraints=rows, limits=limits)




def rounds_of(values, rounds):
    by_round = {}
    for key, value in values.items():
        if value == 1:
            _, number, t = key.split('_')
            by_round.setdefault(int(t), []).append(int(number))
    return [sorted(by_round.get(t, [])) for t in range(1, rounds + 1)]


def plan(tasks, closed, slots, solve, drafts=False, wide=(), name='tasks'):
    """The plan as a dict. `solve(model)` gives (status, values, receipt id): the status is optimal, infeasible or limit.

    For each count of rounds from the lower bound up, the first program asks only whether a plan is possible. The first
    count with a plan is the smallest when each smaller count is infeasible. A second program then moves the tasks to
    the earliest rounds; it has a node limit, and a stop at that limit keeps the best plan found."""
    if slots < 1:
        raise Refused('tasks: --slots is 1 or more')
    chosen, waits = select(tasks, closed, drafts)
    result = dict(slots=slots, planned=len(chosen), waits=[dict(number=n, reason=r) for n, r in sorted(waits.items())],
                  rounds=[], receipts=[], count_proven=False, early_proven=False, bounds={})
    if not chosen:
        return result
    depth, height = chains(chosen)
    groups = cliques(chosen, wide)
    # Each task with no scope has a round of its own. The tasks with a scope need the size of their largest group.
    alone = sum(1 for t in chosen.values() if not t['scope'])
    bounds = dict(chain=max(depth.values()), slots=-(-len(chosen) // slots),
                  scope=alone + max([len(g) for g in groups] + [1 if alone < len(chosen) else 0]))
    result['bounds'] = bounds
    all_smaller_infeasible = True
    for rounds in range(max(bounds.values()), len(chosen) + 1):
        program = model(chosen, slots, rounds, depth, height, wide, name)
        if program is None:
            continue
        status, values, receipt = solve(program)
        result['receipts'].append(dict(rounds=rounds, question='possible', status=status, receipt=receipt))
        if status == 'infeasible':
            continue
        if not values:  # The limit stopped the search with no plan: a plan with this count is not excluded.
            all_smaller_infeasible = False
            continue
        result['rounds'] = rounds_of(values, rounds)
        result['count_proven'] = all_smaller_infeasible
        status, better, receipt = solve(model(chosen, slots, rounds, depth, height, wide, name, early=True, nodes=EARLY_NODES))
        result['receipts'].append(dict(rounds=rounds, question='early', status=status, receipt=receipt))
        if better:
            result['rounds'] = rounds_of(better, rounds)
        result['early_proven'] = status == 'optimal'
        return result
    raise Refused('tasks: no plan with one task in each round; the task data are not consistent')


def text(result, tasks, cite=lambda receipt: f'[calc:{receipt}]'):
    lines = []
    if not result['planned']:
        lines.append('No task is ready.')
    else:
        count = len(result['rounds'])
        possible = [r for r in result['receipts'] if r['question'] == 'possible']
        early = [r for r in result['receipts'] if r['question'] == 'early']
        if not count:
            lines.append('The solver found no plan before its limit ' + ' '.join(cite(r['receipt']) for r in possible) + '.')
        else:
            lines.append(f'{result["planned"]} tasks in {count} rounds with {result["slots"]} slots {cite(possible[-1]["receipt"])}.')
            if count == max(result['bounds'].values()):
                lines.append('This is the smallest count of rounds: it is equal to a lower bound.')
            elif result['count_proven']:
                lines.append('This is the smallest count of rounds: each smaller count has no plan ' +
                             ' '.join(cite(r['receipt']) for r in possible[:-1]) + '.')
            else:
                lines.append('A smaller count of rounds is possible: the solver stopped at its limit for a smaller count.')
            lines.append(('The tasks start as early as possible ' if result['early_proven'] else
                          'An earlier start of some tasks is possible: the solver stopped at its limit ') + cite(early[-1]['receipt']) + '.')
            for index, numbers in enumerate(result['rounds'], 1):
                lines.append(f'Round {index}:')
                lines += [f'  #{n}  {tasks[n]["title"]}' for n in numbers]
        b = result['bounds']
        lines.append(f'Lower bounds for the rounds: {b["chain"]} from the longest chain of dependencies, '
                     f'{b["slots"]} from the slots, {b["scope"]} from tasks that share a scope path.')
    if result['waits']:
        lines.append('Not in the plan:')
        lines += [f'  #{w["number"]}  {w["reason"]}' for w in result['waits']]
    return '\n'.join(lines)


def solver(api):
    """The `solve` of `plan` from the tool interface: (status, the value of each variable, the receipt id)."""
    def solve(program):
        answer = api.call('solve', program)
        if not answer['ok']:
            raise Refused(f'tasks: the solver refused the program: {answer["error"]}: {answer["detail"]}')
        receipt = answer['receipt']
        result = receipt['result']
        if result['candidate'] is not None and not result['check']['verified']:
            raise Refused(f'tasks: the exact check of the plan failed [calc:{receipt["run_id"]}]')
        values = None if result['candidate'] is None else {k: int(v) for k, v in result['candidate'].items()}
        return result['status'], values, receipt['run_id']
    return solve
