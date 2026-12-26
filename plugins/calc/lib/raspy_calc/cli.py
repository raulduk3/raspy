"""The command raspy-calc. Exit codes: 0 good, 1 a failed check, 2 a refusal or bad input."""
import argparse, json, re, sys
from pathlib import Path
from . import VERSION, api, core, mcp, receipts, tasks

CITE = re.compile(r"\[calc:([^\]\s]{0,64})\]")

def read(path):
    return sys.stdin.read() if path == "-" else Path(path).read_text()

def refusal(a, error, detail):
    return dict(ok=False, error=error, detail=detail, instruction=api.WITHHOLD)

def show(a, r, lines):
    """Print the answer of a tool: JSON, or the text lines of a good answer, or the error."""
    if a.json: print(json.dumps(r, indent=1))
    elif r.get("ok"): print("\n".join(lines(r["receipt"])))
    else: print(f"raspy-calc: {r['error']}: {r['detail'].rstrip('.')}. {r['instruction']}", file=sys.stderr)

def request(a, text):
    try: q = mcp.strict(text)
    except ValueError as x: return None, refusal(a, "invalid_json", str(x)[:200])
    return q, None

def cmd_evaluate(a):
    if a.expr == "-" or a.expr.lstrip().startswith("{"):
        q, bad = request(a, sys.stdin.read() if a.expr == "-" else a.expr)
    else:
        q = dict(schema="1", task_id=a.task, source=a.source, operation="expression", expression=a.expr); bad = None
        if a.places is not None: q["display"] = dict(places=a.places, rounding=a.rounding)
    r = bad or api.call("evaluate", q)
    def lines(rec):
        x = rec["result"]; u = "" if x["unit"] == "1" else " " + x["unit"]
        out = [f"{x['display'] if x['display'] is not None else x['exact']}{u} [calc:{rec['run_id']}]"]
        if x["display"] is not None and not x["display_is_exact"]: out.append(f"exact: {x['exact']}{u}")
        return out + [f"warning: {w}" for w in x["warnings"]]
    show(a, r, lines); return 0 if r["ok"] else 2

def cmd_solve(a):
    try: text = read(a.file)
    except OSError as x: q, bad = None, refusal(a, "unreadable_file", f"{a.file}: {x.strerror}")
    else: q, bad = request(a, text)
    r = bad or _solve(q, a)
    def lines(rec):
        x = rec["result"]; nodes = "" if x["nodes"] is None else f", {x['nodes']} nodes"
        out = [f"status: {x['status']} (backend {x['backend']}{nodes}) [calc:{rec['run_id']}]", x["solver_message"]]
        if x["candidate"] is not None:
            c = x["check"]; u = "" if x["objective_unit"] == "1" else " " + x["objective_unit"]
            out += [f"objective: {c['proposed_objective']}{u}", "solution: " + " ".join(f"{k}={v}" for k, v in c["proposed"].items()),
                    "check: verified" if c["verified"] else "check: FAILED: " + ", ".join(c["failures"])]
        if not x["optimality_proven"] and x["status"] != "infeasible": out.append("Optimality is NOT proven.")
        return out
    show(a, r, lines)
    if not r["ok"]: return 2
    x = r["receipt"]["result"]
    return 1 if x["status"] == "tool_failure" or (x["check"] and not x["check"]["verified"]) else 0

def _solve(q, a):
    try: return dict(ok=True, receipt=api.solve(q, a.backend, a.node_limit))
    except core.CalcError as e: return refusal(a, e.code, e.detail)
    except Exception as e: return refusal(a, "tool_failure", type(e).__name__)

def cmd_verify(a):
    if receipts.RUN_ID.fullmatch(a.id): q, bad = dict(schema="1", task_id=a.task, run_id=a.id), None
    elif a.id == "-" or Path(a.id).is_file(): q, bad = request(a, read(a.id))
    else: q, bad = None, refusal(a, "invalid_id", f"{a.id[:60]!r} is not a receipt id and not a file")
    r = bad or api.call("verify", q)
    def lines(rec):
        x = rec["result"]; out = [f"verified: {'yes' if x['verified'] else 'NO'} ({x['claim']}) [calc:{rec['run_id']}]"]
        if x["failures"]: out.append("failures: " + ", ".join(x["failures"]))
        if x.get("exact") is not None: out.append(f"value: {x['display'] if x.get('display') is not None else x['exact']} {x['unit']}".removesuffix(" 1"))
        if x.get("proposed_objective") is not None: out += [f"objective: {x['proposed_objective']}", f"solver status: {x['solver_status']}"]
        return out + [x["optimality"]]
    show(a, r, lines)
    return 2 if not r["ok"] else 0 if r["receipt"]["result"]["verified"] else 1

def cmd_receipt(a):
    s, r = receipts.check(a.id)
    if a.json: print(json.dumps(dict(state=s, receipt=r), indent=1))
    else:
        print(f"state: {s}")
        if r: print(json.dumps(r, indent=1))
    return 0 if s == "valid" else 1

def gate(text):
    """Check each citation [calc:<id>] of the text. -> count of citations, count of ids, bad ids with the cause."""
    ids = CITE.findall(text); bad = []
    for i in dict.fromkeys(ids):
        s, r = receipts.check(i)
        if s == "missing": s = "unknown"
        elif s == "valid" and r["tool"] == "solve" and r["validation_status"] == "rejected": s = "the check of the solution failed"
        elif s == "valid" and r["tool"] == "verify" and not r["result"]["verified"]: s = "the verification was rejected"
        elif s == "valid": continue
        bad.append(dict(id=i, state=s))
    return len(ids), len(dict.fromkeys(ids)), bad

def cmd_gate(a):
    try: text = read(a.file)
    except (OSError, UnicodeDecodeError) as x:
        print(f"raspy-calc: unreadable_file: {a.file}: {getattr(x, 'strerror', None) or 'not UTF-8 text'}", file=sys.stderr); return 2
    n, u, bad = gate(text)
    if a.json: print(json.dumps(dict(ok=not bad, citations=n, receipts=u, bad=bad), indent=1))
    else:
        print(f"citations: {n}, receipts: {u}, bad: {len(bad)}")
        for b in bad: print(f"bad: {b['id']}: {b['state']}")
    return 1 if bad else 0

def cmd_tasks(a):
    wide = tuple(p.strip().rstrip("/") for p in (a.wide or "").split(",") if p.strip())
    try:
        found, closed = tasks.read(a.path, a.ref)
        result = tasks.plan(found, closed, a.slots, tasks.solver(api), drafts=a.drafts, wide=wide, name=Path(a.path).resolve().name)
    except tasks.Refused as x:
        if a.json: print(json.dumps(refusal(a, "refused", str(x)), indent=1))
        else: print(f"raspy-calc: {x}. {api.WITHHOLD}", file=sys.stderr)
        return 2
    if a.json: print(json.dumps(dict(ok=True, **result), indent=1))
    else: print(tasks.text(result, found))
    return 0

def parser():
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="print JSON")
    p = argparse.ArgumentParser(prog="raspy-calc", description="The exact calculator. Each good answer has a signed receipt. Exit codes: 0 good, 1 a failed check, 2 a refusal or bad input.", parents=[common])
    p.add_argument("--version", action="version", version=VERSION)
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("evaluate", parents=[common], help="calculate an expression, or a JSON request (- reads it from standard input)")
    s.add_argument("expr", metavar="EXPR"); s.add_argument("--places", type=int, help="decimal places of the display value")
    s.add_argument("--rounding", default="ROUND_HALF_EVEN", choices=sorted(core.ROUNDINGS)); s.add_argument("--task", default="cli", help="the task id in the receipt")
    s.add_argument("--source", default="command line", help="the source of the values"); s.set_defaults(run=cmd_evaluate)
    s = sub.add_parser("solve", parents=[common], help="solve the model in a JSON file (- reads standard input)")
    s.add_argument("file", metavar="FILE"); s.add_argument("--backend", choices=core.BACKENDS); s.add_argument("--node-limit", type=int); s.set_defaults(run=cmd_solve)
    s = sub.add_parser("verify", parents=[common], help="confirm the signature of a receipt and repeat its calculation")
    s.add_argument("id", metavar="ID"); s.add_argument("--task", default="cli", help="the task id in the receipt"); s.set_defaults(run=cmd_verify)
    s = sub.add_parser("receipt", parents=[common], help="print one receipt and its state"); s.add_argument("id", metavar="ID"); s.set_defaults(run=cmd_receipt)
    s = sub.add_parser("gate", parents=[common], help="check each citation [calc:<id>] in a text file (- reads standard input)"); s.add_argument("file", metavar="FILE"); s.set_defaults(run=cmd_gate)
    s = sub.add_parser("tasks", parents=[common], help="plan the ready tasks of a repository as rounds of work that can run at the same time")
    s.add_argument("path", metavar="PATH", help="the checkout of the repository"); s.add_argument("--ref", default="HEAD", help="the Git ref that holds docs/tasks/ (default HEAD)")
    s.add_argument("--slots", type=int, default=2, help="the most tasks in one round (default 2)"); s.add_argument("--drafts", action="store_true", help="plan the draft tasks also")
    s.add_argument("--wide", help="scope paths that do not make two tasks clash, with commas"); s.set_defaults(run=cmd_tasks)
    s = sub.add_parser("mcp", help="the MCP server on standard input and output"); s.set_defaults(run=lambda a: mcp.serve())
    return p

def main(argv=None):
    a = parser().parse_args(argv)
    if not hasattr(a, "json"): a.json = False
    return a.run(a)
