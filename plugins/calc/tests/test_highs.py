"""The HiGHS backend. The tests that need scipy are skipped when Python cannot import it."""
import os, sys, tempfile
sys.dont_write_bytecode = True
_STORE = tempfile.TemporaryDirectory(prefix="raspy-calc-highs-")
os.environ["RASPY_CALC_HOME"] = os.path.join(_STORE.name, "store")
import copy, random, unittest
from fractions import Fraction
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from raspy_calc import api, exact, highs
from raspy_calc.core import CalcError

def tearDownModule(): _STORE.cleanup()

try:
    import scipy.optimize  # noqa: F401
    SCIPY = True
except ImportError: SCIPY = False

SEL = dict(schema="1", task_id="selection", source="fixture", variables=[dict(id="a", domain="binary", lb="0", ub="1"), dict(id="b", domain="binary", lb="0", ub="1")],
           objective=dict(sense="min", unit="token", coeff=dict(a="120", b="80")), constraints=[dict(id="coverage", coeff=dict(a="1", b="1"), sense=">=", rhs="1", unit="count")],
           limits=dict(seconds=10, relative_gap="0"), tolerances=dict(feasibility="0.000001", integrality="0.000001"))

def random_model(rnd, t):
    n = rnd.randint(3, 7); ids = [f"x{i}" for i in range(n)]; variables = []
    for i in ids:
        lo = rnd.randint(-2, 2); variables.append(dict(id=i, domain="integer", lb=lo, ub=lo + rnd.randint(0, 3)))
    cons = [dict(id=f"c{k}", coeff={i: rnd.randint(-5, 5) for i in ids if rnd.random() < 0.7} or {ids[0]: 1}, sense=rnd.choice(["<=", ">=", "<=", ">=", "="]), rhs=rnd.randint(-6, 10)) for k in range(rnd.randint(1, 4))]
    return dict(schema="1", task_id=f"r{t}", source="fixture", variables=variables, objective=dict(sense=rnd.choice(["min", "max"]), coeff={i: rnd.randint(-9, 9) for i in ids}), constraints=cons)

class Simulated(unittest.TestCase):
    """The status map of the backend, with a function in the place of HiGHS. These tests need no scipy."""
    def fake(self, status, message, x, fun): return lambda *a: dict(status=status, message=message, x=x, fun=fun, bound=None, gap=None, version="simulated")
    def test_limit_is_never_optimal(self):
        r = highs.solve(SEL, runner=self.fake(1, "Time limit reached", [1.0, 0.0], 120.0)); self.assertEqual((r["status"], r["optimality_proven"], r["candidate"], r["objective"]), ("limit", False, dict(a="1.0", b="0.0"), "120.0"))
        r = highs.solve(SEL, runner=self.fake(1, "Time limit reached", None, None)); self.assertEqual((r["status"], r["optimality_proven"], r["candidate"], r["objective"]), ("limit", False, None, None))
    def test_other_statuses(self):
        self.assertEqual(highs.solve(SEL, runner=self.fake(2, "infeasible", None, None))["status"], "infeasible"); self.assertEqual(highs.solve(SEL, runner=self.fake(3, "unbounded", None, None))["status"], "unbounded")
        self.assertEqual(highs.solve(SEL, runner=self.fake(4, "Unbounded or infeasible", None, None))["status"], "ambiguous")
        def boom(*a): raise RuntimeError("x")
        r = highs.solve(SEL, runner=boom); self.assertEqual((r["status"], r["candidate"], r["optimality_proven"]), ("tool_failure", None, False))
    def test_max_negates_the_objective(self):
        m = copy.deepcopy(SEL); m["objective"]["sense"] = "max"; r = highs.solve(m, runner=self.fake(0, "Optimal", [1.0, 1.0], -200.0)); self.assertEqual((r["status"], r["objective"], r["optimality_proven"]), ("optimal", "200.0", True))
    def test_inexact_conversion_is_recorded(self):
        m = copy.deepcopy(SEL); m["objective"]["coeff"]["a"] = "0.1"; r = highs.solve(m, runner=self.fake(0, "Optimal", [0.0, 1.0], 80.0)); self.assertEqual(r["conversions"]["binary64_inexact"], ["objective.a"])
    @unittest.skipIf(SCIPY, "Python can import scipy")
    def test_refusal_without_scipy(self):
        self.assertFalse(highs.available())
        with self.assertRaises(CalcError) as e: highs.solve(SEL)
        self.assertEqual(e.exception.code, "highs_unavailable"); self.assertIn("scipy", e.exception.detail)
        a = api.call("solve", dict(SEL, backend="highs")); self.assertEqual((a["ok"], a["error"]), (False, "highs_unavailable")); self.assertNotIn("receipt", a)
        m = copy.deepcopy(SEL); m["variables"][0]["domain"] = "continuous"; a = api.call("solve", m); self.assertEqual((a["ok"], a["error"]), (False, "highs_unavailable"))

@unittest.skipUnless(SCIPY, "Python cannot import scipy")
class Highs(unittest.TestCase):
    def test_fixture(self):
        r = api.solve(SEL, backend="highs"); x = r["result"]
        self.assertEqual((r["backend"], x["backend"], x["status"], x["check"]["verified"], x["check"]["proposed"], x["check"]["proposed_objective"]), ("highs", "highs", "optimal", True, dict(a="0", b="1"), "80"))
        self.assertIn("scipy", r["backend_version"])
    def test_agrees_with_the_exact_backend(self):
        rnd = random.Random(20261226); seen = {"optimal": 0, "infeasible": 0}
        for t in range(120):
            m = random_model(rnd, t); e = exact.solve(m); r = api.solve(m, backend="highs"); x = r["result"]; seen[e["status"]] += 1
            self.assertEqual(x["status"], e["status"], (t, m))
            if e["status"] == "optimal":
                self.assertTrue(x["check"]["verified"], (t, x["check"])); self.assertEqual(Fraction(x["check"]["proposed_objective"]), Fraction(e["objective"]), (t, m))
            else: self.assertIsNone(x["candidate"])
        self.assertGreater(seen["optimal"], 20, seen); self.assertGreater(seen["infeasible"], 20, seen)
    def test_continuous_variable_solves_and_passes_verify(self):
        m = dict(schema="1", task_id="mix", source="fixture", variables=[dict(id="a", domain="continuous", lb="0", ub="10"), dict(id="b", domain="continuous", lb="0", ub="10"), dict(id="n", domain="integer", lb=0, ub=3)],
                 objective=dict(sense="max", unit="USD", coeff=dict(a="0.1", b="0.2", n=1)), constraints=[dict(id="cap", coeff=dict(a=1, b=1), sense="<=", rhs=12, unit="h"), dict(id="link", coeff=dict(n=2, b=1), sense="<=", rhs=14)])
        a = api.call("solve", m); self.assertTrue(a["ok"], a); r = a["receipt"]; x = r["result"]
        self.assertEqual((x["backend"], x["status"], x["check"]["verified"], r["validation_status"]), ("highs", "optimal", True, "verified"))
        self.assertLess(abs(Fraction(x["check"]["objective_recomputed"]) - Fraction(5)), Fraction(1, 10**6))   # n=3, b=8, a=4: 3 + 1.6 + 0.4 = 5
        v = api.call("verify", dict(run_id=r["run_id"]))["receipt"]["result"]; self.assertEqual((v["verified"], v["claim"], v["solver_status"]), (True, "optimal_within_tolerances", "optimal"))
        v = api.call("verify", dict(schema="1", task_id="mix", model=m, solve_run_id=r["run_id"], candidate=x["candidate"], objective=x["objective"]))["receipt"]["result"]
        self.assertEqual((v["verified"], v["claim"]), (True, "optimal_within_tolerances"))
        e = api.call("solve", dict(m, backend="exact")); self.assertEqual((e["ok"], e["error"]), (False, "needs_highs"))
    def test_unbounded(self):
        m = dict(schema="1", task_id="u", source="fixture", variables=[dict(id="a", domain="continuous", lb="0", ub=None)], objective=dict(sense="max", coeff=dict(a=1)), constraints=[])
        r = api.solve(m)["result"]; self.assertIn(r["status"], ("unbounded", "ambiguous")); self.assertIsNone(r["candidate"]); self.assertFalse(r["optimality_proven"])

if __name__ == "__main__": unittest.main()
