"""The exact arithmetic of evaluate: fractions, rounding, units, the expression parser and the refusals."""
import os, sys, tempfile
sys.dont_write_bytecode = True
_STORE = tempfile.TemporaryDirectory(prefix="raspy-calc-core-")
os.environ["RASPY_CALC_HOME"] = os.path.join(_STORE.name, "store")
import decimal, random, subprocess, unittest
from decimal import Decimal, localcontext
from fractions import Fraction
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from raspy_calc import api, core

def tearDownModule(): _STORE.cleanup()

def ev(op, vals=(), **k):
    q = dict(schema="1", task_id="t", source="fixture", operation=op, **k)
    if vals: q["operands"] = [dict(value=v, unit=u) for v, u in vals]
    return api.call("evaluate", q)
def ex(text, **k): return ev("expression", expression=text, **k)
def D(p, r="ROUND_HALF_EVEN"): return dict(places=p, rounding=r)

class Evaluate(unittest.TestCase):
    def ok(self, a, **k):
        self.assertTrue(a["ok"], a)
        for n, v in k.items(): self.assertEqual(a["receipt"]["result"][n], v)
    def no(self, a, code):
        self.assertFalse(a["ok"], a); self.assertEqual(a["error"], code, a); self.assertNotIn("receipt", a)

    def test_example(self): self.ok(ev("add", [("0.10", "USD"), ("0.20", "USD")], display=D(2)), exact="0.3", display="0.30", unit="USD")
    def test_repeating(self):
        self.ok(ev("divide", [("1", "1"), ("3", "1")], display=D(4)), exact="1/3", display="0.3333", display_is_exact=False)
        self.ok(ev("multiply", [("1/3", "1"), ("3", "1")]), exact="1")
        self.ok(ev("divide", [("7", "1"), ("8", "1")]), exact="0.875", rational="7/8")
    def test_large(self): self.ok(ev("add", [("9" * 60, "1"), ("1", "1")]), exact="1" + "0" * 60)
    def test_no_float_in_a_result(self):
        r = ev("divide", [("1", "1"), ("3", "1")], display=D(3))["receipt"]["result"]
        self.assertFalse([v for v in r.values() if isinstance(v, float)])
    def test_midpoints_against_decimal(self):
        rnd = random.Random(7)
        cases = ["0.125", "0.135", "-0.125", "-0.135", "2.5", "-2.5", "0", "-0.001", "0.005", "-0.005", "0.015", "1.005"] + [f"{rnd.randint(-10**9, 10**9)}e-5" for _ in range(300)]
        with localcontext() as c:
            c.prec = 100
            for r in sorted(core.ROUNDINGS):
                for s in cases:
                    want = Decimal(s).quantize(Decimal("0.01"), rounding=getattr(decimal, r))
                    self.assertEqual(Decimal(core.round_q(Fraction(s), 2, r)), want, (s, r))
            for r in sorted(core.ROUNDINGS):
                for s in cases[:12]:
                    got = ev("round", [(s, "1")], display=D(2, r))["receipt"]["result"]["display"]
                    self.assertEqual(Decimal(got), Decimal(s).quantize(Decimal("0.01"), rounding=getattr(decimal, r)), (s, r))
    def test_long_sum_against_decimal(self):
        rnd = random.Random(3); v = [f"{rnd.randint(-10**12, 10**12)}e-6" for _ in range(2000)]
        with localcontext() as c:
            c.prec = 200; want = sum(Decimal(x) for x in v)
        got = ev("sum", [(x, "1") for x in v])["receipt"]["result"]["exact"]
        self.assertEqual(Decimal(got), want)
        self.ok(ev("sum", [("0.1", "1")] * 1000), exact="100")
    def test_sum_against_bc(self):
        rnd = random.Random(3); v = [f"{rnd.randint(-10**12, 10**12)}e-6" for _ in range(200)]; plain = [format(Decimal(x), "f") for x in v]
        try: out = subprocess.run(["bc"], input="scale=6;" + "+".join(f"({p})" for p in plain) + "\n", text=True, capture_output=True, env={**os.environ, "BC_LINE_LENGTH": "0"}, timeout=10).stdout
        except FileNotFoundError: self.skipTest("bc absent")
        self.assertEqual(Decimal(ev("sum", [(x, "1") for x in v])["receipt"]["result"]["exact"]), Decimal(out.strip()))
    def test_refusals(self):
        self.no(ev("add", [("1", "USD"), ("1", "EUR")]), "incompatible_units"); self.no(ev("divide", [("1", "1"), ("0", "1")]), "division_by_zero")
        self.no(ev("percent", [("1", "1"), ("0.0", "1")]), "division_by_zero"); self.no(ev("exec", [("1", "1")]), "unknown_operation")
        self.no(ev("add", [("NaN", "1")]), "invalid_number"); self.no(ev("add", [("Infinity", "1")]), "invalid_number"); self.no(ev("add", [("1", "MB"), ("1", "B")]), "ambiguous_unit")
        self.no(ev("add", [(1.5, "1")]), "not_a_numeric_string"); self.no(ev("add", [("__import__('os')", "1")]), "invalid_number"); self.no(ev("add", [("1", "1")], code="x"), "unknown_field")
        self.no(ev("sum", [("1", "1"), (None, "1")]), "missing_observation"); self.no(ev("convert", [("1", "USD")], to_unit="EUR"), "missing_rate"); self.no(ev("mean", [("1", "1")]), "missing_denominator")
        self.no(ev("sqrt", [("2", "1")]), "missing_precision"); self.no(ev("count", items=["a", "a"]), "duplicates_need_rule")
        self.no(api.call("evaluate", [1]), "invalid_type"); self.no(api.call("run", {}), "unknown_tool"); self.no(ev("add", [("1/0", "1")]), "division_by_zero")
    def test_missing_and_denominator(self):
        v = [("1", "ms"), (None, "ms"), ("3", "ms")]
        self.ok(ev("mean", v, missing="exclude", denominator="observed"), exact="2", observed="2", missing="1"); self.ok(ev("mean", v, missing="exclude", denominator="all"), exact="4/3")
    def test_percent_and_compare(self):
        self.ok(ev("percent", [("1", "token"), ("8", "token")]), exact="12.5", unit="percent"); self.ok(ev("percent_change", [("150", "ms"), ("120", "ms")]), exact="25")
        self.ok(ev("compare", [("0.1", "1"), ("1/10", "1")]), relation="="); self.ok(ev("compare", [("2", "1"), ("3", "1")]), relation="<", exact="-1")
        self.ok(ev("median", [("5", "1"), ("1", "1"), ("2", "1"), ("10", "1")]), exact="3.5")
    def test_units(self):
        self.ok(ev("convert", [("1", "mi")], to_unit="km"), exact="1.609344"); self.ok(ev("convert", [("1", "GiB")], to_unit="MB"), exact="1073.741824")
        self.ok(ev("multiply", [("5", "USD/Mtoken"), ("2", "Mtoken")]), exact="10", unit="USD"); self.no(ev("convert", [("1", "s")], to_unit="MB"), "incompatible_units")
    def test_sqrt_bound(self):
        r = ev("sqrt", [("2", "1")], precision=20)["receipt"]["result"]; self.assertTrue(r["approximate"]); x = Decimal(r["exact"])
        with localcontext() as c: c.prec = 60; self.assertLessEqual(x * x, 2); self.assertGreater((x + Decimal("1e-20")) ** 2, 2)
        self.ok(ev("sqrt", [("2.25", "1")], precision=5), exact="1.5", approximate=False)
    def test_sets(self):
        self.ok(ev("set_compare", left=["a", "b"], right=["b", "c"]), only_left="1", only_right="1", equal=False); self.ok(ev("count", items=["a", "a"], distinct=True), exact="1")
        self.ok(ev("count", items=["a", "b", "c"]), exact="3")

class Expression(unittest.TestCase):
    def val(self, text): 
        a = ex(text); self.assertTrue(a["ok"], a); return a["receipt"]["result"]["exact"]
    def no(self, text, code):
        a = ex(text); self.assertFalse(a["ok"], a); self.assertEqual(a["error"], code, (text, a)); self.assertNotIn("receipt", a)
    def test_values(self):
        for text, want in [("0.1 + 0.2", "0.3"), ("1/3 + 1/6", "0.5"), ("2 + 3 * 4", "14"), ("(2 + 3) * 4", "20"), ("-(1 - 5) / 8", "0.5"), ("1 / 3", "1/3"), ("10 - 4 - 3", "3"),
                           ("2 / 4 / 5", "0.1"), ("--3", "3"), ("+7", "7"), ("1e3 * 1.5e-2", "15"), ("  12  ", "12"), ("3*-2", "-6"), ("1/3*3", "1"), ("9" * 40 + " + 1", "1" + "0" * 40)]:
            self.assertEqual(self.val(text), want, text)
    def test_against_fractions(self):
        rnd = random.Random(5)
        def tree(d):
            if d == 0 or rnd.random() < 0.3:
                n = f"{rnd.randint(0, 999)}.{rnd.randint(0, 99):02d}"; return n, Fraction(n)
            (a, x), (b, y) = tree(d - 1), tree(d - 1); o = rnd.choice("+-*/")
            if o == "/" and y == 0: o = "+"
            return f"({a} {o} {b})", {"+": x + y, "-": x - y, "*": x * y, "/": x / y if y else None}[o]
        for _ in range(200):
            text, want = tree(4); self.assertEqual(Fraction(self.val(text)), want, text)
    def test_display(self):
        r = ex("2/3", display=D(2))["receipt"]["result"]; self.assertEqual((r["exact"], r["display"], r["display_is_exact"], r["unit"]), ("2/3", "0.67", False, "1"))
    def test_unsafe_input(self):
        for text in ["__import__('os').system('true')", "os.getcwd()", "2 ** 3", "1; 2", "abs(1)", "0x10", "1_000", "1 if 1 else 2", "lambda: 1", "[1][0]", "'1'", "1 // 2", "1 % 2", "a", "1e99999", "1.", ".5", "1,5", "$5", "50%"]:
            self.no(text, "invalid_expression")
        self.no("1 / 0", "division_by_zero"); self.no("1 / (2 - 2)", "division_by_zero"); self.no("", "missing_field"); self.no("   ", "missing_field")
        self.no("(1 + 2", "invalid_expression"); self.no("1 + ", "invalid_expression"); self.no("1 2", "invalid_expression"); self.no(")", "invalid_expression"); self.no("()", "invalid_expression")
        self.no("(" * 500 + "1" + ")" * 500, "invalid_expression"); self.no("-" * 500 + "1", "invalid_expression"); self.no("1+" * 6000 + "1", "invalid_expression")
        a = ev("expression", [("1", "1")], expression="1"); self.assertEqual(a["error"], "unknown_field")
        a = ev("expression", expression=5); self.assertEqual(a["error"], "missing_field")

if __name__ == "__main__": unittest.main()
