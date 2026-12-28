"""The HiGHS backend, for a model with a continuous variable. It needs scipy, which the plugin does not install.
scipy is imported only when this backend runs."""
from fractions import Fraction
from .core import DEFAULT_HIGHS_SECONDS, CalcError, parse_model

NAME = "highs"

def available():
    try: import scipy.optimize  # noqa: F401
    except ImportError: return False
    return True

def run(c, A, bl, bu, lb, ub, integ, opts):
    try:
        import numpy as np, scipy
        from scipy.optimize import Bounds, LinearConstraint, milp
    except ImportError:
        raise CalcError("highs_unavailable", "The HiGHS backend needs scipy, and Python cannot import it. Install scipy, or give a pure integer model with finite bounds to the exact backend.")
    try:
        from scipy.optimize._highspy import _core as h
        version = f"scipy {scipy.__version__} / HiGHS {h.HIGHS_VERSION_MAJOR}.{h.HIGHS_VERSION_MINOR}.{h.HIGHS_VERSION_PATCH}"
    except Exception: version = f"scipy {scipy.__version__}"
    r = milp(np.array(c), integrality=np.array(integ), bounds=Bounds(lb, ub), constraints=LinearConstraint(np.array(A), bl, bu) if A else None, options=opts)
    g = lambda k: None if getattr(r, k, None) is None else float(getattr(r, k))
    return dict(status=int(r.status), message=str(r.message), x=None if r.x is None else [float(v) for v in r.x], fun=g("fun"), bound=g("mip_dual_bound"), gap=g("mip_gap"), version=version)

def solve_parsed(P, node_limit=None, runner=None):
    """-> status, candidate, objective and the conversion record. `runner` replaces HiGHS in a test."""
    ids = list(P.V); warn = []; inexact = []
    def fl(q, w):
        f = float(q)
        if Fraction(f) != q: inexact.append(w)
        return f
    inf = float("inf"); s = 1 if P.sense == "min" else -1
    c = [s * fl(P.obj.get(i, Fraction(0)), f"objective.{i}") for i in ids]; A, bl, bu = [], [], []
    for k, (co, se, rhs, _) in P.C.items():
        A.append([fl(co.get(i, Fraction(0)), f"{k}.{i}") for i in ids]); b = fl(rhs, k + ".rhs")
        bl.append(-inf if se == "<=" else b); bu.append(inf if se == ">=" else b)
    lb = [-inf if P.V[i][1] is None else fl(P.V[i][1], i) for i in ids]; ub = [inf if P.V[i][2] is None else fl(P.V[i][2], i) for i in ids]
    mags = [abs(x) for co, *_ in P.C.values() for x in co.values() if x] + [abs(x) for x in P.obj.values() if x]
    if mags and max(mags) / min(mags) > 10 ** 8: warn.append("coefficient_scale_exceeds_1e8")
    if any(P.V[i][1] is None or P.V[i][2] is None for i in ids): warn.append("variable_without_finite_bound")
    opts = dict(time_limit=float(P.seconds if P.seconds is not None else DEFAULT_HIGHS_SECONDS), mip_rel_gap=float(P.gap))
    nodes = node_limit if node_limit is not None else P.nodes
    if nodes is not None: opts["node_limit"] = nodes
    try: r = (runner or run)(c, A, bl, bu, lb, ub, [int(P.V[i][0] != "continuous") for i in ids], opts)
    except CalcError: raise
    except Exception as e: r = dict(status=99, message=f"{type(e).__name__}: {e}"[:300], x=None, fun=None, bound=None, gap=None, version="failed")
    msg = r["message"].lower(); st = {0: "optimal", 1: "limit", 2: "infeasible", 3: "unbounded"}.get(r["status"], "tool_failure")
    if st in ("infeasible", "tool_failure") and "unbounded" in msg and "infeasible" in msg: st = "ambiguous"
    cand = None if r["x"] is None or st not in ("optimal", "limit") else {i: repr(x) for i, x in zip(ids, r["x"])}
    g = lambda x, k=1: None if x is None or x != x or abs(x) == inf else repr(k * x)
    return dict(status=st, message=r["message"], candidate=cand, objective=g(r["fun"], s) if cand else None, best_bound=g(r["bound"], s), relative_gap=g(r["gap"]), nodes=None,
                backend=NAME, backend_version=r["version"], optimality_proven=st == "optimal",
                conversions=dict(binary64_inexact=inexact[:50], inexact_count=str(len(inexact)), objective_negated=s < 0), warnings=warn)

def solve(model, node_limit=None, runner=None):
    return solve_parsed(parse_model(model), node_limit, runner)
