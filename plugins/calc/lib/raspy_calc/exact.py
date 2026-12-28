"""An exact solver for pure integer programs. It uses only the standard library.

The search is a depth-first branch and bound. Each node tightens the interval of each variable from the
rows (bound propagation). The objective is one more row: its right side is the best value minus one step,
so a node that cannot give a better value is infeasible. All arithmetic is integer arithmetic: each row
is multiplied by the common denominator of its numbers. The result is deterministic."""
import math, time
from fractions import Fraction
from .core import CalcError, parse_model

NAME = "exact"
DEFAULT_NODE_LIMIT = 2_000_000
ROW_VISITS = 20_000      # the most row visits of the propagation in one node; the search stays correct when it stops there
ENUMERATE_WIDTH = 16     # an interval this wide or less: try the best end value, then the remainder; a wider interval: two halves

def refuse_if_not_integer(P):
    c = P.continuous()
    if c: raise CalcError("needs_highs", f"variable {c[0]} is continuous. The exact backend solves only pure integer models with finite bounds. The model needs the HiGHS backend.")

def scaled(co, rhs):
    """One row as integers: (terms, right side) of `sum(a * x) <= right side`."""
    den = math.lcm(rhs.denominator, *(q.denominator for q in co.values()))
    terms = [(j, int(q * den)) for j, q in co.items() if q]
    b = rhs * den; g = math.gcd(*(a for _, a in terms)) if terms else 1
    # The left side is a multiple of g, so the floor of the right side is a correct, tighter limit.
    return [(j, a // g) for j, a in terms], math.floor(b / g)

def build(P):
    ids = list(P.V); index = {i: n for n, i in enumerate(ids)}
    lo = [math.ceil(P.V[i][1]) for i in ids]; hi = [math.floor(P.V[i][2]) for i in ids]
    rows = []
    for co, sense, rhs, _ in P.C.values():
        num = {index[i]: q for i, q in co.items()}
        if sense in ("<=", "="): rows.append(list(scaled(num, rhs)))
        if sense in (">=", "="): rows.append(list(scaled({j: -q for j, q in num.items()}, -rhs)))
    s = 1 if P.sense == "min" else -1
    den = math.lcm(1, *(q.denominator for q in P.obj.values()))
    c = [0] * len(ids)
    for i, q in P.obj.items(): c[index[i]] = int(s * q * den)
    return ids, lo, hi, rows, c, s, den

def propagate(rows, var_rows, lo, hi, queue):
    """Tighten lo and hi in place. Return False when a row cannot hold."""
    queued = set(queue); visits = ROW_VISITS
    while queue and visits:
        r = queue.pop(); queued.discard(r); visits -= 1
        terms, b = rows[r]
        if b is None: continue
        slack = b - sum(a * lo[j] if a > 0 else a * hi[j] for j, a in terms)
        if slack < 0: return False
        for j, a in terms:
            if a > 0:
                n = lo[j] + slack // a
                if n >= hi[j]: continue
                hi[j] = n
            else:
                n = hi[j] - slack // -a
                if n <= lo[j]: continue
                lo[j] = n
            for k in var_rows[j]:
                if k != r and k not in queued: queued.add(k); queue.append(k)
    return True

def search(lo, hi, rows, c, node_limit, deadline=None):
    """-> (best value, best point, nodes, reason). reason: None when the search finished, else `nodes` or `seconds`."""
    n = len(lo); rows = [list(r) for r in rows]; step = math.gcd(*c) or 1
    cut = len(rows); rows.append([[(j, a) for j, a in enumerate(c) if a], None])
    var_rows = [[] for _ in range(n)]
    for r, (terms, _) in enumerate(rows):
        for j, _ in terms: var_rows[j].append(r)
    best = None; point = None; nodes = 0
    if any(l > h for l, h in zip(lo, hi)): return None, None, 0, None
    stack = [(lo, hi, None)]
    while stack:
        if nodes >= node_limit: return best, point, nodes, "nodes"
        if deadline is not None and nodes % 256 == 0 and time.monotonic() > deadline: return best, point, nodes, "seconds"
        plo, phi, change = stack.pop(); nodes += 1
        lo = plo[:]; hi = phi[:]
        if change is None: queue = list(range(len(rows) - 1, -1, -1))
        else:
            j, lo[j], hi[j] = change
            queue = [r for r in reversed(var_rows[j])]
            if cut not in queue: queue.insert(0, cut)
        if not propagate(rows, var_rows, lo, hi, queue): continue
        # The row to branch in: the row that can still fail and has the fewest free variables. The first such row wins a tie.
        pick = None; fewest = n + 1
        for r in range(cut):
            terms, b = rows[r]; free = 0; top = 0
            for j, a in terms:
                if lo[j] != hi[j]: free += 1
                top += a * hi[j] if a > 0 else a * lo[j]
            if free and top > b and free < fewest: pick, fewest = r, free
        if pick is None:
            # No row can fail on a free variable: give each free variable its best value for the objective.
            x = [lo[j] if c[j] >= 0 else hi[j] for j in range(n)]
            if all(sum(a * x[j] for j, a in terms) <= b for terms, b in rows[:cut]):
                value = sum(a * v for a, v in zip(c, x))
                if best is None or value < best: best, point = value, x; rows[cut][1] = value - step
            continue
        j, a = min(((j, a) for j, a in rows[pick][0] if lo[j] != hi[j]), key=lambda t: (hi[t[0]] - lo[t[0]], t[0]))
        low_first = c[j] > 0 or (c[j] == 0 and a > 0)
        if hi[j] - lo[j] <= ENUMERATE_WIDTH:
            first, second = ((j, lo[j], lo[j]), (j, lo[j] + 1, hi[j])) if low_first else ((j, hi[j], hi[j]), (j, lo[j], hi[j] - 1))
        else:
            mid = (lo[j] + hi[j]) // 2; halves = ((j, lo[j], mid), (j, mid + 1, hi[j]))
            first, second = halves if low_first else halves[::-1]
        stack.append((lo, hi, second)); stack.append((lo, hi, first))
    return best, point, nodes, None

def fraction_text(q): return str(q.numerator) if q.denominator == 1 else f"{q.numerator}/{q.denominator}"

def solve_parsed(P, node_limit=None):
    refuse_if_not_integer(P)
    limit = node_limit if node_limit is not None else P.nodes if P.nodes is not None else DEFAULT_NODE_LIMIT
    if type(limit) is not int or limit < 1: raise CalcError("invalid_limits", "node_limit must be an integer of 1 or more")
    ids, lo, hi, rows, c, s, den = build(P)
    deadline = None if P.seconds is None else time.monotonic() + float(P.seconds)
    best, point, nodes, reason = search(lo, hi, rows, c, limit, deadline)
    if reason:
        status = "limit"; found = "The best solution found is in the result." if point else "No solution was found."
        message = f"The search stopped at the limit of {limit} nodes. " if reason == "nodes" else f"The search stopped at the limit of {P.seconds} seconds. "
        message += found + " Optimality is NOT proven."
    elif point is None: status, message = "infeasible", "The search finished. No point satisfies all constraints and bounds."
    else: status, message = "optimal", "The search finished. Optimality is proven."
    return dict(status=status, solution=dict(zip(ids, point)) if point else None, objective=fraction_text(Fraction(s * best, den)) if point else None,
                nodes=nodes, backend=NAME, optimality_proven=status == "optimal", message=message)

def solve(model, node_limit=None):
    """Solve a pure integer model given as the model JSON. -> status, solution, objective, nodes, backend.
    status: optimal (the search finished), infeasible, or limit (optimality is NOT proven)."""
    return solve_parsed(parse_model(model), node_limit)
