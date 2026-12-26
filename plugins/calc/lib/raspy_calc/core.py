"""Exact arithmetic and the model parser. Each finite decimal is a Fraction. No result passes through a float.
No input runs as Python code: `expression` has its own small parser."""
import math, re
from fractions import Fraction

class CalcError(Exception):
    def __init__(self, code, detail=""):
        super().__init__(f"{code}: {detail}"); self.code, self.detail = code, detail

DEC = re.compile(r"^[+-]?\d{1,4000}(\.\d{1,4000})?([eE][+-]?\d{1,4})?$")
RAT = re.compile(r"^[+-]?\d{1,4000}/\d{1,4000}$")
ROUNDINGS = {"ROUND_HALF_EVEN", "ROUND_HALF_UP", "ROUND_HALF_DOWN", "ROUND_UP", "ROUND_DOWN", "ROUND_CEILING", "ROUND_FLOOR"}
CURRENCIES = {"USD", "EUR", "GBP", "MXN", "CAD", "JPY"}
# unit -> (dimension, exact factor to the base unit). MB and MiB are different on purpose.
UNITS = {
    "ns": ("time", "1/1000000000"), "us": ("time", "1/1000000"), "ms": ("time", "1/1000"), "s": ("time", "1"),
    "min": ("time", "60"), "h": ("time", "3600"), "day": ("time", "86400"),
    "byte": ("data", "1"), "kB": ("data", "1000"), "MB": ("data", "1000000"), "GB": ("data", "1000000000"),
    "KiB": ("data", "1024"), "MiB": ("data", "1048576"), "GiB": ("data", "1073741824"),
    "mm": ("length", "1/1000"), "cm": ("length", "1/100"), "m": ("length", "1"), "km": ("length", "1000"),
    "in": ("length", "0.0254"), "ft": ("length", "0.3048"), "mi": ("length", "1609.344"),
    "g": ("mass", "1"), "kg": ("mass", "1000"), "lb": ("mass", "453.59237"),
    "token": ("token", "1"), "ktoken": ("token", "1000"), "Mtoken": ("token", "1000000"),
    "1": ("ratio", "1"), "percent": ("ratio", "1/100"),
}
AMBIGUOUS = {"K", "KB", "k", "M", "G", "B", "b", "ton", "oz", "gal", "$", "dollar", "month", "year", "%", ""}

def num(s, where="value"):
    if not isinstance(s, str): raise CalcError("not_a_numeric_string", f"{where} must be a string")
    if RAT.match(s):
        if int(s.split("/")[1]) == 0: raise CalcError("division_by_zero", where)
        return Fraction(s)
    if not DEC.match(s): raise CalcError("invalid_number", f"{where}={s[:40]!r}")
    return Fraction(s)

def keys(o, req, opt, where):
    if not isinstance(o, dict): raise CalcError("invalid_type", f"{where} must be an object")
    m = set(req) - set(o); x = set(o) - set(req) - set(opt)
    if m: raise CalcError("missing_field", f"{where}: {sorted(m)}")
    if x: raise CalcError("unknown_field", f"{where}: {sorted(x)}")

def unit(u, where="unit"):
    """A unit is name or name*name/name. Any label is legal except an ambiguous one."""
    if not isinstance(u, str) or u in AMBIGUOUS: raise CalcError("ambiguous_unit", f"{where}={u!r}")
    if u == "1": return {}
    out = {}
    for i, part in enumerate(u.split("/")):
        for n in part.split("*"):
            if n == "1": continue
            if n in AMBIGUOUS or not re.match(r"^[A-Za-z][A-Za-z0-9_]*(\^\d)?$", n): raise CalcError("ambiguous_unit", f"{where}={u!r}")
            b, _, e = n.partition("^"); out[b] = out.get(b, 0) + (1 if i == 0 else -1) * int(e or 1)
    return {k: v for k, v in out.items() if v}

def ustr(d):
    f = lambda it: "*".join(k + (f"^{abs(v)}" if abs(v) > 1 else "") for k, v in sorted(it))
    a = f([x for x in d.items() if x[1] > 0]); b = f([x for x in d.items() if x[1] < 0])
    return (a or "1") + (("/" + b.replace("*", "/")) if b else "")

def exact(q):
    """Terminating decimals as decimals, all others as n/d."""
    d = q.denominator; k2 = k5 = 0
    while d % 2 == 0: d //= 2; k2 += 1
    while d % 5 == 0: d //= 5; k5 += 1
    if d != 1: return f"{q.numerator}/{q.denominator}"
    return fixed(q.numerator * 10 ** max(k2, k5) // q.denominator, max(k2, k5))

def fixed(n, places):
    s = str(abs(n)).rjust(places + 1, "0")
    return ("-" if n < 0 else "") + (s[:-places] + "." + s[-places:] if places else s)

def round_q(q, places, rule):
    if type(places) is not int or not 0 <= places <= 1000: raise CalcError("invalid_places", str(places))
    if rule not in ROUNDINGS: raise CalcError("unknown_rounding", str(rule))
    x = q * 10 ** places; fl = x.numerator // x.denominator; r = x - fl
    if r == 0: n = fl
    elif rule == "ROUND_FLOOR": n = fl
    elif rule == "ROUND_CEILING": n = fl + 1
    elif rule == "ROUND_DOWN": n = fl if q > 0 else fl + 1
    elif rule == "ROUND_UP": n = fl + 1 if q > 0 else fl
    else:
        h = Fraction(1, 2)
        if r != h: n = fl + (r > h)
        elif rule == "ROUND_HALF_EVEN": n = fl + fl % 2
        elif rule == "ROUND_HALF_UP": n = fl + (q > 0)
        else: n = fl + (q < 0)
    return fixed(n, places)

SAME = {"add", "subtract", "sum", "mean", "median", "min", "max", "compare", "difference", "percent", "percent_change"}
ARITY = {"subtract": 2, "divide": 2, "compare": 2, "difference": 2, "percent": 2, "percent_change": 2, "convert": 1, "round": 1, "sqrt": 1}
OPS = SAME | {"multiply", "divide", "convert", "round", "sqrt", "count", "set_compare", "expression"}

def evaluate(req):
    keys(req, ["schema", "task_id", "source", "operation"], ["operands", "display", "missing", "denominator", "to_unit", "rate", "precision", "items", "left", "right", "distinct", "price", "expression"], "request")
    if req["schema"] != "1": raise CalcError("unsupported_schema", str(req["schema"]))
    for k in ("task_id", "source"):
        if not isinstance(req[k], str) or not req[k].strip(): raise CalcError("missing_field", k)
    op = req["operation"]; warn = []
    if op not in OPS: raise CalcError("unknown_operation", str(op)[:60])
    disp = req.get("display")
    if disp is not None: keys(disp, ["places", "rounding"], [], "display")
    res = dict(operation=op, approximate=False)

    if op in ("count", "set_compare"):
        def lst(k):
            v = req.get(k)
            if not isinstance(v, list) or any(not isinstance(i, str) for i in v): raise CalcError("invalid_type", f"{k} must be a list of strings")
            return v
        if op == "count":
            it = lst("items"); dup = len(it) - len(set(it))
            if dup and "distinct" not in req: raise CalcError("duplicates_need_rule", "set distinct to true or false")
            q = Fraction(len(set(it)) if req.get("distinct") else len(it)); res.update(duplicates=str(dup))
        else:
            a, b = lst("left"), lst("right"); A, B = set(a), set(b)
            res.update(left_count=str(len(a)), right_count=str(len(b)), left_duplicates=str(len(a) - len(A)), right_duplicates=str(len(b) - len(B)),
                       both=str(len(A & B)), only_left=str(len(A - B)), only_right=str(len(B - A)), equal=A == B and len(a) == len(A) and len(b) == len(B),
                       only_left_sample=sorted(A - B)[:20], only_right_sample=sorted(B - A)[:20])
            q = Fraction(len(A ^ B))
        return finish(res, q, {"count": 1}, disp, warn)

    if op == "expression":
        if "operands" in req: raise CalcError("unknown_field", "expression takes no operands")
        return finish(res, expression(req.get("expression")), {}, disp, warn)

    ops = req.get("operands")
    if not isinstance(ops, list) or not ops: raise CalcError("missing_field", "operands")
    vals = []; miss = 0
    for i, o in enumerate(ops):
        keys(o, ["value", "unit"], ["ref"], f"operands[{i}]"); u = unit(o["unit"], f"operands[{i}].unit")
        if o["value"] is None:
            miss += 1
            if req.get("missing", "reject") != "exclude" or op not in ("sum", "mean", "median", "min", "max"): raise CalcError("missing_observation", f"operands[{i}]")
            continue
        vals.append((num(o["value"], f"operands[{i}]"), u))
    if miss: warn.append(f"excluded_missing={miss}")
    res.update(observed=str(len(vals)), missing=str(miss))
    if not vals: raise CalcError("no_observations")
    if op in ARITY and len(vals) != ARITY[op]: raise CalcError("wrong_arity", op)
    if any(c in u for _, u in vals for c in CURRENCIES):
        p = req.get("price")
        if p is None: warn.append("currency_without_price_metadata")
        else: keys(p, ["currency", "billing_unit", "price_source", "effective_date"], [], "price"); res["price"] = p
    v = [x for x, _ in vals]; u0 = vals[0][1]
    if op in SAME and any(u != u0 for _, u in vals): raise CalcError("incompatible_units", " vs ".join(sorted({ustr(u) for _, u in vals})))
    if op in ("add", "sum"): q = sum(v, Fraction(0))
    elif op in ("subtract", "difference"): q = v[0] - v[1]
    elif op == "mean":
        if req.get("denominator") not in ("observed", "all"): raise CalcError("missing_denominator", "observed or all")
        n = len(v) if req["denominator"] == "observed" else len(ops); q = sum(v, Fraction(0)) / n; res["denominator"] = str(n)
    elif op == "median": s = sorted(v); m = len(s) // 2; q = s[m] if len(s) % 2 else (s[m - 1] + s[m]) / 2
    elif op == "min": q = min(v)
    elif op == "max": q = max(v)
    elif op == "compare": q = v[0] - v[1]; res["relation"] = "<" if q < 0 else ">" if q > 0 else "="
    elif op in ("percent", "percent_change"):
        if v[1] == 0: raise CalcError("division_by_zero", "denominator")
        q = (v[0] if op == "percent" else v[0] - v[1]) * 100 / v[1]
        res["denominator"] = exact(v[1]) + " " + ustr(u0); u0 = {"percent": 1}
    elif op in ("multiply", "divide"):
        q = v[0]; u = dict(u0)
        for x, w in vals[1:]:
            if op == "divide" and x == 0: raise CalcError("division_by_zero", "operands[1]")
            q = q * x if op == "multiply" else q / x
            for k, e in w.items(): u[k] = u.get(k, 0) + (e if op == "multiply" else -e)
        u0 = {k: e for k, e in u.items() if e}
    elif op == "round":
        if disp is None: raise CalcError("missing_field", "display")
        q = v[0]
    elif op == "sqrt":
        if v[0] < 0: raise CalcError("domain_error", "sqrt of a negative value")
        if any(e % 2 for e in u0.values()): raise CalcError("incompatible_units", "sqrt")
        p = req.get("precision")
        if type(p) is not int or not 1 <= p <= 500: raise CalcError("missing_precision", "sqrt needs precision (decimal places, 1..500)")
        s = 10 ** (2 * p); n = math.isqrt(v[0].numerator * s // v[0].denominator); q = Fraction(n, 10 ** p)
        u0 = {k: e // 2 for k, e in u0.items()}
        if q * q != v[0]: res.update(approximate=True, error_bound=exact(Fraction(1, 10 ** p)), error_rule="truncated, 0 <= true - value < error_bound")
    elif op == "convert":
        t = req.get("to_unit"); tu = unit(t, "to_unit"); src, dst = ustr(u0), ustr(tu)
        if src in CURRENCIES or dst in CURRENCIES:
            r = req.get("rate")
            if r is None: raise CalcError("missing_rate", "currency conversion")
            keys(r, ["value", "from", "to", "source", "effective_date"], [], "rate")
            if (r["from"], r["to"]) != (src, dst): raise CalcError("rate_mismatch", f"{r['from']}->{r['to']}")
            q = v[0] * num(r["value"], "rate"); res["rate"] = r
        else:
            if src not in UNITS or dst not in UNITS: raise CalcError("unknown_conversion", f"{src}->{dst}")
            if UNITS[src][0] != UNITS[dst][0]: raise CalcError("incompatible_units", f"{src} vs {dst}")
            q = v[0] * Fraction(UNITS[src][1]) / Fraction(UNITS[dst][1])
        u0 = tu
    return finish(res, q, u0, disp, warn)

def finish(res, q, u, disp, warn):
    res.update(exact=exact(q), rational=f"{q.numerator}/{q.denominator}", unit=ustr(u))
    if disp:
        d = round_q(q, disp["places"], disp["rounding"])
        res.update(display=d, rounding=disp["rounding"], display_is_exact=Fraction(d) == q)
    else: res.update(display=None, rounding=None)
    res["warnings"] = warn
    return res

TOKEN = re.compile(r"\s*(?:(\d+(?:\.\d+)?(?:[eE][+-]?\d{1,4})?)|(.))")
MAX_EXPRESSION = 10000
MAX_DEPTH = 100

def expression(text):
    """The value of an arithmetic expression: numbers, + - * /, parentheses and a sign. No names, no calls."""
    if not isinstance(text, str) or not text.strip(): raise CalcError("missing_field", "expression")
    if len(text) > MAX_EXPRESSION: raise CalcError("invalid_expression", f"the expression has more than {MAX_EXPRESSION} characters")
    toks = []
    for m in TOKEN.finditer(text.rstrip()):
        if m.group(1): toks.append(Fraction(m.group(1)))
        elif m.group(2) in "+-*/()": toks.append(m.group(2))
        else: raise CalcError("invalid_expression", f"character {m.group(2)!r} at position {m.start(2)}")
    pos = 0
    def peek(): return toks[pos] if pos < len(toks) else None
    def factor(depth):
        nonlocal pos
        if depth > MAX_DEPTH: raise CalcError("invalid_expression", f"more than {MAX_DEPTH} levels")
        t = peek(); pos += 1
        if isinstance(t, Fraction): return t
        if t == "-": return -factor(depth + 1)
        if t == "+": return factor(depth + 1)
        if t == "(":
            q = total(depth + 1)
            if peek() != ")": raise CalcError("invalid_expression", "a closing parenthesis is missing")
            pos += 1; return q
        raise CalcError("invalid_expression", "a number is missing" if t is None else f"{t!r} is not in a correct position")
    def term(depth):
        nonlocal pos
        q = factor(depth)
        while peek() in ("*", "/"):
            o = toks[pos]; pos += 1; r = factor(depth)
            if o == "/" and r == 0: raise CalcError("division_by_zero", "expression")
            q = q * r if o == "*" else q / r
        return q
    def total(depth):
        nonlocal pos
        q = term(depth)
        while peek() in ("+", "-"):
            o = toks[pos]; pos += 1; r = term(depth)
            q = q + r if o == "+" else q - r
        return q
    q = total(0)
    if pos != len(toks): raise CalcError("invalid_expression", f"{toks[pos]!r} is not in a correct position")
    return q

# ---- the model of solve and verify ----

ID = re.compile(r"^[A-Za-z_][A-Za-z0-9_.:-]{0,199}$")
BACKENDS = ("auto", "exact", "highs")
DEFAULT_TOLERANCES = {"feasibility": "0.000001", "integrality": "0.000001"}
DEFAULT_HIGHS_SECONDS = 60

def model_num(x, where):
    """A number of a model: a numeric string, an integer, or a float with an exact integer value."""
    if type(x) is int: return Fraction(x)
    if type(x) is float:
        if x != x or x in (float("inf"), float("-inf")) or x != int(x):
            raise CalcError("inexact_float", f"{where}={x!r}: a float is not exact. Give the number as a string, for example \"0.1\" or \"1/3\".")
        return Fraction(int(x))
    return num(x, where)

class Model:
    """A parsed model. V: id -> (domain, lower, upper). obj: id -> coefficient. C: id -> (coefficients, sense, right side, hard)."""
    def __init__(self, **k): self.__dict__.update(k)
    def continuous(self): return [i for i, v in self.V.items() if v[0] == "continuous"]

def parse_model(m):
    keys(m, ["schema", "task_id", "source", "variables", "objective", "constraints"], ["limits", "tolerances", "notes", "backend"], "model")
    if m["schema"] != "1": raise CalcError("unsupported_schema", str(m["schema"]))
    for k in ("task_id", "source"):
        if not isinstance(m[k], str) or not m[k].strip(): raise CalcError("missing_field", k)
    backend = m.get("backend", "auto")
    if backend not in BACKENDS: raise CalcError("invalid_backend", f"{str(backend)[:40]!r}: use auto, exact or highs")
    V = {}
    if not isinstance(m["variables"], list) or not m["variables"]: raise CalcError("no_decision", "a model with no variable is arithmetic: use evaluate")
    for v in m["variables"]:
        keys(v, ["id", "domain", "lb", "ub"], ["unit"], "variable"); i = v["id"]
        if not isinstance(i, str) or not ID.match(i) or i in V: raise CalcError("invalid_id", str(i)[:60])
        if v["domain"] not in ("binary", "integer", "continuous"): raise CalcError("invalid_domain", i)
        lo, hi = (None if v[k] is None else model_num(v[k], f"{i}.{k}") for k in ("lb", "ub"))
        if v["domain"] != "continuous" and (lo is None or hi is None): raise CalcError("unbounded_integer", f"{i}: an integer variable needs a finite lower bound and a finite upper bound")
        if v["domain"] == "binary" and not (lo >= 0 and hi <= 1): raise CalcError("invalid_binary_bounds", i)
        if lo is not None and hi is not None and lo > hi: raise CalcError("empty_domain", i)
        V[i] = (v["domain"], lo, hi)
    def co(c, w):
        if not isinstance(c, dict) or set(c) - set(V): raise CalcError("unknown_variable", w)
        return {k: model_num(x, f"{w}.{k}") for k, x in c.items()}
    o = m["objective"]; keys(o, ["sense", "coeff"], ["unit"], "objective"); ounit = o.get("unit", "1"); unit(ounit, "objective.unit")
    if o["sense"] not in ("min", "max"): raise CalcError("invalid_sense", str(o["sense"])[:40])
    C = {}
    if not isinstance(m["constraints"], list): raise CalcError("invalid_type", "constraints must be a list")
    for c in m["constraints"]:
        keys(c, ["id", "coeff", "sense", "rhs"], ["unit", "hard"], "constraint")
        if not isinstance(c["id"], str) or not ID.match(c["id"]) or c["id"] in C: raise CalcError("invalid_id", str(c["id"])[:60])
        if c["sense"] not in ("<=", ">=", "="): raise CalcError("invalid_sense", c["id"])
        unit(c.get("unit", "1"), c["id"]); C[c["id"]] = (co(c["coeff"], c["id"]), c["sense"], model_num(c["rhs"], c["id"]), c.get("hard", True))
    lim = m.get("limits", {}); keys(lim, [], ["seconds", "relative_gap", "nodes"], "limits")
    given = m.get("tolerances", {}); keys(given, [], ["feasibility", "integrality"], "tolerances"); tolerances = dict(DEFAULT_TOLERANCES, **given)
    sec = lim.get("seconds")
    if sec is not None: sec = model_num(sec, "seconds")
    gap = model_num(lim.get("relative_gap", "0"), "relative_gap"); tol = {k: model_num(x, k) for k, x in tolerances.items()}
    nodes = lim.get("nodes")
    if nodes is not None and (type(nodes) is not int or nodes < 1): raise CalcError("invalid_limits", "nodes must be an integer of 1 or more")
    if (sec is not None and sec <= 0) or gap < 0 or any(not 0 <= t <= Fraction(1, 100) for t in tol.values()): raise CalcError("invalid_limits", "seconds, relative_gap or a tolerance is out of range")
    return Model(V=V, sense=o["sense"], obj=co(o["coeff"], "objective"), objective_unit=ounit, C=C, seconds=sec, gap=gap, tol=tol, nodes=nodes, backend=backend,
                 limits=dict(lim), tolerances=tolerances)
