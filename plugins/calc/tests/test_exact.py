"""The exact backend: known models, random models against full enumeration, the node limit, determinism and the refusals."""
import os, sys, tempfile
sys.dont_write_bytecode = True
_STORE = tempfile.TemporaryDirectory(prefix="raspy-calc-exact-")
os.environ["RASPY_CALC_HOME"] = os.path.join(_STORE.name, "store")
import copy, itertools, random, unittest
from fractions import Fraction
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from raspy_calc import api, exact, receipts
from raspy_calc.core import CalcError

def tearDownModule(): _STORE.cleanup()

def model(variables, sense, coeff, constraints, **k):
    """variables: (id, lower, upper) or (id, lower, upper, domain). constraints: (coefficients, sense, right side)."""
    return dict(schema="1", task_id="t", source="fixture", variables=[dict(id=v[0], domain=v[3] if len(v) > 3 else "integer", lb=v[1], ub=v[2]) for v in variables],
                objective=dict(sense=sense, coeff=coeff), constraints=[dict(id=f"c{n}", coeff=c, sense=s, rhs=r) for n, (c, s, r) in enumerate(constraints)], **k)

def F(x): return Fraction(x)
def holds(m, x):
    """True when the integer point x satisfies each bound and each constraint of the model, with fractions."""
    for v in m["variables"]:
        if not (F(v["lb"]) <= x[v["id"]] <= F(v["ub"])) or x[v["id"]] != int(x[v["id"]]): return False
    for c in m["constraints"]:
        a = sum(F(q) * x[i] for i, q in c["coeff"].items()); r = F(c["rhs"])
        if not (a <= r if c["sense"] == "<=" else a >= r if c["sense"] == ">=" else a == r): return False
    return True
def value(m, x): return sum((F(q) * x[i] for i, q in m["objective"]["coeff"].items()), Fraction(0))
def enumerate_all(m):
    """The best objective value by full enumeration, or None."""
    ids = [v["id"] for v in m["variables"]]; best = None
    ranges = [range(-(-F(v["lb"]).numerator // F(v["lb"]).denominator), F(v["ub"]).numerator // F(v["ub"]).denominator + 1) for v in m["variables"]]
    for p in itertools.product(*ranges):
        x = dict(zip(ids, p))
        if holds(m, x):
            z = value(m, x)
            if best is None or (z < best if m["objective"]["sense"] == "min" else z > best): best = z
    return best

def random_model(rnd):
    n = rnd.randint(3, 7); ids = [f"x{i}" for i in range(n)]; variables = []
    for i in ids:
        if rnd.random() < 0.3: variables.append((i, 0, 1, "binary"))
        else: lo = rnd.randint(-2, 2); variables.append((i, lo, lo + rnd.randint(0, 3)))
    def number(lo, hi):
        k = rnd.randint(lo, hi); f = rnd.random()
        return k if f < 0.6 else str(k) if f < 0.8 else f"{k}/{rnd.choice([2, 3, 4])}" if f < 0.9 else f"{k}.5"
    cons = []
    for _ in range(rnd.randint(1, 4)):
        co = {i: number(-5, 5) for i in ids if rnd.random() < 0.7} or {ids[0]: 1}
        cons.append((co, rnd.choice(["<=", "<=", ">=", ">=", "="]), number(-6, 10)))
    return model(variables, rnd.choice(["min", "max"]), {i: number(-9, 9) for i in ids if rnd.random() < 0.85}, cons)

KNAPSACK = model([(f"i{n}", 0, 1, "binary") for n in range(6)], "max", dict(i0=10, i1=13, i2=7, i3=8, i4=12, i5=4),
                 [(dict(i0=5, i1=7, i2=4, i3=4, i4=6, i5=2), "<=", 15)])
SETS = {"s0": [1, 2, 3], "s1": [2, 4], "s2": [3, 4, 5], "s3": [1, 5], "s4": [4, 5, 6], "s5": [6]}
SET_COVER = model([(s, 0, 1, "binary") for s in SETS], "min", {"s0": 3, "s1": 2, "s2": 3, "s3": 2, "s4": 3, "s5": 2},
                  [({s: 1 for s, e in SETS.items() if k in e}, ">=", 1) for k in range(1, 7)])
COST = [[9, 2, 7, 8], [6, 4, 3, 7], [5, 8, 1, 8], [7, 6, 9, 4]]
ASSIGNMENT = model([(f"a{w}{j}", 0, 1, "binary") for w in range(4) for j in range(4)], "min", {f"a{w}{j}": COST[w][j] for w in range(4) for j in range(4)},
                   [({f"a{w}{j}": 1 for j in range(4)}, "=", 1) for w in range(4)] + [({f"a{w}{j}": 1 for w in range(4)}, "=", 1) for j in range(4)])

class Known(unittest.TestCase):
    def solved(self, m, objective):
        r = exact.solve(m); self.assertEqual((r["status"], r["objective"], r["backend"], r["optimality_proven"]), ("optimal", objective, "exact", True), r)
        self.assertTrue(holds(m, r["solution"])); self.assertEqual(value(m, r["solution"]), Fraction(objective)); self.assertGreater(r["nodes"], 0)
        self.assertTrue(all(type(v) is int for v in r["solution"].values())); return r
    def test_knapsack(self):
        r = self.solved(KNAPSACK, "30"); self.assertEqual(enumerate_all(KNAPSACK), 30); self.assertEqual(sum(w * r["solution"][i] for i, w in KNAPSACK["constraints"][0]["coeff"].items()), 15)
    def test_set_cover(self): self.solved(SET_COVER, "6"); self.assertEqual(enumerate_all(SET_COVER), 6)
    def test_assignment(self):
        r = self.solved(ASSIGNMENT, "13"); self.assertEqual(sorted(k for k, v in r["solution"].items() if v), ["a01", "a10", "a22", "a33"])
    def test_infeasible(self):
        for m in [model([("x", 0, 5), ("y", 0, 5)], "min", dict(x=1), [(dict(x=1, y=1), ">=", 11)]),
                  model([("x", 0, 5), ("y", 0, 5)], "max", dict(x=1), [(dict(x=2, y=2), "=", 7)]),
                  model([("x", 0, 5)], "min", dict(x=1), [(dict(x=1), ">=", 3), (dict(x=1), "<=", 2)]),
                  model([("x", "0.2", "0.8")], "min", dict(x=1), []),
                  model([("x", 0, 5)], "min", dict(x=1), [({}, ">=", 1)])]:
            r = exact.solve(m); self.assertEqual((r["status"], r["solution"], r["objective"], r["optimality_proven"]), ("infeasible", None, None, False), m)
    def test_equality_constraints(self):
        m = model([("x", 0, 20), ("y", 0, 20), ("z", 0, 20)], "min", dict(x=1, y=1, z=1), [(dict(x=3, y=5, z=7), "=", 44), (dict(x=1, y=-1), "=", 2)])
        r = exact.solve(m); self.assertEqual((r["status"], r["objective"]), ("optimal", str(enumerate_all(m)))); self.assertTrue(holds(m, r["solution"]))
    def test_negative_coefficients(self):
        m = model([("x", -5, 5), ("y", -5, 5)], "max", dict(x=-3, y=2), [(dict(x=-1, y=-2), "<=", 4), (dict(x=2, y=-1), ">=", -6), (dict(x=-1, y=1), "<=", 3)])
        r = exact.solve(m); self.assertEqual((r["status"], Fraction(r["objective"])), ("optimal", enumerate_all(m))); self.assertTrue(holds(m, r["solution"]))
    def test_minimize_and_maximize(self):
        cons = [(dict(x=2, y=3), "<=", 12), (dict(x=1, y=-1), ">=", -2)]
        low = model([("x", 0, 6), ("y", 0, 6)], "min", dict(x=1, y=-2), cons); high = model([("x", 0, 6), ("y", 0, 6)], "max", dict(x=1, y=-2), cons)
        lo = exact.solve(low); hi = exact.solve(high)
        # min: x=1, y=3 gives 1 - 6 = -5. max: x=6, y=0 gives 6.
        self.assertEqual((lo["status"], lo["objective"], lo["solution"], hi["status"], hi["objective"], hi["solution"]), ("optimal", "-5", dict(x=1, y=3), "optimal", "6", dict(x=6, y=0)))
        self.assertEqual((enumerate_all(low), enumerate_all(high)), (-5, 6))
    def test_fraction_objective_and_rows(self):
        m = model([("x", 0, 4), ("y", 0, 4)], "max", dict(x="1/3", y="0.25"), [(dict(x="1/2", y="2/3"), "<=", "5/2")])
        r = exact.solve(m); self.assertEqual((r["status"], r["objective"], Fraction(r["objective"])), ("optimal", "4/3", enumerate_all(m)))
    def test_no_constraint_and_zero_objective(self):
        r = exact.solve(model([("x", -3, 4), ("y", 1, 2)], "max", dict(x=2, y=-1), [])); self.assertEqual((r["status"], r["objective"], r["solution"]), ("optimal", "7", dict(x=4, y=1)))
        r = exact.solve(model([("x", 0, 3), ("y", 0, 3)], "min", {}, [(dict(x=1, y=1), "=", 4)])); self.assertEqual((r["status"], r["objective"]), ("optimal", "0")); self.assertEqual(sum(r["solution"].values()), 4)
    def test_wide_intervals(self):
        m = model([("x", 0, 10**9), ("y", 0, 10**9)], "max", dict(x=3, y=2), [(dict(x=1, y=1), "<=", 1000000), (dict(x=1, y=-1), "<=", 10), (dict(x=7, y=-5), "=", 3)])
        r = exact.solve(m, node_limit=20000); self.assertEqual(r["status"], "optimal", r); self.assertTrue(holds(m, r["solution"]))
        x = r["solution"]; self.assertEqual((x["x"] + x["y"] <= 1000000, 7 * x["x"] - 5 * x["y"]), (True, 3)); self.assertEqual(r["objective"], str(3 * x["x"] + 2 * x["y"]))
        # 7x - 5y = 3 gives x = 5k + 4 and y = 7k + 5. x + y = 12k + 9 <= 1000000 gives the largest k.
        k = (1000000 - 9) // 12; self.assertEqual((x["x"], x["y"]), (5 * k + 4, 7 * k + 5))

class Random(unittest.TestCase):
    def test_random_against_enumeration(self):
        rnd = random.Random(20261226); seen = {"optimal": 0, "infeasible": 0}
        for t in range(320):
            m = random_model(rnd); want = enumerate_all(m); r = exact.solve(m); seen[r["status"]] += 1
            if want is None: self.assertEqual((r["status"], r["solution"], r["objective"]), ("infeasible", None, None), (t, m))
            else:
                self.assertEqual(r["status"], "optimal", (t, m)); self.assertEqual(Fraction(r["objective"]), want, (t, m))
                self.assertTrue(holds(m, r["solution"]), (t, m)); self.assertEqual(value(m, r["solution"]), want, (t, m))
        self.assertGreater(seen["optimal"], 60, seen); self.assertGreater(seen["infeasible"], 60, seen)
    def test_api_check_agrees(self):
        rnd = random.Random(99)
        for t in range(40):
            m = random_model(rnd); want = enumerate_all(m); a = api.call("solve", m); self.assertTrue(a["ok"], a); r = a["receipt"]; x = r["result"]
            self.assertEqual(x["backend"], "exact")
            if want is None: self.assertEqual((x["status"], x["candidate"], x["check"], r["validation_status"]), ("infeasible", None, None, "no_solution"))
            else:
                self.assertEqual((x["status"], x["check"]["verified"], x["check"]["failures"], r["validation_status"]), ("optimal", True, [], "verified"))
                self.assertEqual(Fraction(x["check"]["proposed_objective"]), want); self.assertEqual(Fraction(x["objective"]), want)
                v = api.call("verify", dict(run_id=r["run_id"]))["receipt"]["result"]; self.assertEqual((v["verified"], v["claim"], Fraction(v["proposed_objective"])), (True, "optimal_within_tolerances", want))

BIG = model([(f"i{n}", 0, 1, "binary") for n in range(30)], "max", {f"i{n}": 20 + (n * 37) % 23 for n in range(30)},
            [({f"i{n}": 11 + (n * 53) % 19 for n in range(30)}, "<=", 211), ({f"i{n}": 7 + (n * 29) % 13 for n in range(30)}, "<=", 150)])

class Limit(unittest.TestCase):
    def test_node_limit_gives_limit(self):
        r = exact.solve(BIG, node_limit=40); self.assertEqual((r["status"], r["nodes"], r["optimality_proven"]), ("limit", 40, False)); self.assertIn("NOT proven", r["message"])
        self.assertIsNotNone(r["solution"]); self.assertTrue(holds(BIG, r["solution"])); self.assertEqual(value(BIG, r["solution"]), Fraction(r["objective"]))
        r = exact.solve(BIG, node_limit=1); self.assertEqual((r["status"], r["solution"], r["objective"], r["nodes"]), ("limit", None, None, 1))
    def test_never_optimal_after_the_limit(self):
        for m in [KNAPSACK, SET_COVER, ASSIGNMENT]:
            full = exact.solve(m); self.assertEqual(full["status"], "optimal")
            for limit in range(1, full["nodes"] + 3):
                r = exact.solve(m, node_limit=limit)
                if limit < full["nodes"]:
                    self.assertEqual((r["status"], r["optimality_proven"], r["nodes"]), ("limit", False, limit), limit)
                    if r["solution"] is not None: self.assertTrue(holds(m, r["solution"])); self.assertEqual(value(m, r["solution"]), Fraction(r["objective"]))
                else: self.assertEqual(r, full, limit)
    def test_limit_from_the_model_and_in_the_receipt(self):
        m = copy.deepcopy(BIG); m["limits"] = dict(nodes=25); self.assertEqual(exact.solve(m)["status"], "limit")
        r = api.solve(BIG, node_limit=25); x = r["result"]; self.assertEqual((x["status"], x["optimality_proven"], x["nodes"], r["input"]["limits"]), ("limit", False, 25, dict(nodes=25)))
        self.assertNotIn("limits", BIG)
        v = api.call("verify", dict(run_id=r["run_id"]))["receipt"]["result"]
        self.assertEqual((v["solver_status"], v["claim"] in ("feasible_only", "no_solution")), ("limit", True)); self.assertIn("solver status", v["optimality"])
    def test_time_limit(self):
        m = copy.deepcopy(BIG); m["limits"] = dict(seconds="1/1000000000"); r = exact.solve(m); self.assertEqual((r["status"], r["optimality_proven"]), ("limit", False)); self.assertIn("seconds", r["message"])
    def test_default_node_limit(self): self.assertEqual(exact.DEFAULT_NODE_LIMIT, 2_000_000)
    def test_bad_node_limit(self):
        for n in (0, -1, 1.5, "5", True):
            with self.assertRaises(CalcError) as e: exact.solve(KNAPSACK, node_limit=n)
            self.assertEqual(e.exception.code, "invalid_limits")

class Determinism(unittest.TestCase):
    def test_same_answer_each_time(self):
        rnd = random.Random(4); models = [KNAPSACK, SET_COVER, ASSIGNMENT, BIG] + [random_model(rnd) for _ in range(30)]
        for m in models:
            a = exact.solve(m, node_limit=3000); b = exact.solve(copy.deepcopy(m), node_limit=3000); self.assertEqual(a, b)
    def test_tie_has_one_fixed_solution(self):
        m = model([(i, 0, 1, "binary") for i in "abcd"], "max", dict(a=1, b=1, c=1, d=1), [(dict(a=1, b=1, c=1, d=1), "<=", 2)])
        self.assertEqual({tuple(sorted(exact.solve(m)["solution"].items())) for _ in range(5)}.__len__(), 1)

class Refusals(unittest.TestCase):
    def code(self, m, **k):
        with self.assertRaises(CalcError) as e: exact.solve(m, **k)
        return e.exception
    def test_continuous_variable(self):
        m = model([("x", 0, 5), ("y", 0, 5, "continuous")], "max", dict(x=1, y=1), [(dict(x=1, y=1), "<=", 7)])
        e = self.code(m); self.assertEqual(e.code, "needs_highs"); self.assertIn("HiGHS", e.detail)
        a = api.call("solve", dict(m, backend="exact")); self.assertEqual((a["ok"], a["error"]), (False, "needs_highs")); self.assertNotIn("receipt", a)
    def test_unbounded_integer(self):
        for lb, ub in [(0, None), (None, 5), (None, None)]:
            e = self.code(model([("x", lb, ub)], "max", dict(x=1), [(dict(x=1), "<=", 7)])); self.assertEqual(e.code, "unbounded_integer")
    def test_inexact_float(self):
        base = lambda: model([("x", 0, 5), ("y", 0, 5)], "max", dict(x=1, y=1), [(dict(x=1, y=1), "<=", 7)])
        for edit in [lambda m: m["objective"]["coeff"].update(x=0.1), lambda m: m["constraints"][0]["coeff"].update(y=2.5), lambda m: m["constraints"][0].update(rhs=7.25),
                     lambda m: m["variables"][0].update(ub=4.5), lambda m: m["variables"][1].update(lb=float("nan")), lambda m: m["constraints"][0].update(rhs=float("inf"))]:
            m = base(); edit(m); e = self.code(m); self.assertEqual(e.code, "inexact_float"); self.assertIn("string", e.detail)
        m = base(); m["objective"]["coeff"]["x"] = 2.0; m["constraints"][0]["rhs"] = 7.0; self.assertEqual(exact.solve(m)["objective"], "12")
        m = base(); m["objective"]["coeff"]["x"] = True; self.assertEqual(self.code(m).code, "not_a_numeric_string")
    def test_bad_models(self):
        base = lambda: model([("x", 0, 5), ("y", 0, 5)], "max", dict(x=1, y=1), [(dict(x=1, y=1), "<=", 7)])
        for edit, code in [(lambda m: m["objective"]["coeff"].update(z=1), "unknown_variable"), (lambda m: m["constraints"].append(m["constraints"][0]), "invalid_id"),
                           (lambda m: m["constraints"][0].update(rhs="nan"), "invalid_number"), (lambda m: m["variables"][0].update(domain="real"), "invalid_domain"),
                           (lambda m: m["variables"][0].update(lb=6), "empty_domain"), (lambda m: m["objective"].update(sense="best"), "invalid_sense"),
                           (lambda m: m.update(backend="cplex"), "invalid_backend"), (lambda m: m.update(variables=[]), "no_decision"), (lambda m: m.update(extra=1), "unknown_field"),
                           (lambda m: m["variables"].append(dict(id="b", domain="binary", lb=0, ub=2)), "invalid_binary_bounds"), (lambda m: m.pop("source"), "missing_field")]:
            m = base(); edit(m); a = api.call("solve", m); self.assertEqual((a["ok"], a["error"]), (False, code), a)
    def test_store_is_isolated(self): self.assertTrue(str(receipts.home()).startswith(_STORE.name))

if __name__ == "__main__": unittest.main()
