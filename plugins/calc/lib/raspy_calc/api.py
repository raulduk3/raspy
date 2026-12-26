"""The three tools: evaluate, solve and verify. Each good call writes one signed receipt."""
import copy, platform, time
from fractions import Fraction
from . import core, exact, highs, receipts
from .core import CalcError, exact as text, keys, num, round_q

WITHHOLD = "Withhold the affected numerical conclusion."
OPTIMALITY = "This check proves feasibility and the objective value. The proof of optimality is the solver status."
FRACTIONS = "python fractions " + platform.python_version()

def evaluate(req):
    return receipts.issue("evaluate", req, core.evaluate(req), FRACTIONS, "exact")

def check_point(V, obj, C, x, ftol, itol):
    """Each bound, each integer value and each constraint of the point x, and the objective value, with fractions."""
    bad = []; rows = []
    for i, (d, lo, hi) in V.items():
        v = x[i]
        if lo is not None and v < lo - ftol: bad.append(f"lower_bound:{i}")
        if hi is not None and v > hi + ftol: bad.append(f"upper_bound:{i}")
        if d != "continuous" and abs(v - round(v)) > itol: bad.append(f"integrality:{i}")
    for k, (co, se, rhs, hard) in C.items():
        a = sum((c * x[i] for i, c in co.items()), Fraction(0)); viol = max(Fraction(0), a - rhs if se == "<=" else rhs - a if se == ">=" else abs(a - rhs))
        rows.append(dict(id=k, activity=text(a), sense=se, rhs=text(rhs), violation=text(viol)))
        if viol > (0 if hard and ftol == 0 else ftol): bad.append(f"constraint:{k}")
    return bad, rows, sum((c * x[i] for i, c in obj.items()), Fraction(0))

def point(P, values, where):
    if not isinstance(values, dict): raise CalcError("invalid_type", f"{where} must be an object of numeric strings")
    x = {k: num(v, f"{where}.{k}") for k, v in values.items()}
    if set(x) != set(P.V): raise CalcError("incomplete_candidate", f"{where} must have one value for each variable")
    return x

def examine(P, candidate, objective, proposed=None, displayed=None):
    """The exact check of one solution. -> (failures, result fields, objective of the candidate, objective of the proposed point)."""
    fail = []; x = point(P, candidate, "candidate")
    f, i = P.tol["feasibility"], P.tol["integrality"]; bad, rows, val = check_point(P.V, P.obj, P.C, x, f, i); fail += bad
    if abs(val - num(objective, "objective")) > f * max(1, abs(val)): fail.append("wrong_objective")
    # The decision that people act on: integers made exact, then each row again with zero tolerance.
    prop = point(P, proposed, "proposed") if proposed is not None else {k: Fraction(round(v)) if P.V[k][0] != "continuous" else v for k, v in x.items()}
    pbad, prows, pval = check_point(P.V, P.obj, P.C, prop, Fraction(0) if not P.continuous() else f, Fraction(0))
    fail += ["normalized_" + b for b in pbad]; shown = {}
    for n, e in (displayed or {}).items():
        keys(e, ["value", "places", "rounding"], [], "displayed"); ok = n == "objective" and round_q(pval, e["places"], e["rounding"]) == e["value"]
        shown[n] = ok; fail += [] if ok else [f"display:{n}"]
    body = dict(objective_recomputed=text(val), proposed={k: text(v) for k, v in prop.items()}, proposed_objective=text(pval), objective_unit=P.objective_unit,
                constraints=rows[:200], proposed_constraints=prows[:200], displayed=shown)
    return fail, body, val, pval

def solve(req, backend=None, node_limit=None):
    """backend: auto (exact for a pure integer model with finite bounds, else highs), exact or highs."""
    if not isinstance(req, dict): raise CalcError("invalid_type", "the model must be an object")
    if backend is not None or node_limit is not None:
        req = copy.deepcopy(req)
        if backend is not None: req["backend"] = backend
        if node_limit is not None:
            if not isinstance(req.get("limits", {}), dict): raise CalcError("invalid_type", "limits must be an object")
            req.setdefault("limits", {})["nodes"] = node_limit
    P = core.parse_model(req); choice = P.backend
    if choice == "auto": choice = "highs" if P.continuous() else "exact"
    t = time.monotonic()
    if choice == "exact":
        r = exact.solve_parsed(P); cand = None if r["solution"] is None else {k: str(v) for k, v in r["solution"].items()}
        r = dict(r, candidate=cand, best_bound=r["objective"] if r["status"] == "optimal" else None, relative_gap="0" if r["status"] == "optimal" else None,
                 backend_version=FRACTIONS, conversions=dict(binary64_inexact=[], inexact_count="0", objective_negated=False), warnings=[])
    else: r = highs.solve_parsed(P)
    res = dict(status=r["status"], solver_message=r["message"], sense=P.sense, candidate=r["candidate"], objective=r["objective"], objective_unit=P.objective_unit,
               best_bound=r["best_bound"], relative_gap=r["relative_gap"], backend=r["backend"], nodes=r["nodes"], optimality_proven=r["optimality_proven"],
               limits=P.limits, tolerances=P.tolerances, conversions=r["conversions"], warnings=r["warnings"], elapsed_s=f"{time.monotonic() - t:.4f}", check=None)
    state = "no_solution"
    if r["candidate"] is not None:
        fail, body, _, _ = examine(P, r["candidate"], r["objective"])
        res["check"] = dict(verified=not fail, failures=fail, **body); state = "rejected" if fail else "verified"
    return receipts.issue("solve", req, res, r["backend"], state, model_digest=receipts.digest(req), backend_version=r["backend_version"])

def verify_receipt(req):
    """Confirm the signature of a stored receipt, then repeat its calculation from the stored input."""
    keys(req, ["run_id"], ["schema", "task_id"], "verify"); rid = req["run_id"]
    state, rec = receipts.check(rid); fail = [] if state == "valid" else ["receipt_" + state]
    res = dict(verified=False, failures=fail, claim="rejected", checked_run_id=rid if isinstance(rid, str) else None, receipt_state=state, tool=rec["tool"] if rec else None,
               optimality=OPTIMALITY, grants_permission=False)
    extra = {}
    if state != "valid": pass
    elif rec["tool"] == "evaluate":
        if core.evaluate(rec["input"]) != rec["result"]: fail.append("result_differs_from_recomputation")
        res.update(claim="rejected" if fail else "recomputed", exact=rec["result"]["exact"], display=rec["result"]["display"], unit=rec["result"]["unit"])
    elif rec["tool"] == "solve":
        P = core.parse_model(rec["input"]); st = rec["result"]["status"]; extra = dict(model_digest=rec["input_digest"], solve_run_id=rid)
        res.update(solver_status=st, backend=rec["backend"])
        if rec["result"]["candidate"] is None: res.update(claim="no_solution" if st in ("infeasible", "limit") else "rejected"); fail += [] if st in ("infeasible", "limit") else ["solver_status_" + st]
        else:
            more, body, _, _ = examine(P, rec["result"]["candidate"], rec["result"]["objective"]); fail += more
            res.update(body, claim="rejected" if fail else "optimal_within_tolerances" if st == "optimal" else "feasible_only", tolerances=P.tolerances)
    else:
        if not rec["result"].get("verified"): fail.append("stored_verification_was_rejected")
        res.update(claim="rejected" if fail else rec["result"].get("claim"))
    res["verified"] = not fail
    return receipts.issue("verify", req, res, FRACTIONS, "rejected" if fail else "verified", **extra)

def verify(req):
    """Take a receipt id (`run_id`), or a model with a candidate and its objective. Repeat the exact check."""
    if isinstance(req, dict) and "run_id" in req: return verify_receipt(req)
    keys(req, ["schema", "task_id", "model", "candidate", "objective"], ["input_digest", "solve_run_id", "proposed", "displayed"], "verify")
    m = req["model"]; fail = []; P = core.parse_model(m); d = receipts.digest(m); rec = None
    if req.get("input_digest") is not None and d != req["input_digest"]: fail.append("input_digest_mismatch")
    if req.get("solve_run_id") is not None:
        state, rec = receipts.check(req["solve_run_id"], input_digest=d, task_id=m["task_id"], tool="solve")
        if state != "valid": fail.append("solve_receipt_" + state)
        if rec and rec["result"]["candidate"] != req["candidate"]: fail.append("candidate_differs_from_receipt")
    more, body, val, pval = examine(P, req["candidate"], req["objective"], req.get("proposed"), req.get("displayed")); fail += more
    st = rec["result"]["status"] if rec else None; f = P.tol["feasibility"]
    if st == "optimal" and "proposed" in req and pval != val and abs(pval - val) > f * max(1, abs(val)): st = "optimal_receipt_other_point"
    claim = "rejected" if fail else "optimal_within_tolerances" if st == "optimal" else "feasible_only"
    res = dict(verified=not fail, failures=fail, claim=claim, solver_status=st, **body, tolerances=P.tolerances, optimality=OPTIMALITY, grants_permission=False)
    extra = dict(solve_run_id=req["solve_run_id"]) if req.get("solve_run_id") is not None else {}
    return receipts.issue("verify", req, res, FRACTIONS, "rejected" if fail else "verified", model_digest=d, **extra)

TOOLS = {"evaluate": evaluate, "solve": solve, "verify": verify}

def call(name, req):
    """Never raises. On an error there is no number in the answer."""
    try:
        if name not in TOOLS: raise CalcError("unknown_tool", str(name))
        if not isinstance(req, dict): raise CalcError("invalid_type", "the request must be an object")
        return dict(ok=True, receipt=TOOLS[name](req))
    except CalcError as e: return dict(ok=False, error=e.code, detail=e.detail, instruction=WITHHOLD)
    except Exception as e: return dict(ok=False, error="tool_failure", detail=type(e).__name__, instruction=WITHHOLD)
